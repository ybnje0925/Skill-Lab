#!/usr/bin/env python3
"""Generate Qwen3-TTS 1.7B voice-cloned tracks (Group B) and master to -14 LUFS.

Default provider (`--provider hf`) calls the verified Hugging Face Space
`Qwen/Qwen3-TTS` endpoint `/generate_voice_clone`:
  predict(ref_audio, ref_text, target_text, language, use_xvector_only, model_size,
          api_name="/generate_voice_clone") -> (generated_audio, status)

Extensible providers (`--provider fal`, `--provider dashscope`) provide clean
API hooks for high-volume or commercial runs using `FAL_KEY` / `DASHSCOPE_API_KEY`.
"""

from __future__ import annotations

import argparse
import base64
import inspect
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from audio_utils import (
    EPISODE_DIR,
    load_json,
    master_to_mp3,
    now_iso,
    save_metrics_bundle,
)


def _extract_audio_filepath(result: Any) -> tuple[Path, str]:
    """Normalize Gradio `/generate_voice_clone` return tuple `(generated_audio, status)`."""
    status = ""
    audio_obj = result
    if isinstance(result, (tuple, list)):
        audio_obj = result[0] if len(result) >= 1 else None
        status = str(result[1]) if len(result) >= 2 and result[1] is not None else ""

    if isinstance(audio_obj, dict):
        path_str = audio_obj.get("path") or audio_obj.get("url")
    else:
        path_str = str(audio_obj) if audio_obj else None

    if not path_str:
        raise RuntimeError(f"Qwen3-TTS returned no audio filepath. status={status!r}")

    if path_str.startswith("http://") or path_str.startswith("https://"):
        raise RuntimeError(
            f"Expected local downloaded filepath from gradio_client, got URL: {path_str}"
        )

    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"Returned audio file does not exist: {p} (status={status!r})")
    return p, status


def _create_gradio_client(space: str, hf_token: str | None) -> Any:
    from gradio_client import Client

    sig = inspect.signature(Client.__init__).parameters
    kwargs: dict[str, Any] = {}
    if hf_token:
        if "token" in sig:
            kwargs["token"] = hf_token
        elif "hf_token" in sig:
            kwargs["hf_token"] = hf_token
    return Client(space, **kwargs)


def synthesize_hf(
    *,
    client: Any,
    ref_audio: Path,
    ref_text: str,
    target_text: str,
    language: str,
    use_xvector_only: bool,
    model_size: str,
    retries: int = 2,
) -> tuple[Path, str]:
    from gradio_client import handle_file

    last_err: Exception | None = None
    for attempt in range(1, retries + 2):
        try:
            result = client.predict(
                ref_audio=handle_file(str(ref_audio)),
                ref_text=ref_text,
                target_text=target_text,
                language=language,
                use_xvector_only=use_xvector_only,
                model_size=model_size,
                api_name="/generate_voice_clone",
            )
            return _extract_audio_filepath(result)
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            msg = str(exc)
            is_quota_or_queue = any(
                k in msg.lower()
                for k in ("zerogpu", "quota", "queue", "timeout", "503", "504", "429")
            )
            if attempt <= retries:
                wait_sec = 5 * attempt
                print(
                    f"[warn] HF Space call failed (attempt {attempt}/{retries + 1}): {msg}\n"
                    f"       Retrying in {wait_sec}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_sec)
            else:
                hint = (
                    "Hint: HF Space ZeroGPU queue/quota may be busy. Set HF_TOKEN, retry later, "
                    "or switch to `--provider fal` / `--provider dashscope`."
                    if is_quota_or_queue
                    else "Hint: Verify Space availability at https://huggingface.co/spaces/Qwen/Qwen3-TTS."
                )
                raise RuntimeError(f"HF Space voice clone failed: {msg}\n{hint}") from last_err

    raise RuntimeError(f"HF Space voice clone failed: {last_err}")


def synthesize_fal(
    *,
    ref_audio: Path,
    ref_text: str,
    target_text: str,
    language: str,
    model_size: str,
    out_raw: Path,
) -> tuple[Path, str]:
    """Call fal.ai Qwen3-TTS voice-clone endpoint using FAL_KEY."""
    api_key = os.getenv("FAL_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "FAL_KEY environment variable is required for `--provider fal`."
        )

    endpoint = os.getenv(
        "FAL_QWEN3_ENDPOINT",
        "https://fal.run/fal-ai/qwen-3-tts/voice-clone",
    )
    audio_b64 = base64.b64encode(ref_audio.read_bytes()).decode("ascii")
    payload = {
        "text": target_text,
        "reference_text": ref_text,
        "reference_audio_url": f"data:audio/wav;base64,{audio_b64}",
        "language": language,
        "model_size": model_size,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Key {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"fal.ai HTTP {exc.code}: {body[:400]}") from exc

    audio_url = (
        (data.get("audio") or {}).get("url")
        if isinstance(data.get("audio"), dict)
        else data.get("audio_url")
    )
    if not audio_url:
        raise RuntimeError(f"fal.ai response did not include audio URL: {data}")

    out_raw.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(audio_url, out_raw)
    return out_raw, f"fal:{endpoint}"


def synthesize_dashscope(
    *,
    ref_audio: Path,
    ref_text: str,
    target_text: str,
    language: str,
    model_size: str,
    out_raw: Path,
) -> tuple[Path, str]:
    """Call Alibaba Cloud DashScope Qwen3-TTS API using DASHSCOPE_API_KEY."""
    api_key = os.getenv("DASHSCOPE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "DASHSCOPE_API_KEY environment variable is required for `--provider dashscope`."
        )

    endpoint = os.getenv(
        "DASHSCOPE_QWEN3_TTS_URL",
        "https://dashscope-intl.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    )
    model_name = os.getenv(
        "DASHSCOPE_QWEN3_TTS_MODEL",
        "qwen3-tts-vc-realtime" if model_size == "1.7B" else "qwen3-tts-flash",
    )
    audio_b64 = base64.b64encode(ref_audio.read_bytes()).decode("ascii")
    payload = {
        "model": model_name,
        "input": {
            "text": target_text,
            "reference_text": ref_text,
            "reference_audio": f"data:audio/wav;base64,{audio_b64}",
            "language_type": language,
        },
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"DashScope HTTP {exc.code}: {body[:400]}\n"
            "Hint: Set DASHSCOPE_QWEN3_TTS_URL / DASHSCOPE_QWEN3_TTS_MODEL if using China mainland region."
        ) from exc

    output = data.get("output") or {}
    audio_info = output.get("audio") or {}
    audio_url = audio_info.get("url")
    audio_data_b64 = audio_info.get("data")

    out_raw.parent.mkdir(parents=True, exist_ok=True)
    if audio_url:
        urllib.request.urlretrieve(audio_url, out_raw)
    elif audio_data_b64:
        out_raw.write_bytes(base64.b64decode(audio_data_b64))
    else:
        raise RuntimeError(f"DashScope response contained no audio payload: {data}")

    return out_raw, f"dashscope:{model_name}"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clone voice with Qwen3-TTS 1.7B and master outputs to -14 LUFS / <= -1.0 dBTP."
    )
    parser.add_argument(
        "--provider",
        choices=("hf", "fal", "dashscope"),
        default="hf",
        help="Inference backend provider (default: hf -> Qwen/Qwen3-TTS Space)",
    )
    parser.add_argument(
        "--space",
        default="Qwen/Qwen3-TTS",
        help="Hugging Face Space ID for --provider hf (default: Qwen/Qwen3-TTS)",
    )
    parser.add_argument(
        "--model-size",
        choices=("1.7B", "0.6B"),
        default="1.7B",
        help="Qwen3-TTS model size (default: 1.7B)",
    )
    parser.add_argument(
        "--language",
        default="Korean",
        choices=(
            "Auto",
            "Chinese",
            "English",
            "Japanese",
            "Korean",
            "French",
            "German",
            "Spanish",
            "Portuguese",
            "Russian",
        ),
        help="Target synthesis language (default: Korean)",
    )
    parser.add_argument(
        "--use-xvector-only",
        action="store_true",
        help="Use speaker x-vector only instead of full in-context ref_text cloning (default: False)",
    )
    parser.add_argument(
        "--ref-audio",
        type=Path,
        default=EPISODE_DIR / "_work" / "ref_clean.wav",
        help="Prepared 24kHz mono WAV reference audio (default: episodes/07-qwen3-tts/_work/ref_clean.wav)",
    )
    parser.add_argument(
        "--ref-text",
        type=Path,
        default=EPISODE_DIR / "voice_private" / "ref_text.txt",
        help="Reference transcript file (default: episodes/07-qwen3-tts/voice_private/ref_text.txt)",
    )
    parser.add_argument(
        "--tracks",
        type=Path,
        default=EPISODE_DIR / "tracks.json",
        help="Path to tracks.json (default: episodes/07-qwen3-tts/tracks.json)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=EPISODE_DIR / "media",
        help="Output media directory (default: episodes/07-qwen3-tts/media)",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=EPISODE_DIR / "_work",
        help="Working directory for raw downloaded outputs",
    )
    parser.add_argument(
        "--metrics",
        type=Path,
        default=EPISODE_DIR / "metrics.json",
        help="Metrics JSON path to update (default: episodes/07-qwen3-tts/metrics.json)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Retry count for HF Space transient errors (default: 2)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.ref_audio.exists():
        print(
            f"[error] Prepared reference audio not found: {args.ref_audio}\n"
            "Run `python episodes/07-qwen3-tts/scripts/prep_reference.py` first.",
            file=sys.stderr,
        )
        return 2

    if not args.ref_text.exists():
        print(
            f"[error] Reference transcript file not found: {args.ref_text}",
            file=sys.stderr,
        )
        return 2

    ref_text = args.ref_text.read_text(encoding="utf-8").strip()
    if not ref_text and not args.use_xvector_only:
        print(
            f"[error] {args.ref_text} is empty. Provide the spoken reference text or pass --use-xvector-only.",
            file=sys.stderr,
        )
        return 2

    tracks_doc = load_json(args.tracks)
    tracks = tracks_doc.get("tracks", [])
    if not tracks:
        raise RuntimeError(f"No tracks found in {args.tracks}")

    loud_cfg = tracks_doc.get("loudness_target", {})
    target_lufs = float(loud_cfg.get("integrated_lufs", -14.0))
    target_tp = float(loud_cfg.get("true_peak_dbtp", -1.0))
    target_lra = float(loud_cfg.get("lra", 11.0))

    client = None
    if args.provider == "hf":
        hf_token = os.getenv("HF_TOKEN", "").strip() or None
        print(
            f"[info] Connecting to Hugging Face Space `{args.space}` "
            f"(HF_TOKEN={'set' if hf_token else 'anonymous'})..."
        )
        client = _create_gradio_client(args.space, hf_token)

    metrics = load_json(
        args.metrics,
        default={
            "episode": tracks_doc.get("episode", "EP.07"),
            "title": tracks_doc.get("title", "Qwen3-TTS 내 목소리 클론"),
            "stage": "stage1_baseline_ready",
            "loudness_target": {
                "integrated_lufs": target_lufs,
                "true_peak_dbtp": target_tp,
                "lra": target_lra,
            },
            "systems": {},
            "tracks": {},
        },
    )

    ref_meta_path = args.work_dir / "ref_meta.json"
    ref_meta = load_json(ref_meta_path) if ref_meta_path.exists() else {}

    metrics.setdefault("systems", {})["qwen3"] = {
        "label": f"B · Qwen3-TTS {args.model_size} 내 목소리 클론",
        "provider": args.provider,
        "space_or_endpoint": args.space if args.provider == "hf" else args.provider,
        "api_name": "/generate_voice_clone" if args.provider == "hf" else None,
        "model_size": args.model_size,
        "language": args.language,
        "use_xvector_only": args.use_xvector_only,
        "reference_duration_sec": ref_meta.get("duration_sec"),
        "status": "ready",
        "updated_at": now_iso(),
    }

    args.work_dir.mkdir(parents=True, exist_ok=True)
    for track in tracks:
        tid = track["id"]
        target_text = track["text"]
        raw_local = args.work_dir / f"{tid}-qwen3-raw.wav"
        final_mp3 = args.out_dir / f"{tid}-qwen3.mp3"

        print(f"[info] Cloning {tid} ({track.get('category', '')}) via {args.provider} ({args.model_size})...")
        t0 = time.perf_counter()
        if args.provider == "hf":
            src_generated, status_msg = synthesize_hf(
                client=client,
                ref_audio=args.ref_audio,
                ref_text=ref_text,
                target_text=target_text,
                language=args.language,
                use_xvector_only=args.use_xvector_only,
                model_size=args.model_size,
                retries=args.retries,
            )
            shutil.copy2(src_generated, raw_local)
        elif args.provider == "fal":
            _, status_msg = synthesize_fal(
                ref_audio=args.ref_audio,
                ref_text=ref_text,
                target_text=target_text,
                language=args.language,
                model_size=args.model_size,
                out_raw=raw_local,
            )
        else:
            _, status_msg = synthesize_dashscope(
                ref_audio=args.ref_audio,
                ref_text=ref_text,
                target_text=target_text,
                language=args.language,
                model_size=args.model_size,
                out_raw=raw_local,
            )
        gen_elapsed = round(time.perf_counter() - t0, 3)

        t1 = time.perf_counter()
        stats = master_to_mp3(
            raw_local,
            final_mp3,
            target_lufs=target_lufs,
            target_tp=target_tp,
            target_lra=target_lra,
            tail_sec=0.45,
        )
        master_elapsed = round(time.perf_counter() - t1, 3)

        track_entry: dict[str, Any] = metrics.setdefault("tracks", {}).setdefault(
            tid,
            {
                "id": tid,
                "label": track.get("label", tid),
                "category": track.get("category", ""),
                "text_chars": len(target_text),
            },
        )
        track_entry["label"] = track.get("label", tid)
        track_entry["category"] = track.get("category", "")
        track_entry["text_chars"] = len(target_text)
        track_entry["qwen3"] = {
            "file": f"media/{final_mp3.name}",
            "provider": args.provider,
            "model_size": args.model_size,
            "language": args.language,
            "use_xvector_only": args.use_xvector_only,
            "status_msg": status_msg,
            "generation_sec": gen_elapsed,
            "mastering_sec": master_elapsed,
            "tail_padding_sec": 0.45,
            "updated_at": now_iso(),
            **stats,
        }

        print(
            f"[ok] {tid} Qwen3-TTS -> {final_mp3}\n"
            f"     gen={gen_elapsed:.2f}s | dur={stats['duration_sec']:.2f}s | "
            f"{stats['codec']} {stats['sample_rate_hz']}Hz {stats['size_bytes']}B | "
            f"{stats['integrated_lufs']} LUFS / {stats['true_peak_dbtp']} dBTP"
        )

    edge_ready = all(
        (args.out_dir / f"{t['id']}-edge.mp3").exists() for t in tracks
    )
    metrics["stage"] = "stage2_complete" if edge_ready else "stage2_qwen_only"
    metrics["updated_at"] = now_iso()
    save_metrics_bundle(args.metrics, metrics, tracks_doc)
    print(f"[ok] Updated metrics -> {args.metrics}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
