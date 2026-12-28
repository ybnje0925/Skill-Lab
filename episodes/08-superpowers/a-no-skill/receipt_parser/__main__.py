"""CLI entry point for receipt_parser (`python -m receipt_parser`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .parser import parse_receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="receipt_parser",
        description="한국 마트 영수증·주문내역 파서 (품목·규격×수량·1+1·비식품)",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="입력 텍스트 파일 경로 (생략 시 표준입력에서 읽음)",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="들여쓰기 없이 한 줄 JSON 출력",
    )
    args = parser.parse_args(argv)

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    result = parse_receipt(text)
    indent = None if args.compact else 2
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=indent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
