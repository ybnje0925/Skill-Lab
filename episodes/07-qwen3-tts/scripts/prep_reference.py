#!/usr/bin/env python3
"""Prepare the latest private voice recording for Qwen3-TTS voice cloning.

Finds the newest audio file inside voice_private/, converts it to 24 kHz mono
16-bit PCM WAV, trims leading/trailing silence, normalizes loudness, verifies
duration (3-15 s), and writes _work/ref_clean.wav plus _work/ref_meta.json.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from audio_utils import (
    EPISODE_DIR,
    measure_loudness,
    now_iso,
    probe_audio,
    require_binary,
    run_cmd,
    save_json,
)

AUDIO_EXTS = {".m4a", ".wav", ".mp3", ".ogg", ".flac", ".aac"}


def find_latest_audio(private_dir: Path) -> Path | None:
    if not private_dir.exists():
        return None
    candidates = [
        p
        for p in private_dir.iterdir()
        if p.is_file() and p.suffix.lower() in AUDIO_EXTS
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]


def clean_reference_audio(
    src_audio: Path,
    out_wav: Path,
    *,
    silence_threshold_db: int = -42,
    skip_trim: bool = False,
) -> tuple[dict, bool]:
    ffmpeg = require_binary("ffmpeg")
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    trim_filter = (
        f"silenceremove=start_periods=1:start_duration=0.05:start_silence=0.10:"
        f"start_threshold={silence_threshold_db}dB:detection=peak,"
        f"areverse,"
        f"silenceremove=start_periods=1:start_duration=0.05:start_silence=0.10:"
        f"start_threshold={silence_threshold_db}dB:detection=peak,"
        f"areverse,"
    )
    norm_filter = "loudnorm=I=-16:TP=-1.5:LRA=11"

    used_trim = not skip_trim
    af = f"{trim_filter}{norm_filter}" if used_trim else norm_filter

    def _run_convert(filter_chain: str) -> None:
        cmd = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(src_audio),
            "-af",
            filter_chain,
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
        proc = run_cmd(cmd)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg reference preprocessing failed: {proc.stderr.strip()}")

    _run_convert(af)
    info = probe_audio(out_wav)

    # Safety fallback if silence threshold trimmed too aggressively on a quiet recording
    if used_trim and info["duration_sec"] < 1.5:
        print(
            "[warn] Silence trimming removed too much audio (< 1.5s); retrying without trim.",
            file=sys.stderr,
        )
        used_trim = False
        _run_convert(norm_filter)
        info = probe_audio(out_wav)

    return info, used_trim


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert and clean the latest recording in voice_private/ to 24kHz mono 16-bit WAV."
    )
    parser.add_argument(
        "--private-dir",
        type=Path,
        default=EPISODE_DIR / "voice_private",
        help="Directory holding raw private recordings (default: episodes/07-qwen3-tts/voice_private)",
    )
    parser.add_argument(
        "--ref-audio",
        type=Path,
        default=None,
        help="Explicit input audio file path (overrides auto-detection in --private-dir)",
    )
    parser.add_argument(
        "--ref-text",
        type=Path,
        default=None,
        help="Path to reference transcript text file (default: <private-dir>/ref_text.txt)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=EPISODE_DIR / "_work" / "ref_clean.wav",
        help="Cleaned reference WAV output path (default: episodes/07-qwen3-tts/_work/ref_clean.wav)",
    )
    parser.add_argument(
        "--meta-output",
        type=Path,
        default=EPISODE_DIR / "_work" / "ref_meta.json",
        help="Metadata JSON output path (default: episodes/07-qwen3-tts/_work/ref_meta.json)",
    )
    parser.add_argument(
        "--min-sec",
        type=float,
        default=3.0,
        help="Minimum allowed cleaned duration in seconds (default: 3.0)",
    )
    parser.add_argument(
        "--max-sec",
        type=float,
        default=15.0,
        help="Maximum allowed cleaned duration in seconds (default: 15.0)",
    )
    parser.add_argument(
        "--silence-threshold-db",
        type=int,
        default=-42,
        help="Silence threshold in dB for leading/trailing trim (default: -42)",
    )
    parser.add_argument(
        "--skip-trim",
        action="store_true",
        help="Skip leading/trailing silence removal",
    )
    parser.add_argument(
        "--allow-any-length",
        action="store_true",
        help="Do not fail if duration falls outside [--min-sec, --max-sec]",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    src_audio = args.ref_audio or find_latest_audio(args.private_dir)
    if src_audio is None or not src_audio.exists():
        print(
            f"[error] No recording found in {args.private_dir}.\n"
            f"Put a 6-9s recording ({', '.join(sorted(AUDIO_EXTS))}) into voice_private/ and retry.",
            file=sys.stderr,
        )
        return 2

    ref_text_path = args.ref_text or (args.private_dir / "ref_text.txt")
    ref_text = ""
    if ref_text_path.exists():
        ref_text = ref_text_path.read_text(encoding="utf-8").strip()

    raw_info = probe_audio(src_audio)
    clean_info, used_trim = clean_reference_audio(
        src_audio,
        args.output,
        silence_threshold_db=args.silence_threshold_db,
        skip_trim=args.skip_trim,
    )
    loud = measure_loudness(args.output, target_lufs=-16.0, target_tp=-1.5)

    dur = clean_info["duration_sec"]
    duration_ok = args.min_sec <= dur <= args.max_sec
    if not duration_ok and not args.allow_any_length:
        print(
            f"[error] Cleaned reference duration is {dur:.2f}s (expected {args.min_sec:.1f}-{args.max_sec:.1f}s). "
            "Re-record a 6-9s clip or pass --allow-any-length.",
            file=sys.stderr,
        )
        return 3

    if dur < 6.0 or dur > 9.5:
        print(
            f"[note] Cleaned reference duration is {dur:.2f}s (ideal range is 6-9s, proceeding anyway)."
        )

    meta = {
        "updated_at": now_iso(),
        "source_ext": src_audio.suffix.lower(),
        "raw_duration_sec": raw_info["duration_sec"],
        "cleaned_output": str(args.output),
        "trimmed_silence": used_trim,
        "duration_sec": dur,
        "codec": clean_info["codec"],
        "sample_rate_hz": clean_info["sample_rate_hz"],
        "channels": clean_info["channels"],
        "size_bytes": clean_info["size_bytes"],
        "integrated_lufs": round(loud["input_i"], 2),
        "true_peak_dbtp": round(loud["input_tp"], 2),
        "ref_text_chars": len(ref_text),
        "ref_text_present": bool(ref_text),
    }
    save_json(args.meta_output, meta)

    print(
        f"[ok] Reference prepared -> {args.output}\n"
        f"     raw={raw_info['duration_sec']:.2f}s -> clean={dur:.2f}s | "
        f"{clean_info['sample_rate_hz']}Hz {clean_info['channels']}ch {clean_info['codec']} | "
        f"{meta['integrated_lufs']} LUFS / {meta['true_peak_dbtp']} dBTP | "
        f"ref_text={meta['ref_text_chars']} chars"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
