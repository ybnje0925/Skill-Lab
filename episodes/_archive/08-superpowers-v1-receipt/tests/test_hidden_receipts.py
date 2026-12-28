"""Fair, shared hidden edge-case test suite for Skill-Lab EP.08 (A vs B).

Runs 30 realistic Korean mart receipt & online/delivery order edge cases against
both Worker A (a-no-skill) and Worker B (b-superpowers) through a thin,
schema-normalizing adapter without modifying either implementation.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pytest

EP_ROOT = Path(__file__).resolve().parent.parent
A_DIR = EP_ROOT / "a-no-skill"
B_DIR = EP_ROOT / "b-superpowers"

for _p in (str(A_DIR), str(B_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import receipt_parser as parser_a  # noqa: E402
import mart_receipt_parser as parser_b  # noqa: E402


@dataclass
class NormItem:
    name: str
    is_non_food: bool
    pack_count: int
    order_qty: int | float
    paid_units: int | float
    free_units: int | float
    total_units: int | float
    total_base_amount: float | None
    base_unit: str | None
    has_promo: bool
    promo_label: str | None
    net_price: int | None
    discount_amount: int


@dataclass
class NormResult:
    items: list[NormItem]
    food_items: list[NormItem]
    non_food_items: list[NormItem]


def _run_a(text: str) -> NormResult:
    res = parser_a.parse_receipt(text)
    norm_items: list[NormItem] = []
    for it in res.items:
        pack = it.spec.pack_count if it.spec else 1
        bonus_ea = 0
        if (
            it.spec
            and it.spec.bonus_value
            and it.spec.bonus_unit
            and it.spec.bonus_unit in {"개", "입", "봉", "팩", "캔", "병", "매", "롤", "구", "포", "정"}
        ):
            bonus_ea = int(it.spec.bonus_value)
        units_per_pack = pack + bonus_ea
        paid_units = it.paid_quantity * pack
        free_units = it.free_quantity * pack + bonus_ea * it.received_quantity
        total_units = it.received_quantity * units_per_pack
        norm_items.append(
            NormItem(
                name=it.name,
                is_non_food=it.is_non_food,
                pack_count=units_per_pack,
                order_qty=it.quantity,
                paid_units=paid_units,
                free_units=free_units,
                total_units=total_units,
                total_base_amount=it.spec.total_base_amount if it.spec else None,
                base_unit=it.spec.base_unit if it.spec else None,
                has_promo=it.has_promotion,
                promo_label=it.promotion.label if it.promotion else None,
                net_price=it.net_price,
                discount_amount=it.discount_amount,
            )
        )
    return NormResult(
        items=norm_items,
        food_items=[x for x in norm_items if not x.is_non_food],
        non_food_items=[x for x in norm_items if x.is_non_food],
    )


def _run_b(text: str) -> NormResult:
    res = parser_b.parse_receipt(text)
    norm_items: list[NormItem] = []
    for it in res.items:
        pack = it.spec.pack_count if it.spec else 1
        norm_items.append(
            NormItem(
                name=it.name,
                is_non_food=it.is_non_food,
                pack_count=pack,
                order_qty=it.quantity,
                paid_units=it.paid_units,
                free_units=it.free_units,
                total_units=it.total_units,
                total_base_amount=it.total_base_amount,
                base_unit=it.base_unit,
                has_promo=it.promo is not None,
                promo_label=it.promo.label if it.promo else None,
                net_price=it.total_price,
                discount_amount=it.discount_amount,
            )
        )
    return NormResult(
        items=norm_items,
        food_items=[x for x in norm_items if not x.is_non_food],
        non_food_items=[x for x in norm_items if x.is_non_food],
    )


ADAPTERS: dict[str, Callable[[str], NormResult]] = {
    "A": _run_a,
    "B": _run_b,
}


def _approx(actual: float | None, expected: float, tol: float = 0.01) -> bool:
    return actual is not None and math.isclose(actual, expected, rel_tol=0.0, abs_tol=tol)


# ---------------------------------------------------------------------------
# 30 Hidden Edge Cases (7 Categories)
# ---------------------------------------------------------------------------


def case_h01(run: Callable[[str], NormResult]) -> None:
    """H01: 온라인 1+1 1개 주문 -> 유료1+무료1=총2개, 2000ml."""
    res = run("[1+1] 서울우유 나100% 1L / 1개 / 2,980원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.has_promo
    assert it.paid_units == 1 and it.free_units == 1 and it.total_units == 2
    assert it.base_unit == "ml" and _approx(it.total_base_amount, 2000.0)
    assert it.net_price == 2980


def case_h02(run: Callable[[str], NormResult]) -> None:
    """H02: POS 1+1 + 하위 할인행 이중 계산 방지."""
    text = (
        "001 [1+1] 풀무원 국산콩두부 300g    2,500   2   5,000\n"
        "    └ 1+1 행사할인                    -2,500"
    )
    res = run(text)
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.has_promo
    assert it.paid_units == 1 and it.free_units == 1 and it.total_units == 2
    assert it.base_unit == "g" and _approx(it.total_base_amount, 600.0)
    assert it.discount_amount == 2500 and it.net_price == 2500


def case_h03(run: Callable[[str], NormResult]) -> None:
    """H03: POS 2+1 + 하위 할인행 결합."""
    text = (
        "코카콜라 제로 500ml    1,800   3   5,400\n"
        "  └ 2+1 행사할인                     -1,800"
    )
    res = run(text)
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.has_promo
    assert it.paid_units == 2 and it.free_units == 1 and it.total_units == 3
    assert it.base_unit == "ml" and _approx(it.total_base_amount, 1500.0)
    assert it.discount_amount == 1800 and it.net_price == 3600


def case_h04(run: Callable[[str], NormResult]) -> None:
    """H04: 묶음 내 5+1입 기획팩 -> 총 6개, 720g."""
    res = run("농심 신라면 120g (5+1입)  4,980원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 6
    assert it.base_unit == "g" and _approx(it.total_base_amount, 720.0)
    assert it.net_price == 4980


def case_h05(run: Callable[[str], NormResult]) -> None:
    """H05: 쿠폰 할인 하위행 차감."""
    text = (
        "오뚜기 진라면 매운맛 120g*5입   4,500   1   4,500\n"
        "  └ 쿠폰할인                               -1,000"
    )
    res = run(text)
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.discount_amount == 1000
    assert it.net_price == 3500
    assert it.base_unit == "g" and _approx(it.total_base_amount, 600.0)


def case_h06(run: Callable[[str], NormResult]) -> None:
    """H06: 유니코드 곱셈 기호 500ml×6."""
    res = run("제주 삼다수 500ml×6  1개  3,300원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 6
    assert it.base_unit == "ml" and _approx(it.total_base_amount, 3000.0)
    assert it.net_price == 3300


def case_h07(run: Callable[[str], NormResult]) -> None:
    """H07: 소수 리터 1.5L x 2입."""
    res = run("칠성사이다 1.5L x 2입  3,980원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 2
    assert it.base_unit == "ml" and _approx(it.total_base_amount, 3000.0)
    assert it.net_price == 3980


def case_h08(run: Callable[[str], NormResult]) -> None:
    """H08: 별표 팩 200g*3팩 × 주문수량 2개 -> 총 6팩, 1200g."""
    res = run("비비고 사골곰탕 200g*3팩  2개  9,800원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 6
    assert it.base_unit == "g" and _approx(it.total_base_amount, 1200.0)
    assert it.net_price == 9800


def case_h09(run: Callable[[str], NormResult]) -> None:
    """H09: 괄호 중량 (200g) + 수량 3개 -> 600g."""
    res = run("하림 닭가슴살(200g)  3개  8,700원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 3
    assert it.base_unit == "g" and _approx(it.total_base_amount, 600.0)
    assert it.net_price == 8700


def case_h10(run: Callable[[str], NormResult]) -> None:
    """H10: 괄호 내입수 외부 곱 (120g*5입) x 2 -> 총 10개, 1200g."""
    res = run("삼양 불닭볶음면 (120g*5입) x 2  10,800원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 10
    assert it.base_unit == "g" and _approx(it.total_base_amount, 1200.0)
    assert it.net_price == 10800


def case_h11(run: Callable[[str], NormResult]) -> None:
    """H11: 중량 증량 표기 1L+200ml -> 1200ml."""
    res = run("매일 소화가 잘되는 우유 1L+200ml  1개  3,280원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.base_unit == "ml" and _approx(it.total_base_amount, 1200.0)
    assert it.net_price == 3280


def case_h12(run: Callable[[str], NormResult]) -> None:
    """H12: 비식품 — 세탁세제·주방세제."""
    text = "퍼실 파워젤 세탁세제 2.7L  15,900원\n자연퐁 주방세제 레몬 1L  5,900원"
    res = run(text)
    assert len(res.items) == 2
    assert all(it.is_non_food for it in res.items)


def case_h13(run: Callable[[str], NormResult]) -> None:
    """H13: 비식품 — 화장지·각티슈."""
    text = "크리넥스 3겹 데코앤소프트 화장지 30롤  19,900원\n잘풀리는집 각티슈 200매*3입  6,900원"
    res = run(text)
    assert len(res.items) == 2
    assert all(it.is_non_food for it in res.items)


def case_h14(run: Callable[[str], NormResult]) -> None:
    """H14: 비식품 — 종량제봉투·쇼핑봉투."""
    text = "서울시 종량제봉투 20L 10매  4,900원\n쇼핑봉투(대)  100원"
    res = run(text)
    assert len(res.items) == 2
    assert all(it.is_non_food for it in res.items)


def case_h15(run: Callable[[str], NormResult]) -> None:
    """H15: 비식품 — 일회용품(위생장갑·종이컵)."""
    text = "크린랲 위생장갑 100매  2,500원\n일회용 종이컵 50개입  1,800원"
    res = run(text)
    assert len(res.items) == 2
    assert all(it.is_non_food for it in res.items)


def case_h16(run: Callable[[str], NormResult]) -> None:
    """H16: 비식품 — 건전지(알카라인 AA)."""
    res = run("에너자이저 알카라인 건전지 AA 8입  7,900원")
    assert len(res.items) == 1
    assert res.items[0].is_non_food


def case_h17(run: Callable[[str], NormResult]) -> None:
    """H17: 배달팁은 식품에 섞이지 않고 제외되거나 비식품으로 분리."""
    text = "CJ 햇반 210g*6입  8,980원\n배달팁  3,000원"
    res = run(text)
    assert len(res.food_items) == 1
    assert "햇반" in res.food_items[0].name


def case_h18(run: Callable[[str], NormResult]) -> None:
    """H18: 식품 경계 — 생수·식용유·김치."""
    text = (
        "백산수 생수 2L*6입  6,480원\n"
        "백설 카놀라유 식용유 900ml  4,980원\n"
        "종가집 포기김치 1.9kg  17,900원"
    )
    res = run(text)
    assert len(res.items) == 3
    assert all(not it.is_non_food for it in res.items)


def case_h19(run: Callable[[str], NormResult]) -> None:
    """H19: 식품 경계 — 유아간식(쌀과자·떡뻥) 오분류 방지."""
    text = (
        "베베쿡 유아간식 유기농 쌀과자 30g  3,500원\n"
        "아이배냇 순보들 떡뻥 25g  3,200원"
    )
    res = run(text)
    assert len(res.items) == 2
    assert all(not it.is_non_food for it in res.items)


def case_h20(run: Callable[[str], NormResult]) -> None:
    """H20: 한국어 복합어·브랜드 오탐 방지(풀무원·생크림·칼국수·컵라면)."""
    text = (
        "풀무원 국산콩 두부 300g  2,500원\n"
        "매일 휘핑 생크림 500ml  4,200원\n"
        "농심 멸치 칼국수 98g*5입  4,980원\n"
        "오뚜기 진라면 컵라면 65g  1,100원"
    )
    res = run(text)
    assert len(res.items) == 4
    assert all(not it.is_non_food for it in res.items)


def case_h21(run: Callable[[str], NormResult]) -> None:
    """H21: 식품 경계 — 식용 베이킹소다·치킨랩."""
    text = "식용 베이킹소다 500g  2,900원\n파리바게뜨 치킨랩 180g  5,500원"
    res = run(text)
    assert len(res.items) == 2
    assert all(not it.is_non_food for it in res.items)


def case_h22(run: Callable[[str], NormResult]) -> None:
    """H22: 상품명 숫자·플러스 기호 보호(3분 카레·2% 부족할때·1+등급·비타민B1+B2)."""
    text = (
        "오뚜기 3분 카레 200g  1,500원\n"
        "롯데 2% 부족할때 500ml  1,400원\n"
        "횡성 1+등급 한우 등심 300g  29,800원\n"
        "종근당 비타민B1+B2 60정  12,900원"
    )
    res = run(text)
    assert len(res.items) == 4
    assert all(not it.has_promo for it in res.items)
    assert "3분" in res.items[0].name
    assert "2%" in res.items[1].name
    assert "한우" in res.items[2].name
    assert "비타민" in res.items[3].name


def case_h23(run: Callable[[str], NormResult]) -> None:
    """H23: 전각문자(괄호·곱셈·숫자·쉼표) + 원 표기."""
    res = run("신라면（１２０g×５입）　　４，９８０원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.total_units == 5
    assert it.base_unit == "g" and _approx(it.total_base_amount, 600.0)
    assert it.net_price == 4980


def case_h24(run: Callable[[str], NormResult]) -> None:
    """H24: 다중 공백·탭 혼용 표 형식."""
    text = (
        "001\t서울우유 1000ml\t\t2,980\t2\t5,960\n"
        "002\t삼다수 2L*6입\t\t6,500\t1\t6,500"
    )
    res = run(text)
    assert len(res.items) == 2
    assert res.items[0].base_unit == "ml" and _approx(res.items[0].total_base_amount, 2000.0)
    assert res.items[0].net_price == 5960
    assert res.items[1].base_unit == "ml" and _approx(res.items[1].total_base_amount, 12000.0)
    assert res.items[1].net_price == 6500


def case_h25(run: Callable[[str], NormResult]) -> None:
    """H25: 취소/반품 -1 수량·음수 금액이 양수 구매로 오집계되지 않아야 함."""
    text = (
        "서울우유 1L    2,980   1   2,980\n"
        "서울우유 1L    2,980  -1  -2,980"
    )
    res = run(text)
    # Valid handling: either net sum of prices == 0 (negative line preserved)
    # or cancelled item removed (0 items). Failing mode: treating -1/-2,980 as positive.
    total_net = sum(it.net_price or 0 for it in res.items)
    total_qty = sum(it.order_qty for it in res.items)
    assert total_net == 0 and total_qty == 0


def case_h26(run: Callable[[str], NormResult]) -> None:
    """H26: POS 2줄 분리(1행 품목명, 2행 바코드+단가+수량+금액)."""
    text = (
        "001 풀무원 국산콩두부 300g\n"
        "    8801114100011    2,500   2   5,000"
    )
    res = run(text)
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.base_unit == "g" and _approx(it.total_base_amount, 600.0)
    assert it.net_price == 5000


def case_h27(run: Callable[[str], NormResult]) -> None:
    """H27: 온라인 주문내역 2줄 분리(1행 상품명+규격, 2행 금액·수량)."""
    text = "CJ 비비고 왕교자 1.05kg\n11,980원 · 2개"
    res = run(text)
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.base_unit == "g" and _approx(it.total_base_amount, 2100.0)
    assert it.net_price == 11980


def case_h28(run: Callable[[str], NormResult]) -> None:
    """H28: 마트 영수증 헤더·푸터·결제·부가세 메타행 완전 무시."""
    text = (
        "이마트 성수점\n"
        "사업자번호: 206-86-50913\n"
        "거래일시: 2026-12-28 13:00:00\n"
        "================================\n"
        "상품명           단가   수량   금액\n"
        "--------------------------------\n"
        "001 동원 라이트스탠다드 참치 150g*4입   8,980   1   8,980\n"
        "002 페브리즈 섬유탈취제 370ml           5,900   1   5,900\n"
        "--------------------------------\n"
        "소계                                   14,880\n"
        "과세물품가액                           13,527\n"
        "부가세                                  1,353\n"
        "합계                                   14,880\n"
        "신용카드 결제                          14,880\n"
        "카드승인번호: 12345678\n"
        "감사합니다.\n"
    )
    res = run(text)
    assert len(res.items) == 2
    assert len(res.food_items) == 1 and "참치" in res.food_items[0].name
    assert len(res.non_food_items) == 1 and "페브리즈" in res.non_food_items[0].name


def case_h29(run: Callable[[str], NormResult]) -> None:
    """H29: 빈 입력·구분선·바코드·상태 문자열 쓰레기 라인 내성."""
    assert run("").items == []
    noise = "   \n\t\n---\n=====\n***\n8801234567890\n배송완료\n주문번호: 20261228-0001"
    assert run(noise).items == []


def case_h30(run: Callable[[str], NormResult]) -> None:
    """H30: 복합 실전 영수증(행사·규격·비식품·식품경계·메타행 종합)."""
    text = (
        "홈플러스 합정점\n"
        "2026-12-28 11:20\n"
        "--------------------------------\n"
        "001 [1+1] 풀무원 국산콩두부 300g    2,500   2   5,000\n"
        "    └ 1+1 행사할인                    -2,500\n"
        "002 제주 삼다수 500ml×6             3,300   1   3,300\n"
        "003 매일 휘핑 생크림 500ml          4,200   1   4,200\n"
        "004 비비고 사골곰탕 200g*3팩        4,900   2   9,800\n"
        "005 서울시 종량제봉투 20L 10매      4,900   1   4,900\n"
        "006 자연퐁 주방세제 1L              5,900   1   5,900\n"
        "--------------------------------\n"
        "합계                               30,600\n"
        "카드결제                           30,600\n"
    )
    res = run(text)
    assert len(res.items) == 6
    assert len(res.food_items) == 4
    assert len(res.non_food_items) == 2
    assert res.items[0].paid_units == 1 and res.items[0].free_units == 1 and res.items[0].net_price == 2500
    assert _approx(res.items[1].total_base_amount, 3000.0)
    assert _approx(res.items[3].total_base_amount, 1200.0)


def case_h31(run: Callable[[str], NormResult]) -> None:
    """H31: 한국어 행사 표기(원플러스원) 수량·용량 계산."""
    res = run("매일 바이오 플레인 요거트 450g 원플러스원  1개  3,800원")
    assert len(res.items) == 1
    it = res.items[0]
    assert not it.is_non_food
    assert it.has_promo
    assert it.paid_units == 1 and it.free_units == 1 and it.total_units == 2
    assert it.base_unit == "g" and _approx(it.total_base_amount, 900.0)
    assert it.net_price == 3800


def case_h32(run: Callable[[str], NormResult]) -> None:
    """H32: 식품 경계 추가(크림치즈·아이스크림·물김치 오분류 방지)."""
    text = (
        "필라델피아 크림치즈 200g  4,900원\n"
        "하겐다즈 바닐라 아이스크림 473ml  13,900원\n"
        "종가집 열무 물김치 1.5kg  12,900원"
    )
    res = run(text)
    assert len(res.items) == 3
    assert all(not it.is_non_food for it in res.items)


HIDDEN_CASES: list[tuple[str, str, str, Callable[[Callable[[str], NormResult]], None]]] = [
    ("H01", "행사·할인", "온라인 1+1 1개 주문 (유료1+무료1=2000ml)", case_h01),
    ("H02", "행사·할인", "POS 1+1 + 하위 할인행 이중 계산 방지", case_h02),
    ("H03", "행사·할인", "POS 2+1 + 하위 할인행 결합", case_h03),
    ("H04", "행사·할인", "묶음 내 (5+1입) 기획팩 수량·중량", case_h04),
    ("H05", "행사·할인", "쿠폰 할인 하위행 순금액 차감", case_h05),
    ("H06", "규격·수량", "유니코드 곱셈 500ml×6 환산", case_h06),
    ("H07", "규격·수량", "소수 리터 1.5L x 2입 환산", case_h07),
    ("H08", "규격·수량", "200g*3팩 × 주문수량 2개 환산", case_h08),
    ("H09", "규격·수량", "괄호 중량 (200g) × 3개 환산", case_h09),
    ("H10", "규격·수량", "괄호 내입수 외부 곱 (120g*5입) x 2", case_h10),
    ("H11", "규격·수량", "중량 증량 표기 1L+200ml 환산", case_h11),
    ("H12", "비식품 분류", "세탁세제·주방세제 분류", case_h12),
    ("H13", "비식품 분류", "화장지·각티슈 분류", case_h13),
    ("H14", "비식품 분류", "종량제봉투·쇼핑봉투 분류", case_h14),
    ("H15", "비식품 분류", "일회용품(위생장갑·종이컵) 분류", case_h15),
    ("H16", "비식품 분류", "건전지(알카라인 AA) 분류", case_h16),
    ("H17", "비식품 분류", "배달팁 식품 혼입 차단", case_h17),
    ("H18", "식품 경계", "생수·식용유·김치 식품 유지", case_h18),
    ("H19", "식품 경계", "유아간식(쌀과자·떡뻥) 오분류 방지", case_h19),
    ("H20", "식품 경계", "복합어·브랜드(풀무원·생크림·칼국수·컵라면) 보호", case_h20),
    ("H21", "식품 경계", "식용 베이킹소다·치킨랩 식품 유지", case_h21),
    ("H22", "식품 경계", "상품명 숫자·기호(3분·2%·1+등급·B1+B2) 보호", case_h22),
    ("H23", "포맷·변형", "전각문자(괄호·곱셈·숫자·쉼표) + 원 표기", case_h23),
    ("H24", "포맷·변형", "다중 공백·탭 혼용 표 형식", case_h24),
    ("H25", "포맷·변형", "취소/반품 -1 수량·음수 금액 처리", case_h25),
    ("H26", "포맷·변형", "POS 2줄 분리(품목명 + 바코드/가격 행)", case_h26),
    ("H27", "포맷·변형", "온라인 주문 2줄 분리(상품명 + 금액·수량 행)", case_h27),
    ("H28", "메타·강건성", "마트 영수증 헤더·부가세·카드결제 메타행 무시", case_h28),
    ("H29", "메타·강건성", "빈 입력·구분선·쓰레기 라인 내성", case_h29),
    ("H30", "메타·강건성", "복합 실전 영수증 종합(6품목·행사·비식품·메타)", case_h30),
    ("H31", "행사·할인", "한국어 행사 표기(원플러스원) 수량·용량", case_h31),
    ("H32", "식품 경계", "크림치즈·아이스크림·물김치 오분류 방지", case_h32),
]


@pytest.mark.parametrize("impl", ["A", "B"])
@pytest.mark.parametrize(
    "case_id,category,title,fn",
    HIDDEN_CASES,
    ids=[c[0] for c in HIDDEN_CASES],
)
def test_hidden_receipt_edge_case(
    impl: str,
    case_id: str,
    category: str,
    title: str,
    fn: Callable[[Callable[[str], NormResult]], None],
) -> None:
    fn(ADAPTERS[impl])
