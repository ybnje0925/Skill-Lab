from __future__ import annotations

import re
from typing import Optional

from mart_receipt_parser.normalizer import normalize_text

_TAG_TO_CATEGORY: dict[str, str] = {
    "생활": "household",
    "생활용품": "household",
    "비식품": "household",
    "위생": "household",
    "청소": "cleaning",
    "세제": "cleaning",
    "욕실": "personal_care",
    "욕실용품": "personal_care",
    "화장품": "personal_care",
    "뷰티": "personal_care",
    "주방용품": "kitchenware",
    "주방": "kitchenware",
    "문구": "stationery_electronics",
    "가전": "stationery_electronics",
    "반려동물": "pet",
    "애견": "pet",
    "애묘": "pet",
}

# Food compound words / brands whose substrings overlap with non-food terms.
# Masking these tokens out before non-food lexicon checks prevents false positives
# while still detecting genuinely attached non-food items (e.g. "크림치즈 증정 키친타올").
_FOOD_OVERRIDE_TOKENS: tuple[str, ...] = (
    "식용 베이킹소다",
    "요리용 베이킹소다",
    "베이킹파우더",
    "풀무원",
    "휘핑크림",
    "아이스크림",
    "크림치즈",
    "크림파스타",
    "크림스프",
    "크림우동",
    "버터크림",
    "생크림",
    "슈크림",
    "크림빵",
    "칼국수",
    "칼로리",
    "칼슘",
    "컵라면",
    "컵누들",
    "컵과일",
    "컵밥",
    "솜사탕",
    "치킨랩",
    "또띠아랩",
    "크랩",
    "게맛살",
    "물냉면",
    "물만두",
    "물김치",
    "물엿",
    "그라브락스",
    "봉지라면",
    "도시락",
    "치즈볼",
    "초코볼",
    "미트볼",
    "어묵볼",
    "배즙",
    "배음료",
    "사과배",
)

# Order matters when an item matches multiple categories (most specific first)
_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "bag_packaging",
        (
            "종량제봉투",
            "종량제",
            "쓰레기봉투",
            "음식물봉투",
            "재사용봉투",
            "비닐봉투",
            "쇼핑백",
            "장바구니",
        ),
    ),
    (
        "pet",
        (
            "강아지간식",
            "고양이간식",
            "애견간식",
            "반려견",
            "반려묘",
            "배변패드",
            "강아지패드",
            "고양이모래",
            "강아지 사료",
            "고양이 사료",
            "애견사료",
            "사료",
            "츄르",
            "개껌",
        ),
    ),
    (
        "cleaning",
        (
            "주방세제",
            "세탁세제",
            "액체세제",
            "캡슐세제",
            "분말세제",
            "섬유유연제",
            "표백제",
            "과탄산소다",
            "베이킹소다",
            "곰팡이제거제",
            "습기제거제",
            "배수구클리너",
            "변기세정제",
            "테이프클리너",
            "탈취제",
            "방향제",
            "제습제",
            "청소포",
            "정전기포",
            "살충제",
            "모기향",
            "에프킬라",
            "홈키파",
            "유한락스",
            "락스",
            "세제",
            "밀대",
            "빗자루",
            "돌돌이",
        ),
    ),
    (
        "personal_care",
        (
            "바디워시",
            "바디로션",
            "바디크림",
            "핸드워시",
            "핸드크림",
            "수분크림",
            "아이크림",
            "선크림",
            "폼클렌징",
            "클렌징",
            "세안제",
            "트리트먼트",
            "컨디셔너",
            "스킨토너",
            "샤워타월",
            "샤워볼",
            "염색약",
            "샴푸",
            "린스",
            "비누",
            "로션",
            "립밤",
            "수건",
            "타월",
        ),
    ),
    (
        "household",
        (
            "키친타월",
            "키친타올",
            "미용티슈",
            "물티슈",
            "두루마리",
            "화장지",
            "티슈",
            "고무장갑",
            "위생장갑",
            "니트릴장갑",
            "위생백",
            "지퍼백",
            "쿠킹호일",
            "알루미늄호일",
            "종이호일",
            "유산지",
            "식품랩",
            "크린랩",
            "주방랩",
            "비닐랩",
            "종이컵",
            "일회용컵",
            "나무젓가락",
            "이쑤시개",
            "화장솜",
            "팬티라이너",
            "생리대",
            "기저귀",
            "면도날",
            "면도기",
            "손톱깎이",
            "반창고",
            "행주",
            "수세미",
            "빨대",
            "면봉",
            "마스크",
            "칫솔",
            "치약",
            "치실",
            "가글",
            "밴드",
        ),
    ),
    (
        "kitchenware",
        (
            "프라이팬",
            "후라이팬",
            "밀폐용기",
            "주방가위",
            "주방집게",
            "수저세트",
            "반찬통",
            "락앤락",
            "보온병",
            "텀블러",
            "뒤집개",
            "머그컵",
            "젓가락",
            "숟가락",
            "냄비",
            "도마",
            "식칼",
            "과도",
            "국자",
            "그릇",
            "접시",
            "포크",
            "채반",
            "채칼",
            "강판",
            "물통",
        ),
    ),
    (
        "stationery_electronics",
        (
            "스카치테이프",
            "박스테이프",
            "순간접착제",
            "스케치북",
            "빨래집게",
            "알카라인",
            "건전지",
            "배터리",
            "멀티탭",
            "충전기",
            "케이블",
            "형광등",
            "지우개",
            "접착제",
            "슬리퍼",
            "옷걸이",
            "건조대",
            "배양토",
            "목공풀",
            "볼펜",
            "연필",
            "공책",
            "노트",
            "테이프",
            "가위",
            "딱풀",
            "전구",
            "우산",
            "양말",
            "화분",
        ),
    ),
)

# Standalone word-only keywords that are too short for substring matching
_STANDALONE_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("household", "랩"),
)


def _mask_food_overrides(text: str) -> str:
    masked = text
    for token in _FOOD_OVERRIDE_TOKENS:
        if token in masked:
            masked = masked.replace(token, " ")
    return re.sub(r"\s{2,}", " ", masked).strip()


def classify_non_food(
    name: str,
    tags: Optional[list[str]] = None,
) -> tuple[bool, Optional[str]]:
    """Classify whether a product name represents a non-food item.

    Returns (is_non_food, non_food_category).
    """
    norm = normalize_text(name)
    if norm:
        masked = _mask_food_overrides(norm)

        for category, keywords in _CATEGORY_KEYWORDS:
            for kw in keywords:
                if kw in masked:
                    return True, category

        tokens = set(re.split(r"[\s/(),\-]+", masked))
        for category, kw in _STANDALONE_KEYWORDS:
            if kw in tokens:
                return True, category

    if tags:
        for tag in tags:
            cat = _TAG_TO_CATEGORY.get(tag.strip())
            if cat is not None:
                return True, cat

    return False, None
