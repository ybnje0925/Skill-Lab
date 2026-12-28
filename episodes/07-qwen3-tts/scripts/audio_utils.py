#!/usr/bin/env python3
"""Shared FFmpeg, loudness mastering, ffprobe, and metrics utilities for EP.07."""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EPISODE_DIR = Path(__file__).resolve().parent.parent


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise FileNotFoundError(
            f"'{name}' executable was not found on PATH. Install FFmpeg and retry."
        )
    return path


def run_cmd(cmd: list[str], *, capture: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        check=False,
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def probe_audio(path: Path) -> dict[str, Any]:
    ffprobe = require_binary("ffprobe")
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration,size,bit_rate:stream=codec_name,sample_rate,channels,bit_rate",
        "-select_streams",
        "a:0",
        "-of",
        "json",
        str(path),
    ]
    proc = run_cmd(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {proc.stderr.strip()}")

    data = json.loads(proc.stdout)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    stream = streams[0] if streams else {}

    duration = float(fmt.get("duration") or 0.0)
    size_bytes = int(fmt.get("size") or path.stat().st_size)
    bit_rate_raw = stream.get("bit_rate") or fmt.get("bit_rate")
    bit_rate = int(bit_rate_raw) if bit_rate_raw and str(bit_rate_raw).isdigit() else None

    return {
        "duration_sec": round(duration, 3),
        "codec": stream.get("codec_name") or "unknown",
        "sample_rate_hz": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": int(stream["channels"]) if stream.get("channels") else None,
        "bit_rate_bps": bit_rate,
        "size_bytes": size_bytes,
    }


def _extract_loudnorm_json(stderr_text: str) -> dict[str, str]:
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, flags=re.DOTALL)
    if not matches:
        raise RuntimeError(
            "Could not parse FFmpeg loudnorm JSON output.\n"
            f"Last stderr lines:\n{stderr_text[-800:]}"
        )
    return json.loads(matches[-1])


def measure_loudness(
    path: Path,
    *,
    target_lufs: float = -14.0,
    target_tp: float = -1.0,
    target_lra: float = 11.0,
) -> dict[str, float]:
    ffmpeg = require_binary("ffmpeg")
    af = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json"
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-nostats",
        "-i",
        str(path),
        "-af",
        af,
        "-f",
        "null",
        "-",
    ]
    proc = run_cmd(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm measurement failed: {proc.stderr.strip()}")

    raw = _extract_loudnorm_json(proc.stderr)
    return {
        "input_i": float(raw["input_i"]),
        "input_tp": float(raw["input_tp"]),
        "input_lra": float(raw["input_lra"]),
        "input_thresh": float(raw["input_thresh"]),
        "target_offset": float(raw["target_offset"]),
    }


def master_to_mp3(
    input_path: Path,
    output_path: Path,
    *,
    target_lufs: float = -14.0,
    target_tp: float = -1.0,
    target_lra: float = 11.0,
    sample_rate: int = 48000,
    bitrate: str = "192k",
    tail_sec: float = 0.0,
) -> dict[str, Any]:
    """Two-pass EBU R128 mastering to MP3, then re-measures the written MP3."""
    ffmpeg = require_binary("ffmpeg")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pass1 = measure_loudness(
        input_path,
        target_lufs=target_lufs,
        target_tp=target_tp,
        target_lra=target_lra,
    )

    af_pass2 = (
        f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={pass1['input_i']}:measured_TP={pass1['input_tp']}:"
        f"measured_LRA={pass1['input_lra']}:measured_thresh={pass1['input_thresh']}:"
        f"offset={pass1['target_offset']}:linear=true:print_format=summary"
    )
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "warning",
        "-i",
        str(input_path),
        "-af",
        af_pass2,
        "-ar",
        str(sample_rate),
        "-ac",
        "1",
        "-c:a",
        "libmp3lame",
        "-b:a",
        bitrate,
    ]

    # Dynamic loudnorm can miss the target on speech with brief, sharp peaks.
    # Re-encode from the source, reserving headroom for MP3 reconstruction.
    gain_db = 0.0
    ceiling_db = target_tp - 0.15
    padding = f",apad=pad_dur={tail_sec}" if tail_sec else ""
    with tempfile.TemporaryDirectory(dir=output_path.parent) as tmp:
        candidate = Path(tmp) / output_path.name
        for attempt in range(6):
            filters = af_pass2
            if attempt:
                limit = 10 ** (ceiling_db / 20)
                filters += (
                    f",aresample=192000,volume={gain_db}dB,"
                    f"alimiter=limit={limit}:attack=2:release=12:level=false:latency=true"
                )
            cmd[cmd.index("-af") + 1] = filters + padding
            proc = run_cmd([*cmd, str(candidate)])
            if proc.returncode != 0:
                raise RuntimeError(f"FFmpeg mastering failed: {proc.stderr.strip()}")
            final_loud = measure_loudness(
                candidate, target_lufs=target_lufs, target_tp=target_tp, target_lra=target_lra
            )
            error_db = target_lufs - final_loud["input_i"]
            excess_db = max(0.0, final_loud["input_tp"] - target_tp)
            if abs(error_db) <= 0.5 and excess_db == 0:
                candidate.replace(output_path)
                break
            if not math.isfinite(error_db):
                raise ValueError(f"Cannot normalize silent audio: {input_path}")
            gain_db += error_db
            ceiling_db -= excess_db
        else:
            raise RuntimeError(f"MP3 outside loudness limits: {output_path} {final_loud}")

    return {
        **probe_audio(output_path),
        "integrated_lufs": round(final_loud["input_i"], 2),
        "true_peak_dbtp": round(final_loud["input_tp"], 2),
        "lra_lu": round(final_loud["input_lra"], 2),
        "target_lufs": target_lufs,
        "target_tp_dbtp": target_tp,
    }


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def load_json(path: Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
    if not path.exists():
        return dict(default or {})
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def save_metrics_bundle(metrics_path: Path, data: dict[str, Any], tracks_doc: dict[str, Any] | None = None) -> None:
    """Save metrics.json and a companion metrics-data.js so compare.html works over file:// and http://."""
    save_json(metrics_path, data)
    js_path = metrics_path.with_name("metrics-data.js")
    payload = {
        "metrics": data,
        "tracksDoc": tracks_doc,
    }
    js_body = (
        "// Auto-generated by EP.07 audio scripts for zero-CORS local/HTTP loading.\n"
        f"window.EP07_DATA = {json.dumps(payload, ensure_ascii=False, indent=2)};\n"
    )
    tmp = js_path.with_suffix(".js.tmp")
    tmp.write_text(js_body, encoding="utf-8")
    tmp.replace(js_path)
