from mart_receipt_parser import (
    ParseResult,
    PromoInfo,
    ReceiptItem,
    SpecInfo,
    classify_non_food,
    extract_promo,
    extract_spec,
    parse_line,
    parse_receipt,
)


def test_parse_line_basic_food_with_spec_pack():
    item = parse_line("제주삼다수 500ml*20 2개 16,800원")
    assert item is not None
    assert item.name == "제주삼다수"
    assert item.spec is not None
    assert item.spec.unit_value == 500.0
    assert item.spec.unit == "ml"
    assert item.spec.pack_count == 20
    assert item.quantity == 2
    assert item.promo is None
    assert item.paid_units == 40
    assert item.free_units == 0
    assert item.total_units == 40
    assert item.base_unit == "ml"
    assert item.total_base_amount == 20000.0
    assert item.total_price == 16800
    assert item.unit_price == 8400
    assert item.discount_amount == 0
    assert item.is_non_food is False
    assert item.non_food_category is None


def test_parse_line_online_1_plus_1():
    item = parse_line("[1+1] 빙그레 바나나맛우유 240ml 1개 1,700원")
    assert item is not None
    assert item.name == "빙그레 바나나맛우유"
    assert item.promo == PromoInfo(kind="n_plus_m", buy=1, free=1, label="1+1", scope="line")
    assert item.quantity == 1
    assert item.paid_units == 1
    assert item.free_units == 1
    assert item.total_units == 2
    assert item.base_unit == "ml"
    assert item.total_base_amount == 480.0
    assert item.total_price == 1700
    assert item.is_non_food is False


def test_parse_line_pack_5_plus_1():
    item = parse_line("농심 신라면 120g (5+1입) 2개 9,000원")
    assert item is not None
    assert item.name == "농심 신라면"
    assert item.spec is not None
    assert item.spec.unit_value == 120.0
    assert item.spec.unit == "g"
    assert item.spec.pack_count == 6
    assert item.promo == PromoInfo(kind="n_plus_m", buy=5, free=1, label="5+1", scope="pack")
    assert item.quantity == 2
    assert item.paid_units == 10
    assert item.free_units == 2
    assert item.total_units == 12
    assert item.base_unit == "g"
    assert item.total_base_amount == 1440.0
    assert item.total_price == 9000


def test_pos_discount_subline_prevents_double_counting():
    # Case A: POS scans 2 units and applies 1+1 discount subline
    receipt_a = (
        "001 빙그레 바나나맛우유 240ml    1,700   2   3,400\n"
        "    1+1 행사할인                           -1,700"
    )
    res_a = parse_receipt(receipt_a)
    assert len(res_a.items) == 1
    item_a = res_a.items[0]
    assert item_a.name == "빙그레 바나나맛우유"
    assert item_a.quantity == 2
    assert item_a.promo is not None
    assert item_a.promo.label == "1+1"
    assert item_a.promo.scope == "discount_line"
    assert item_a.paid_units == 1
    assert item_a.free_units == 1
    assert item_a.total_units == 2
    assert item_a.total_base_amount == 480.0
    assert item_a.discount_amount == 1700
    assert item_a.total_price == 1700

    # Case B: Item line ALSO has [1+1] tag AND POS has 1+1 discount subline -> must NOT double-count to 4
    receipt_b = (
        "001 [1+1] 빙그레 바나나맛우유 240ml  1,700  2  3,400\n"
        "    1+1 행사할인                             -1,700"
    )
    res_b = parse_receipt(receipt_b)
    assert len(res_b.items) == 1
    item_b = res_b.items[0]
    assert item_b.total_units == 2
    assert item_b.paid_units == 1
    assert item_b.free_units == 1
    assert item_b.discount_amount == 1700
    assert item_b.total_price == 1700


def test_parse_line_returns_none_for_noise():
    assert parse_line("") is None
    assert parse_line("합계 42,800") is None
    assert parse_line("배송비 3,000원") is None
    assert parse_line("8801043014830") is None


def test_parse_receipt_empty_or_noise_only():
    res_empty = parse_receipt("")
    assert res_empty == ParseResult(items=[], skipped_lines=[], food_items=[], non_food_items=[])

    res_noise = parse_receipt("[이마트 성수점]\n합계 0원\n신용카드 0원")
    assert res_noise.items == []
    assert res_noise.food_items == []
    assert res_noise.non_food_items == []
    assert len(res_noise.skipped_lines) == 3


def test_emart_pos_receipt_end_to_end():
    receipt = """
[이마트 성수점]
사업자등록번호: 123-45-67890
거래일시: 2026-03-15 18:42:10
----------------------------------------
상품명                 단가   수량    금액
----------------------------------------
001 * 풀무원 국산콩 두부 300g   2,480   2   4,960
8801114123456
002 빙그레 바나나맛우유 240ml   1,700   2   3,400
    1+1 행사할인                            -1,700
003 농심 신라면 120g (5+1입)    4,500   1   4,500
004 크리넥스 3겹 데코 화장지 30롤 18,900 1 18,900
005 종량제봉투 20L               560   1     560
----------------------------------------
면세물품가액                               4,960
과세물품가액                              23,327
부가세                                     2,333
합계                                      30,620
신용카드                                  30,620
* 면세상품  # 행사상품
"""
    result = parse_receipt(receipt)
    assert len(result.items) == 5
    assert len(result.food_items) == 3
    assert len(result.non_food_items) == 2

    tofu, milk, ramen, tissue, bag = result.items

    assert tofu.name == "풀무원 국산콩 두부"
    assert tofu.is_non_food is False
    assert tofu.total_units == 2
    assert tofu.total_base_amount == 600.0
    assert tofu.base_unit == "g"
    assert tofu.total_price == 4960

    assert milk.name == "빙그레 바나나맛우유"
    assert milk.promo is not None and milk.promo.label == "1+1"
    assert milk.paid_units == 1
    assert milk.free_units == 1
    assert milk.total_units == 2
    assert milk.total_base_amount == 480.0
    assert milk.discount_amount == 1700
    assert milk.total_price == 1700

    assert ramen.name == "농심 신라면"
    assert ramen.spec is not None and ramen.spec.pack_count == 6
    assert ramen.paid_units == 5
    assert ramen.free_units == 1
    assert ramen.total_units == 6
    assert ramen.total_base_amount == 720.0

    assert tissue.name == "크리넥스 3겹 데코 화장지"
    assert tissue.spec is not None and tissue.spec.unit_value == 30.0 and tissue.spec.unit == "롤"
    assert tissue.is_non_food is True
    assert tissue.non_food_category == "household"

    assert bag.name == "종량제봉투"
    assert bag.spec is not None and bag.spec.unit_value == 20.0 and bag.spec.unit == "L"
    assert bag.is_non_food is True
    assert bag.non_food_category == "bag_packaging"


def test_coupang_kurly_online_order_history():
    order_text = """
쿠팡 로켓프레시 주문내역
주문번호 20260315-998877
2026.03.15 주문
[새벽배송] [냉장] 국내산 한돈 삼겹살 0.65kg / 1개 / 16,250원
[로켓프레시] 제주삼다수 500ml*6입*2팩 2개 14,800원
[1+1] 매일 생크림 500ml, 1개, 4,800원
[생활] 다우니 섬유유연제 1L / 2개 / 15,800원
오뚜기 3분 카레 (120g*5입) x 2 1개 11,900원
배송비 3,000원
총 결제금액 66,550원
"""
    result = parse_receipt(order_text)
    assert len(result.items) == 5
    assert len(result.food_items) == 4
    assert len(result.non_food_items) == 1

    pork, water, cream, downy, curry = result.items

    assert pork.name == "국내산 한돈 삼겹살"
    assert pork.spec is not None and pork.spec.unit_value == 0.65 and pork.spec.unit == "kg"
    assert pork.total_base_amount == 650.0 and pork.base_unit == "g"

    assert water.name == "제주삼다수"
    assert water.spec is not None and water.spec.pack_count == 12
    assert water.quantity == 2
    assert water.total_units == 24
    assert water.total_base_amount == 12000.0 and water.base_unit == "ml"

    assert cream.name == "매일 생크림"
    assert cream.is_non_food is False
    assert cream.paid_units == 1 and cream.free_units == 1 and cream.total_units == 2
    assert cream.total_base_amount == 1000.0

    assert downy.name == "다우니 섬유유연제"
    assert downy.is_non_food is True
    assert downy.non_food_category == "cleaning"
    assert downy.quantity == 2
    assert downy.total_base_amount == 2000.0

    assert curry.name == "오뚜기 3분 카레"
    assert curry.spec is not None and curry.spec.unit_value == 120.0 and curry.spec.pack_count == 10
    assert curry.total_units == 10
    assert curry.total_base_amount == 1200.0


def test_convenience_store_2_plus_1_receipt():
    receipt = """
CU 강남역점
포카리스웨트 500ml    2,000   3   6,000
  2+1 행사할인                   -2,000
참치마요 삼각김밥 원플러스원 1개 1,500원
합계 5,500원
"""
    result = parse_receipt(receipt)
    assert len(result.items) == 2

    pocari, kimbap = result.items
    assert pocari.name == "포카리스웨트"
    assert pocari.promo is not None and pocari.promo.label == "2+1"
    assert pocari.paid_units == 2 and pocari.free_units == 1 and pocari.total_units == 3
    assert pocari.discount_amount == 2000 and pocari.total_price == 4000
    assert pocari.total_base_amount == 1500.0

    assert kimbap.name == "참치마요 삼각김밥"
    assert kimbap.promo is not None and kimbap.promo.label == "1+1"
    assert kimbap.paid_units == 1 and kimbap.free_units == 1 and kimbap.total_units == 2


def test_fullwidth_and_ocr_noise_receipt():
    receipt = (
        "００１\u3000제주삼다수\u3000５００ｍｌ×２０\u3000￦12,900\r\n"
        "[１＋１]\u3000서울우유\u3000１Ｌ\u3000１개\u30002,980원\r\n"
        "8801043014830\r\n"
        "---\r\n"
        "12,900원\r\n"
        "500ml*20\r\n"
    )
    result = parse_receipt(receipt)
    assert len(result.items) == 2
    assert len(result.skipped_lines) == 4

    water, milk = result.items
    assert water.name == "제주삼다수"
    assert water.spec is not None and water.spec.unit_value == 500.0 and water.spec.pack_count == 20
    assert water.total_units == 20
    assert water.total_base_amount == 10000.0
    assert water.total_price == 12900

    assert milk.name == "서울우유"
    assert milk.promo is not None and milk.promo.label == "1+1"
    assert milk.total_units == 2
    assert milk.total_base_amount == 2000.0
    assert milk.total_price == 2980

