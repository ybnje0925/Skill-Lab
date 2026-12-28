import pytest

from mart_receipt_parser.spec_parser import extract_price_and_qty, extract_spec


def test_extract_tabular_price_qty():
    info = extract_price_and_qty("신라면 120g*5봉   4,500   2   9,000")
    assert info.unit_price == 4500
    assert info.quantity == 2
    assert info.total_price == 9000
    assert info.remaining == "신라면 120g*5봉"


@pytest.mark.parametrize(
    "line,exp_qty,exp_total,exp_unit,exp_rem",
    [
        ("서울우유 1000ml / 2개 / 5,980원", 2, 5980, 2990, "서울우유 1000ml"),
        ("삼다수 2L*6입, 2개, 13,000원", 2, 13000, 6500, "삼다수 2L*6입"),
        ("햇반 210g*12개 (수량: 2) 25,800원", 2, 25800, 12900, "햇반 210g*12개"),
        ("다우니 섬유유연제 1L 2개 15,800원", 2, 15800, 7900, "다우니 섬유유연제 1L"),
        ("삼겹살 600g 15,800원", 1, 15800, 15800, "삼겹살 600g"),
        ("바나나 1송이 3,980원", 1, 3980, 3980, "바나나 1송이"),
        ("코카콜라 355ml*24캔 - 수량 2 - 39,800원", 2, 39800, 19900, "코카콜라 355ml*24캔"),
    ],
)
def test_extract_inline_price_and_qty_formats(line, exp_qty, exp_total, exp_unit, exp_rem):
    info = extract_price_and_qty(line)
    assert info.quantity == exp_qty
    assert info.total_price == exp_total
    assert info.unit_price == exp_unit
    assert info.remaining == exp_rem


@pytest.mark.parametrize(
    "text,exp_val,exp_unit,exp_pack,exp_base_unit,exp_base_amt,exp_rem",
    [
        ("제주삼다수 500ml*20", 500.0, "ml", 20, "ml", 500.0, "제주삼다수"),
        ("코카콜라 355ml x 24캔", 355.0, "ml", 24, "ml", 355.0, "코카콜라"),
        ("서울우유 1L(2입)", 1.0, "L", 2, "ml", 1000.0, "서울우유"),
        ("신라면 120g 5봉", 120.0, "g", 5, "g", 120.0, "신라면"),
        ("물티슈 100매*10팩", 100.0, "매", 10, None, None, "물티슈"),
        ("삼다수 2L/6병", 2.0, "L", 6, "ml", 2000.0, "삼다수"),
        ("서울우유 1000ml", 1000.0, "ml", 1, "ml", 1000.0, "서울우유"),
        ("크리넥스 3겹 데코 화장지 30롤", 30.0, "롤", 1, None, None, "크리넥스 3겹 데코 화장지"),
    ],
)
def test_extract_spec_with_pack_multiplier(
    text, exp_val, exp_unit, exp_pack, exp_base_unit, exp_base_amt, exp_rem
):
    spec, remaining = extract_spec(text)
    assert spec is not None
    assert spec.unit_value == exp_val
    assert spec.unit == exp_unit
    assert spec.pack_count == exp_pack
    assert spec.base_unit == exp_base_unit
    assert spec.unit_base_amount == exp_base_amt
    assert remaining == exp_rem


def test_nested_pack_and_decimal_weight():
    spec_nested, rem_nested = extract_spec("생수 500ml*6입*2팩")
    assert spec_nested is not None
    assert spec_nested.unit_value == 500.0
    assert spec_nested.unit == "ml"
    assert spec_nested.pack_count == 12
    assert spec_nested.base_unit == "ml"
    assert spec_nested.unit_base_amount == 500.0
    assert rem_nested == "생수"

    spec_kg, rem_kg = extract_spec("삼겹살 0.65kg")
    assert spec_kg is not None
    assert spec_kg.unit_value == 0.65
    assert spec_kg.unit == "kg"
    assert spec_kg.pack_count == 1
    assert spec_kg.base_unit == "g"
    assert spec_kg.unit_base_amount == 650.0
    assert rem_kg == "삼겹살"

    spec_geun, rem_geun = extract_spec("한우 등심 1근")
    assert spec_geun is not None
    assert spec_geun.unit_value == 1.0
    assert spec_geun.unit == "근"
    assert spec_geun.base_unit == "g"
    assert spec_geun.unit_base_amount == 600.0
    assert rem_geun == "한우 등심"


@pytest.mark.parametrize(
    "line,expected_name,expected_qty,expected_unit_val,expected_unit",
    [
        ("오뚜기 3분 카레 200g 2개 3,600원", "오뚜기 3분 카레", 2, 200.0, "g"),
        ("롯데 2% 부족할때 500ml 1,500원", "롯데 2% 부족할때", 1, 500.0, "ml"),
        ("크리넥스 3겹 데코 화장지 30롤 18,900원", "크리넥스 3겹 데코 화장지", 1, 30.0, "롤"),
        ("1등급 계란 30구 1판 7,980원", "1등급 계란", 1, 30.0, "구"),
    ],
)
def test_preserves_numbers_embedded_in_product_names(
    line, expected_name, expected_qty, expected_unit_val, expected_unit
):
    pq = extract_price_and_qty(line)
    assert pq.quantity == expected_qty
    spec, cleaned = extract_spec(pq.remaining)
    assert spec is not None
    assert spec.unit_value == expected_unit_val
    assert spec.unit == expected_unit
    assert cleaned == expected_name
