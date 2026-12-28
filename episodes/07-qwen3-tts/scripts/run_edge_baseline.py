#!/usr/bin/env python3
"""Generate Edge TTS baseline (Group A: ko-KR-InJoonNeural) and master to -14 LUFS."""

from __future__ import annotations

import argparse
import asyncio
import time
from pathlib import Path
from typing import Any

from audio_utils import (
    EPISODE_DIR,
    load_json,
    master_to_mp3,
    now_iso,
    save_metrics_bundle,
)


async def _synthesize_edge(text: str, voice: str, rate: str, pitch: str, out_path: Path) -> None:
    import edge_tts

    out_path.parent.mkdir(parents=True, exist_ok=True)
    communicator = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicator.save(str(out_path))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate Edge TTS baseline tracks (A) and master to -14 LUFS / <= -1.0 dBTP."
    )
    parser.add_argument(
        "--tracks",
        type=Path,
        default=EPISODE_DIR / "tracks.json",
        help="Path to tracks.json (default: episodes/07-qwen3-tts/tracks.json)",
    )
    parser.add_argument(
        "--voice",
        default="ko-KR-InJoonNeural",
        help="Edge TTS voice name (default: ko-KR-InJoonNeural)",
    )
    parser.add_argument(
        "--rate",
        default="+0%",
        help="Edge TTS speaking rate adjustment (default: +0%%)",
    )
    parser.add_argument(
        "--pitch",
        default="+0Hz",
        help="Edge TTS pitch adjustment (default: +0Hz)",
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
        help="Temporary working directory for raw TTS before mastering",
    )
    parser.add_argument(
        "--metrics",
        type=Path,
        default=EPISODE_DIR / "metrics.json",
        help="Metrics JSON path to update (default: episodes/07-qwen3-tts/metrics.json)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    tracks_doc = load_json(args.tracks)
    tracks = tracks_doc.get("tracks", [])
    if not tracks:
        raise RuntimeError(f"No tracks found in {args.tracks}")

    loud_cfg = tracks_doc.get("loudness_target", {})
    target_lufs = float(loud_cfg.get("integrated_lufs", -14.0))
    target_tp = float(loud_cfg.get("true_peak_dbtp", -1.0))
    target_lra = float(loud_cfg.get("lra", 11.0))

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

    metrics.setdefault("systems", {})["edge"] = {
        "label": "A · Edge TTS",
        "engine": "edge-tts",
        "voice": args.voice,
        "rate": args.rate,
        "pitch": args.pitch,
        "status": "ready",
        "updated_at": now_iso(),
    }

    for track in tracks:
        tid = track["id"]
        text = track["text"]
        raw_mp3 = args.work_dir / f"{tid}-edge-raw.mp3"
        final_mp3 = args.out_dir / f"{tid}-edge.mp3"

        t0 = time.perf_counter()
        asyncio.run(_synthesize_edge(text, args.voice, args.rate, args.pitch, raw_mp3))
        gen_elapsed = round(time.perf_counter() - t0, 3)

        t1 = time.perf_counter()
        stats = master_to_mp3(
            raw_mp3,
            final_mp3,
            target_lufs=target_lufs,
            target_tp=target_tp,
            target_lra=target_lra,
        )
        master_elapsed = round(time.perf_counter() - t1, 3)

        track_entry: dict[str, Any] = metrics.setdefault("tracks", {}).setdefault(
            tid,
            {
                "id": tid,
                "label": track.get("label", tid),
                "category": track.get("category", ""),
                "text_chars": len(text),
            },
        )
        track_entry["label"] = track.get("label", tid)
        track_entry["category"] = track.get("category", "")
        track_entry["text_chars"] = len(text)
        track_entry["edge"] = {
            "file": f"media/{final_mp3.name}",
            "voice": args.voice,
            "generation_sec": gen_elapsed,
            "mastering_sec": master_elapsed,
            "updated_at": now_iso(),
            **stats,
        }

        print(
            f"[ok] {tid} Edge TTS -> {final_mp3}\n"
            f"     gen={gen_elapsed:.2f}s | dur={stats['duration_sec']:.2f}s | "
            f"{stats['codec']} {stats['sample_rate_hz']}Hz {stats['size_bytes']}B | "
            f"{stats['integrated_lufs']} LUFS / {stats['true_peak_dbtp']} dBTP"
        )

    qwen_ready = all(
        (args.out_dir / f"{t['id']}-qwen3.mp3").exists() for t in tracks
    )
    metrics["stage"] = "stage2_complete" if qwen_ready else "stage1_baseline_ready"
    metrics["updated_at"] = now_iso()
    save_metrics_bundle(args.metrics, metrics, tracks_doc)
    print(f"[ok] Updated metrics -> {args.metrics}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
