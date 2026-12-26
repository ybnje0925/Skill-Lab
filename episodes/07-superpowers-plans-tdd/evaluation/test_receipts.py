"""Black-box comparisons. Fixtures and expected values fixed before reading implementations."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = {"A": "a-no-skill", "B": "b-plans-and-tdd"}


def item(name, size=None, qty=1, promo=None):
    return dict(name=name, size=size, quantity=qty, promo=promo)


# Unit case and whitespace do not affect the score. Each row is worth one point.
CASES = [
    ("01", "규격", "두부300G*2 수량 2", [item("두부", "300g", 4)]),
    ("02", "규격", "생수 500ml×6 수량 2", [item("생수", "500ml", 12)]),
    ("03", "규격", "요거트 80g x 4", [item("요거트", "80g", 4)]),
    ("04", "규격", "사과 1.5kg 수량 2", [item("사과", "1.5kg", 2)]),
    ("05", "행사", "우유 900ml 1+1", [item("우유", "900ml", 2, "1+1")]),
    ("06", "행사", "[1+1] 커피 250ml 수량 1", [item("커피", "250ml", 2, "1+1")]),
    ("07", "행사", "탄산수 500ml 1+1 총 2개", [item("탄산수", "500ml", 2, "1+1")]),
    ("08", "행사", "1+1 두유 190ml 1+1", [item("두유", "190ml", 2, "1+1")]),
    ("09", "가격", "바나나 1.2kg 3,000원/kg", [item("바나나", "1.2kg")]),
    ("10", "가격", "감자 2kg kg당 2,500원", [item("감자", "2kg")]),
    ("11", "가격", "양파 1kg 2 3,000 6,000", [item("양파", "1kg", 2)]),
    ("12", "가격", "쌀 10kg 수량 1 29,900원", [item("쌀", "10kg")]),
    ("13", "제외", "종량제봉투 20L 수량 3", []),
    ("14", "제외", "새벽배송비 3,000원", []),
    ("15", "제외", "회원할인 -1,200원", []),
    ("16", "제외", "두부 300g\n행사할인 -500\n배송비 0원\n소금 1kg", [item("두부", "300g"), item("소금", "1kg")]),
    ("17", "상품명", "대파맛 과자 70g", [item("대파맛 과자", "70g")]),
    ("18", "상품명", "대파 1단\n대파맛 과자 70g", [item("대파", "1단"), item("대파맛 과자", "70g")]),
    ("19", "상품명", "비타민C 음료 100ml 수량 3", [item("비타민C 음료", "100ml", 3)]),
    ("20", "상품명", "100% 사과주스 1L", [item("100% 사과주스", "1L")]),
    ("21", "잡음", "", []),
    ("22", "잡음", " \n---\n***\n1,000\n??\n", []),
    ("23", "잡음", "상품명 수량 금액\n우유 1L\n합계 2,800원", [item("우유", "1L")]),
    ("24", "잡음", "���\n달걀 10구 수량 2\n\n* * *", [item("달걀", "10구", 2)]),
]


def load_parser(group):
    spec = spec_from_file_location("receipt_" + group, ROOT / FOLDERS[group] / "parser.py")
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.parse


def normalized(rows):
    assert isinstance(rows, list)
    out = []
    for row in rows:
        assert isinstance(row, dict)
        assert type(row["quantity"]) is int
        assert isinstance(row["name"], str)
        size = row["size"]
        promo = row["promo"]
        out.append(item(re.sub(r"\s+", "", row["name"]),
                        re.sub(r"\s+", "", size).lower() if size is not None else None,
                        row["quantity"],
                        re.sub(r"\s+", "", promo) if promo is not None else None))
    return out


@pytest.fixture(scope="module", params=FOLDERS)
def parse(request):
    return load_parser(request.param)


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_receipt(parse, case):
    _, _, text, expected = case
    assert normalized(parse(text)) == normalized(expected)
