"""Reproducible evaluator for Skill-Lab EP.08 (a-no-skill vs b-superpowers).

Executes all 32 hidden receipt edge cases from tests/test_hidden_receipts.py,
collects file/LOC statistics from disk without modifying A or B, and writes
metrics.json + metrics-data.js.
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

EP_ROOT = Path(__file__).resolve().parent
TESTS_DIR = EP_ROOT / "tests"
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import test_hidden_receipts as suite  # noqa: E402


FAILURE_DIAGNOSIS: dict[tuple[str, str], str] = {
    ("H11", "B"): "1L+200ml 증량 표기를 미지원해 200ml만 추출하고 상품명에 '1L+'가 남음 (200ml != 1200ml).",
    ("H14", "A"): "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류.",
    ("H14", "B"): "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류.",
    ("H25", "A"): "반품 음수 행(-1, -2,980)을 인식하지 못해 수량 +1, 금액 None 품목으로 추가 (순수량 2, 순합계 2,980원).",
    ("H25", "B"): "반품 음수 행(-1, -2,980)의 마이너스 부호를 무시해 +2,980원 양수 구매로 오집계 (순합계 5,960원).",
    ("H26", "B"): "POS 2줄 분리(품목명 행 + 바코드/가격 행) 미병합 — 바코드 '8801114100011'을 별도 식품 품목으로 분리.",
    ("H27", "B"): "온라인 2줄 분리(상품명 행 + '11,980원 · 2개' 행) 미병합 — '11,980원 ·'을 별도 식품 품목으로 분리.",
    ("H28", "A"): "영수증 푸터의 '카드승인번호: 12345678'을 메타행으로 거르지 못해 식품 품목 1건이 추가 혼입.",
    ("H28", "B"): "영수증 푸터의 '소계', '카드승인번호: 12345678', '감사합니다.' 3줄이 식품 품목으로 혼입.",
    ("H29", "A"): "단독 13자리 바코드('8801234567890')를 제거한 뒤 상품명이 비자 원문으로 폴백해 식품 품목 1건 생성.",
    ("H30", "B"): "영수증 푸터의 '카드결제 30,600'을 메타행으로 거르지 못해 식품 품목(30,600원)으로 혼입.",
}


def _count_files(base: Path, rel_paths: list[str]) -> dict:
    files = []
    total_lines = 0
    total_bytes = 0
    max_lines = 0
    max_file = ""
    for rel in rel_paths:
        p = base / rel
        text = p.read_text(encoding="utf-8")
        lines = len(text.splitlines())
        size = p.stat().st_size
        total_lines += lines
        total_bytes += size
        if lines > max_lines:
            max_lines = lines
            max_file = rel
        files.append({"path": rel, "lines": lines, "bytes": size})
    return {
        "count": len(files),
        "lines": total_lines,
        "bytes": total_bytes,
        "max_lines": max_lines,
        "max_file": max_file,
        "files": files,
    }


def main() -> None:
    a_root = EP_ROOT / "a-no-skill"
    b_root = EP_ROOT / "b-superpowers"

    a_prod_paths = [
        "receipt_parser/__init__.py",
        "receipt_parser/__main__.py",
        "receipt_parser/models.py",
        "receipt_parser/patterns.py",
        "receipt_parser/classifier.py",
        "receipt_parser/parser.py",
    ]
    a_test_paths = ["test_receipt_parser.py"]

    b_prod_paths = [
        "mart_receipt_parser/__init__.py",
        "mart_receipt_parser/models.py",
        "mart_receipt_parser/normalizer.py",
        "mart_receipt_parser/promo_parser.py",
        "mart_receipt_parser/spec_parser.py",
        "mart_receipt_parser/classifier.py",
        "mart_receipt_parser/parser.py",
    ]
    b_test_paths = [
        "tests/test_normalizer.py",
        "tests/test_promo_parser.py",
        "tests/test_spec_parser.py",
        "tests/test_classifier.py",
        "tests/test_parser.py",
    ]
    b_doc_paths = ["docs/design.md", "docs/plan.md"]

    a_prod = _count_files(a_root, a_prod_paths)
    a_test = _count_files(a_root, a_test_paths)
    b_prod = _count_files(b_root, b_prod_paths)
    b_test = _count_files(b_root, b_test_paths)
    b_doc = _count_files(b_root, b_doc_paths)

    cases_out = []
    a_pass = 0
    b_pass = 0
    a_bugs = []
    b_bugs = []

    for cid, category, title, fn in suite.HIDDEN_CASES:
        entry: dict = {
            "id": cid,
            "category": category,
            "title": title,
            "a_pass": False,
            "b_pass": False,
            "a_note": "PASS",
            "b_note": "PASS",
        }
        for key in ("A", "B"):
            try:
                fn(suite.ADAPTERS[key])
                if key == "A":
                    entry["a_pass"] = True
                    a_pass += 1
                else:
                    entry["b_pass"] = True
                    b_pass += 1
            except AssertionError:
                diag = FAILURE_DIAGNOSIS.get((cid, key), "Assertion failed")
                if key == "A":
                    entry["a_note"] = diag
                    a_bugs.append({"case_id": cid, "category": category, "title": title, "detail": diag})
                else:
                    entry["b_note"] = diag
                    b_bugs.append({"case_id": cid, "category": category, "title": title, "detail": diag})
            except Exception as exc:  # pragma: no cover
                tb_line = traceback.format_exc().splitlines()[-1]
                if key == "A":
                    entry["a_note"] = f"{type(exc).__name__}: {tb_line}"
                    a_bugs.append({"case_id": cid, "category": category, "title": title, "detail": entry["a_note"]})
                else:
                    entry["b_note"] = f"{type(exc).__name__}: {tb_line}"
                    b_bugs.append({"case_id": cid, "category": category, "title": title, "detail": entry["b_note"]})
        cases_out.append(entry)

    total_cases = len(cases_out)
    metrics = {
        "episode": "EP.08",
        "slug": "08-superpowers",
        "date": "2026-12-28",
        "model": "Gemini 4 Neon (High)",
        "prompt": "한국 마트 영수증·주문내역 문자열에서 품목·규격×수량·1+1·비식품을 파싱하는 Python 모듈 만들어줘",
        "hidden_suite": {
            "total_cases": total_cases,
            "a_passed": a_pass,
            "a_failed": total_cases - a_pass,
            "a_pass_rate": round(a_pass / total_cases * 100, 1),
            "b_passed": b_pass,
            "b_failed": total_cases - b_pass,
            "b_pass_rate": round(b_pass / total_cases * 100, 1),
            "both_passed": sum(1 for c in cases_out if c["a_pass"] and c["b_pass"]),
            "both_failed": sum(1 for c in cases_out if not c["a_pass"] and not c["b_pass"]),
            "a_only_passed": [c["id"] for c in cases_out if c["a_pass"] and not c["b_pass"]],
            "b_only_passed": [c["id"] for c in cases_out if c["b_pass"] and not c["a_pass"]],
        },
        "a_no_skill": {
            "label": "A · 스킬 없음 (Baseline)",
            "package": "receipt_parser",
            "duration_seconds": 392,
            "duration_label": "6분 32초",
            "workflow_steps": ["단일 구현", "unittest 15건 작성·실행", "실패 6건 수정 후 2건 보강"],
            "self_tests_passed": 15,
            "self_tests_total": 15,
            "prod_files": a_prod["count"],
            "prod_lines": a_prod["lines"],
            "prod_max_file": a_prod["max_file"],
            "prod_max_lines": a_prod["max_lines"],
            "test_files": a_test["count"],
            "test_lines": a_test["lines"],
            "doc_files": 0,
            "doc_lines": 0,
            "total_files": a_prod["count"] + a_test["count"],
            "total_lines": a_prod["lines"] + a_test["lines"],
            "total_bytes": a_prod["bytes"] + a_test["bytes"],
            "files_breakdown": a_prod["files"] + a_test["files"],
            "bugs_found": a_bugs,
        },
        "b_superpowers": {
            "label": "B · superpowers (설계→계획→TDD→검증)",
            "package": "mart_receipt_parser",
            "duration_seconds": 570,
            "duration_label": "9분 30초",
            "workflow_steps": [
                "brainstorming → docs/design.md (215줄)",
                "writing-plans → docs/plan.md (281줄)",
                "test-driven-development 6회 Red-Green-Refactor (135 tests)",
                "verification-before-completion 최종 검증",
            ],
            "self_tests_passed": 135,
            "self_tests_total": 135,
            "prod_files": b_prod["count"],
            "prod_lines": b_prod["lines"],
            "prod_max_file": b_prod["max_file"],
            "prod_max_lines": b_prod["max_lines"],
            "test_files": b_test["count"],
            "test_lines": b_test["lines"],
            "doc_files": b_doc["count"],
            "doc_lines": b_doc["lines"],
            "total_files": b_prod["count"] + b_test["count"] + b_doc["count"] + 1,  # +pyproject.toml
            "total_lines": b_prod["lines"] + b_test["lines"] + b_doc["lines"] + 3,
            "total_bytes": b_prod["bytes"] + b_test["bytes"] + b_doc["bytes"] + (b_root / "pyproject.toml").stat().st_size,
            "files_breakdown": b_doc["files"] + b_prod["files"] + b_test["files"],
            "bugs_found": b_bugs,
        },
        "cases": cases_out,
    }

    (EP_ROOT / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (EP_ROOT / "metrics-data.js").write_text(
        "window.EP08_METRICS = " + json.dumps(metrics, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )

    print(
        f"EVAL DONE: total={total_cases} | "
        f"A={a_pass}/{total_cases} ({metrics['hidden_suite']['a_pass_rate']}%) | "
        f"B={b_pass}/{total_cases} ({metrics['hidden_suite']['b_pass_rate']}%) | "
        f"A_only={metrics['hidden_suite']['a_only_passed']} | "
        f"B_only={metrics['hidden_suite']['b_only_passed']}"
    )


if __name__ == "__main__":
    main()
