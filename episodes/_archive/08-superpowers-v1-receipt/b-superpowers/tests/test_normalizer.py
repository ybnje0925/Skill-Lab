import pytest

from mart_receipt_parser.normalizer import (
    LineKind,
    classify_line,
    normalize_text,
    parse_discount_subline,
    strip_item_prefixes,
)


def test_normalize_text_converts_fullwidth_and_symbols():
    raw = "５００ｍｌ×２０\u3000１＋１\t￦5,980\r\n"
    normalized = normalize_text(raw)
    assert normalized == "500ml*20 1+1 ₩5,980"


@pytest.mark.parametrize(
    "line",
    [
        "",
        "   ",
        "------------------------",
        "========================",
        "[이마트 성수점]",
        "사업자등록번호: 123-45-67890",
        "TEL: 02-1234-5678",
        "거래일시: 2026-03-15 18:42:10",
        "주문번호 20260315-001234",
        "상품명           단가   수량    금액",
        "품목 / 수량 / 가격",
        "합계                            42,800",
        "총 결제금액                     39,800원",
        "과세물품가액                    30,000",
        "부가세                           3,000",
        "면세물품가액                     9,800",
        "신용카드                        42,800",
        "현금영수증                      10,000",
        "포인트 적립                        428",
        "배송비                           3,000원",
        "배달팁 2,500원",
        "무료배송",
        "배송완료",
        "8801043014830",
        "P 8801043014830",
        "* 면세상품  # 행사상품",
    ],
)
def test_classify_line_identifies_receipt_noise(line):
    assert classify_line(line, has_prev_item=True) == LineKind.NOISE


@pytest.mark.parametrize(
    "line",
    [
        "종량제봉투 20L 1개 560원",
        "재사용봉투 20L   750   1   750",
        "쇼핑백(중) 1개 100원",
        "서울우유 1000ml 2,980원",
    ],
)
def test_classify_line_keeps_bag_items_as_item(line):
    assert classify_line(line, has_prev_item=False) == LineKind.ITEM


def test_classify_line_detects_discount_subline_only_after_item():
    assert classify_line("  1+1 행사할인                 -1,700", has_prev_item=True) == LineKind.DISCOUNT_SUBLINE
    assert classify_line("  1+1 행사할인                 -1,700", has_prev_item=False) == LineKind.NOISE
    assert classify_line("  (할인) 에누리                  -500", has_prev_item=True) == LineKind.DISCOUNT_SUBLINE
    assert classify_line("총 할인금액                    -5,000", has_prev_item=True) == LineKind.NOISE
    assert classify_line("장바구니 쿠폰할인              -3,000원", has_prev_item=True) == LineKind.NOISE


def test_parse_discount_subline_extracts_amount_and_promo():
    sub = parse_discount_subline("  1+1 행사할인                 -1,700")
    assert sub is not None
    assert sub.amount == 1700
    assert sub.promo is not None
    assert sub.promo.buy == 1
    assert sub.promo.free == 1
    assert sub.promo.label == "1+1"
    assert sub.promo.scope == "discount_line"

    plain_sub = parse_discount_subline("  행사할인  -1,000원")
    assert plain_sub is not None
    assert plain_sub.amount == 1000
    assert plain_sub.promo is None


def test_strip_item_prefixes_removes_index_and_delivery_tags():
    cleaned, tags = strip_item_prefixes("001 * [냉장] [로켓프레시] 서울우유 1000ml")
    assert cleaned == "서울우유 1000ml"
    assert tags == []

    cleaned2, tags2 = strip_item_prefixes("02. [생활] [특가] 크리넥스 화장지 30롤")
    assert cleaned2 == "크리넥스 화장지 30롤"
    assert tags2 == ["생활"]
