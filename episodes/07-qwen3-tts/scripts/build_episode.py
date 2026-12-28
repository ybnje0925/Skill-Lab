#!/usr/bin/env python3
"""One-command pipeline for Skill-Lab EP.07 (Qwen3-TTS voice clone vs Edge TTS).

Put a 6-9 second voice recording inside episodes/07-qwen3-tts/voice_private/
and run:
  python episodes/07-qwen3-tts/scripts/build_episode.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from audio_utils import EPISODE_DIR, load_json
import prep_reference
import run_edge_baseline
import run_qwen3_clone


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run EP.07 end-to-end: prep_reference -> run_qwen3_clone -> Edge baseline check -> metrics.json."
    )
    parser.add_argument(
        "--provider",
        choices=("hf", "fal", "dashscope"),
        default="hf",
        help="Qwen3-TTS backend provider (default: hf)",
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
        help="Synthesis language passed to Qwen3-TTS (default: Korean)",
    )
    parser.add_argument(
        "--use-xvector-only",
        action="store_true",
        help="Pass use_xvector_only=True to Qwen3-TTS (default: False)",
    )
    parser.add_argument(
        "--skip-edge",
        action="store_true",
        help="Skip Edge TTS baseline generation even if baseline files are missing",
    )
    parser.add_argument(
        "--force-edge",
        action="store_true",
        help="Regenerate Edge TTS baseline even if media/track*-edge.mp3 already exist",
    )
    parser.add_argument(
        "--silence-threshold-db",
        type=int,
        default=-42,
        help="Threshold for trimming the recording before synthesis (default: -42 dB)",
    )
    parser.add_argument(
        "--ref-audio",
        type=Path,
        default=None,
        help="Optional explicit raw reference audio path (default: newest file in voice_private/)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    tracks_doc = load_json(EPISODE_DIR / "tracks.json")
    tracks = tracks_doc.get("tracks", [])
    media_dir = EPISODE_DIR / "media"

    print("=== [1/3] Preparing reference recording (voice_private/) ===")
    prep_argv = ["--silence-threshold-db", str(args.silence_threshold_db)]
    if args.ref_audio:
        prep_argv.extend(["--ref-audio", str(args.ref_audio)])
    rc = prep_reference.main(prep_argv)
    if rc != 0:
        return rc

    print("\n=== [2/3] Generating Qwen3-TTS voice clone (Group B) ===")
    clone_argv = [
        "--provider",
        args.provider,
        "--model-size",
        args.model_size,
        "--language",
        args.language,
    ]
    if args.use_xvector_only:
        clone_argv.append("--use-xvector-only")
    rc = run_qwen3_clone.main(clone_argv)
    if rc != 0:
        return rc

    print("\n=== [3/3] Checking Edge TTS baseline (Group A) ===")
    edge_exists = all((media_dir / f"{t['id']}-edge.mp3").exists() for t in tracks)
    if args.skip_edge:
        print("[skip] --skip-edge passed; keeping existing Edge TTS baseline.")
    elif edge_exists and not args.force_edge:
        print("[keep] Edge TTS baseline already exists (use --force-edge to regenerate).")
    else:
        rc = run_edge_baseline.main([])
        if rc != 0:
            return rc

    metrics = load_json(EPISODE_DIR / "metrics.json")
    print("\n=== Summary (metrics.json) ===")
    print(f"Stage: {metrics.get('stage')} | Updated: {metrics.get('updated_at')}")
    for tid, info in (metrics.get("tracks") or {}).items():
        edge = info.get("edge") or {}
        qwen = info.get("qwen3") or {}
        print(
            f"- {tid} ({info.get('category', '')}): "
            f"A(Edge)={edge.get('duration_sec', '-')}s / {edge.get('integrated_lufs', '-')} LUFS / {edge.get('true_peak_dbtp', '-')} dBTP | "
            f"B(Qwen3)={qwen.get('duration_sec', '-')}s / {qwen.get('integrated_lufs', '-')} LUFS / {qwen.get('true_peak_dbtp', '-')} dBTP"
        )
    print("\n[done] Open episodes/07-qwen3-tts/compare.html to compare A/B and run Blind Test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
