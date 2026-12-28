import pytest

from mart_receipt_parser.classifier import classify_non_food


@pytest.mark.parametrize(
    "name,expected_category",
    [
        ("크리넥스 3겹 데코 화장지", "household"),
        ("베베숲 물티슈", "household"),
        ("크리넥스 키친타올", "household"),
        ("오랄비 칫솔", "household"),
        ("2080 치약", "household"),
        ("지퍼백 중형", "household"),
        ("크린랩", "household"),
        ("KF94 마스크", "household"),
        ("퐁퐁 주방세제", "cleaning"),
        ("다우니 섬유유연제", "cleaning"),
        ("유한락스 레귤러", "cleaning"),
        ("과탄산소다 표백제", "cleaning"),
        ("베이킹소다 청소용", "cleaning"),
        ("엘라스틴 샴푸", "personal_care"),
        ("도브 바디워시", "personal_care"),
        ("카밀 핸드크림", "personal_care"),
        ("라운드랩 선크림", "personal_care"),
        ("테팔 프라이팬 28cm", "kitchenware"),
        ("락앤락 밀폐용기", "kitchenware"),
        ("스탠리 텀블러", "kitchenware"),
        ("에너자이저 AA 건전지", "stationery_electronics"),
        ("4구 멀티탭", "stationery_electronics"),
        ("모나미 볼펜", "stationery_electronics"),
        ("아모스 딱풀", "stationery_electronics"),
        ("로얄캐닌 강아지 사료", "pet"),
        ("이나바 고양이 츄르", "pet"),
        ("강아지 배변패드", "pet"),
        ("종량제봉투", "bag_packaging"),
        ("재사용봉투", "bag_packaging"),
        ("쇼핑백(중)", "bag_packaging"),
    ],
)
def test_classifies_all_non_food_categories(name, expected_category):
    is_non_food, category = classify_non_food(name)
    assert is_non_food is True
    assert category == expected_category


def test_explicit_non_food_tags_override():
    assert classify_non_food("프리미엄 기획세트", tags=["생활"]) == (True, "household")
    assert classify_non_food("신상품 패키지", tags=["비식품"]) == (True, "household")
    assert classify_non_food("주방 특가", tags=["주방용품"]) == (True, "kitchenware")
    assert classify_non_food("반려용품 세트", tags=["반려동물"]) == (True, "pet")


@pytest.mark.parametrize(
    "food_name",
    [
        "풀무원 국산콩 두부",
        "매일 생크림",
        "서울우유 휘핑크림",
        "하겐다즈 아이스크림",
        "필라델피아 크림치즈",
        "삼립 단팥 크림빵",
        "오뚜기 크림스프",
        "농심 멸치칼국수",
        "육개장 사발면 컵라면",
        "오뚜기 컵밥 제육덮밥",
        "무지개 솜사탕",
        "크리스피 치킨랩",
        "한성 크랩 맛살",
        "식용 베이킹소다",
        "비비고 물만두",
        "나주 배즙",
        "치즈볼 냉동",
        "서울우유",
        "제주삼다수",
        "한우 등심",
        "국내산 삼겹살",
    ],
)
def test_food_compound_and_brand_overrides(food_name):
    is_non_food, category = classify_non_food(food_name)
    assert is_non_food is False
    assert category is None


def test_mixed_override_and_real_non_food_still_detected():
    is_non_food, category = classify_non_food("크림치즈 증정 키친타올")
    assert is_non_food is True
    assert category == "household"
