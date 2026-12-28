import pytest

from mart_receipt_parser.models import PromoInfo
from mart_receipt_parser.promo_parser import compute_unit_breakdown, extract_promo


@pytest.mark.parametrize(
    "text,expected_buy,expected_free,expected_label,expected_remaining",
    [
        ("[1+1] 바나나맛우유 240ml", 1, 1, "1+1", "바나나맛우유 240ml"),
        ("(2+1) 코카콜라 500ml", 2, 1, "2+1", "코카콜라 500ml"),
        ("코카콜라 500ml 2+1", 2, 1, "2+1", "코카콜라 500ml"),
        ("삼각김밥 원플러스원", 1, 1, "1+1", "삼각김밥"),
        ("컵라면 투플러스원 행사", 2, 1, "2+1", "컵라면 행사"),
        ("이온음료 3+1", 3, 1, "3+1", "이온음료"),
    ],
)
def test_extract_line_n_plus_m_promos(
    text, expected_buy, expected_free, expected_label, expected_remaining
):
    promo, remaining = extract_promo(text)
    assert promo == PromoInfo(
        kind="n_plus_m",
        buy=expected_buy,
        free=expected_free,
        label=expected_label,
        scope="line",
    )
    assert remaining == expected_remaining


@pytest.mark.parametrize(
    "text,expected_buy,expected_free,expected_label,expected_remaining",
    [
        ("농심 신라면 120g (5+1입)", 5, 1, "5+1", "농심 신라면 120g"),
        ("오리온 초코파이 12+2개", 12, 2, "12+2", "오리온 초코파이"),
        ("진라면 120g 4+1봉", 4, 1, "4+1", "진라면 120g"),
        ("참치캔 100g 3+1캔", 3, 1, "3+1", "참치캔 100g"),
    ],
)
def test_extract_pack_scoped_promo(
    text, expected_buy, expected_free, expected_label, expected_remaining
):
    promo, remaining = extract_promo(text)
    assert promo == PromoInfo(
        kind="n_plus_m",
        buy=expected_buy,
        free=expected_free,
        label=expected_label,
        scope="pack",
    )
    assert remaining == expected_remaining


def test_extract_bonus_gift_promo():
    promo, remaining = extract_promo("동원 참치캔 100g +1증정")
    assert promo == PromoInfo(kind="bonus", buy=1, free=1, label="+1증정", scope="line")
    assert remaining == "동원 참치캔 100g"

    promo2, remaining2 = extract_promo("샴푸 500ml (증정)")
    assert promo2 == PromoInfo(kind="bonus", buy=1, free=0, label="증정", scope="line")
    assert remaining2 == "샴푸 500ml"


@pytest.mark.parametrize(
    "text",
    [
        "비타민B1+B2 60정",
        "오메가3+루테인 30캡슐",
        "1등급 계란 30구",
        "A+ 한우 등심 300g",
        "비타민C+D 1000mg",
    ],
)
def test_ignores_non_promo_plus_expressions(text):
    promo, remaining = extract_promo(text)
    assert promo is None
    assert remaining == text


def test_compute_unit_breakdown_across_scopes():
    # No promo
    assert compute_unit_breakdown(pack_count=20, quantity=2, promo=None) == (40, 0, 40)

    # Line-scoped 1+1: [1+1] 우유 1L 1개 -> paid=1, free=1, total=2
    p1 = PromoInfo(kind="n_plus_m", buy=1, free=1, label="1+1", scope="line")
    assert compute_unit_breakdown(pack_count=1, quantity=1, promo=p1) == (1, 1, 2)
    # Line-scoped 1+1 with 6-pack: [1+1] 컵라면 6입 1개 -> paid=6, free=6, total=12
    assert compute_unit_breakdown(pack_count=6, quantity=1, promo=p1) == (6, 6, 12)

    # Pack-scoped 5+1입: pack_count already includes 5+1=6, qty=2 -> paid=10, free=2, total=12
    p_pack = PromoInfo(kind="n_plus_m", buy=5, free=1, label="5+1", scope="pack")
    assert compute_unit_breakdown(pack_count=6, quantity=2, promo=p_pack) == (10, 2, 12)

    # POS discount_line 1+1: POS scanned qty=2 -> paid=1, free=1, total=2
    p_pos = PromoInfo(kind="n_plus_m", buy=1, free=1, label="1+1", scope="discount_line")
    assert compute_unit_breakdown(pack_count=1, quantity=2, promo=p_pos) == (1, 1, 2)
    assert compute_unit_breakdown(pack_count=1, quantity=4, promo=p_pos) == (2, 2, 4)

    # Generic bonus (증정, free=0): does not artificially inflate unit count
    p_gift = PromoInfo(kind="bonus", buy=1, free=0, label="증정", scope="line")
    assert compute_unit_breakdown(pack_count=1, quantity=2, promo=p_gift) == (2, 0, 2)
