"""Compiled regex patterns and unit tables for Korean mart receipt parsing."""

from __future__ import annotations

import re

# Fullwidth / variant symbol normalization table
CHAR_TRANSLATION = str.maketrans(
    {
        "×": "x",
        "✕": "x",
        "✖": "x",
        "＊": "*",
        "＋": "+",
        "－": "-",
        "（": "(",
        "）": ")",
        "［": "[",
        "］": "]",
        "，": ",",
        "．": ".",
        "／": "/",
        "：": ":",
        "ℓ": "L",
        "㎖": "ml",
        "㎏": "kg",
        "ｇ": "g",
        "ｍ": "m",
        "ｌ": "l",
        "Ｌ": "L",
        "\u00a0": " ",
        "\u200b": "",
    }
)

# Canonical unit mapping -> (normalized_unit_label, base_unit, multiplier_to_base)
UNIT_CONVERSION: dict[str, tuple[str, str, float]] = {
    "kg": ("kg", "g", 1000.0),
    "g": ("g", "g", 1.0),
    "mg": ("mg", "g", 0.001),
    "l": ("L", "ml", 1000.0),
    "ml": ("ml", "ml", 1.0),
    "m": ("m", "cm", 100.0),
    "cm": ("cm", "cm", 1.0),
    "mm": ("mm", "cm", 0.1),
    "구": ("구", "ea", 1.0),
    "매": ("매", "ea", 1.0),
    "장": ("장", "ea", 1.0),
    "롤": ("롤", "ea", 1.0),
    "입": ("입", "ea", 1.0),
    "개입": ("개입", "ea", 1.0),
    "개": ("개", "ea", 1.0),
    "봉": ("봉", "ea", 1.0),
    "봉입": ("봉", "ea", 1.0),
    "팩": ("팩", "ea", 1.0),
    "캔": ("캔", "ea", 1.0),
    "병": ("병", "ea", 1.0),
    "펫": ("펫", "ea", 1.0),
    "페트": ("페트", "ea", 1.0),
    "포": ("포", "ea", 1.0),
    "정": ("정", "ea", 1.0),
    "캡슐": ("캡슐", "ea", 1.0),
    "스틱": ("스틱", "ea", 1.0),
    "티백": ("티백", "ea", 1.0),
    "알": ("알", "ea", 1.0),
    "쪽": ("쪽", "ea", 1.0),
    "줄": ("줄", "ea", 1.0),
    "곽": ("곽", "ea", 1.0),
    "갑": ("갑", "ea", 1.0),
    "통": ("통", "ea", 1.0),
    "판": ("판", "ea", 1.0),
    "송이": ("송이", "ea", 1.0),
    "단": ("단", "ea", 1.0),
    "망": ("망", "ea", 1.0),
    "ea": ("EA", "ea", 1.0),
    "pcs": ("PCS", "ea", 1.0),
    "p": ("P", "ea", 1.0),
}

MEASURE_UNIT_PATTERN = r"(?:kg|mg|ml|mm|cm|g|l|m)"
PACK_UNIT_PATTERN = (
    r"(?:개입|봉입|티백|캡슐|스틱|페트|송이|박스|box|세트|묶음|pcs|ea"
    r"|입|개|봉|팩|캔|병|펫|포|구|롤|매|장|정|알|줄|곽|갑|통|판|단|망|p)"
)
COUNT_SPEC_UNIT_PATTERN = (
    r"(?:개입|봉입|티백|캡슐|스틱|송이|pcs|ea"
    r"|구|매|장|롤|입|봉|팩|캔|병|포|정|알|줄|곽|갑|판)"
)
ORDER_QTY_UNIT_PATTERN = (
    r"(?:박스|box|세트|묶음|pcs|ea|개|팩|봉|병|캔|통|망|단|판|곽|갑|장|롤|포|줄)"
)

# Line-level structural patterns
SEPARATOR_LINE_RE = re.compile(r"^[\s\-=_*·•~+|/.,:;]{3,}$")
DATE_ONLY_LINE_RE = re.compile(
    r"^\s*(?:주문일시?|거래일시?|판매일시?|결제일시?|일시)?\s*[:：]?\s*"
    r"\d{2,4}[-./년]\s*\d{1,2}[-./월]\s*\d{1,2}일?"
    r"(?:\s*\([월화수목금토일]\))?"
    r"(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?\s*$"
)

# Column header lines on receipts
COLUMN_HEADER_RE = re.compile(
    r"^\s*(?:no\.?|번호|순번)?\s*(?:상품명|품목명|품목|상품)\s+"
    r"(?:단가|수량|금액|가격|규격|판매가|할인).*$",
    re.IGNORECASE,
)

# Store header or footer lines (only skipped when no price/spec/qty is present)
STORE_HEADER_RE = re.compile(
    r"^\s*(?:\(주\)\s*)?"
    r"(?:이마트|emart|트레이더스|노브랜드|홈플러스|롯데마트|롯데슈퍼|하나로마트|"
    r"코스트코|costco|쿠팡|로켓프레시|마켓컬리|컬리|ssg|쓱배송|네이버\s*장보기|"
    r"다이소|올리브영|gs25|gs더프레시|cu|세븐일레븐|이마트24|킴스클럽|메가마트|"
    r"초록마을|오아시스마켓)"
    r"(?:\s+[가-힣a-zA-Z0-9]+점|\s+익스프레스|\s+몰|\s+온라인|\s+프레시)?\s*$",
    re.IGNORECASE,
)

# Online delivery/status standalone lines
STATUS_ONLY_RE = re.compile(
    r"^\s*(?:배송완료|새벽배송\s*완료|새벽배송|샛별배송|로켓프레시|로켓배송|"
    r"쓱배송|결제완료|구매확정|주문완료|배송중|상품준비중|무료배송|교환/반품|"
    r"영수증|간이영수증|전자영수증|주문내역|주문상세|결제내역)\s*$"
)

# Metadata, payment, and total summary lines
METADATA_LINE_RE = re.compile(
    r"^\s*(?:"
    r"총?\s*(?:합계(?:금액)?|결제(?:금액|액)?|주문(?:금액|액)|상품(?:금액|액)|구매(?:금액|액)|판매(?:금액|액)|물품가액|할인(?:금액|액|합계)|에누리)|"
    r"합\s*계(?:\s*금액)?|소\s*계|총\s*액|총\s*수\s*량|최종\s*결제(?:금액)?|"
    r"(?:과세|면세)\s*(?:물품|대상)?\s*(?:가액|합계|금액)?|부가(?:가치)?세|v\.?a\.?t\.?|"
    r"배송비|배달비|배달팁|포장비|봉투값\s*합계|"
    r"신용카드|체크카드|카드결제|카드승인|현금결제|현금영수증|간편결제|결제수단|결제방법|"
    r"네이버페이|카카오페이|삼성페이|애플페이|토스페이|페이코|"
    r"받은금액|거스름돈|잔액|승인번호|승인일시|가맹점번호|카드번호|할부개월|"
    r"포인트\s*(?:적립|사용|잔액)?|적립(?:포인트|예정|금액)|신세계포인트|엘포인트|마이홈플러스|"
    r"사업자(?:등록)?번호|대표자?|전화(?:번호)?|tel\.?|fax\.?|주소|매장명?|점포명?|"
    r"영수증번호|거래번호|주문번호|포스번호|pos\b|담당자|계산원|캐셔|"
    r"교환/?환불|교환\s*및\s*환불|반품\s*안내|고객센터|감사합니다|이용해\s*주셔서|"
    r"쿠폰\s*할인|장바구니\s*쿠폰|카드\s*즉시\s*할인|멤버십\s*할인"
    r")(?:\s|[:：.]|$)",
    re.IGNORECASE,
)

# Discount / promo continuation line attached to the previous item
DISCOUNT_SUBLINE_RE = re.compile(
    r"^\s*(?:[└ㄴ>\-•*]\s*)?"
    r"(?:(?:\[|\()?(?:1\s*\+\s*1|2\s*\+\s*1|3\s*\+\s*1|n\s*\+\s*1|행사|증정|즉시|카드|멤버십|쿠폰|추가|점포|에누리)?\s*"
    r"(?:행사\s*할인|증정\s*할인|즉시\s*할인|카드\s*할인|쿠폰\s*할인|할인|에누리|증정)(?:\]|\))?)"
    r"[\s:]*(-?\s*[\d,]+)\s*원?\s*$",
    re.IGNORECASE,
)

# POS price/quantity continuation line (no product name, only optional barcode + numeric cols)
BARCODE_TOKEN_RE = re.compile(r"(?<!\d)(\d{8,14})(?!\d)")
POS_CONTINUATION_RE = re.compile(
    r"^\s*(?:(?P<barcode>\d{8,14})\s+)?"
    r"(?P<col1>[\d,]+)\s*원?\s+"
    r"(?P<col2>\d+(?:\.\d+)?)\s*(?:개|EA|ea)?\s+"
    r"(?P<col3>[\d,]+)\s*원?\s*(?:[과면*T])?\s*$"
)
ONLINE_CONTINUATION_RE = re.compile(
    r"^\s*(?:"
    r"(?P<price1>[\d,]+)\s*원\s*[/·|,]\s*(?:수량\s*)?(?P<qty1>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")?"
    r"|"
    r"(?:수량\s*)?(?P<qty2>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")\s*[/·|,]\s*(?P<price2>[\d,]+)\s*원?"
    r"|"
    r"(?P<price3>[\d,]+)\s*원"
    r"|"
    r"수량\s*[: ]?\s*(?P<qty3>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")?"
    r")\s*$",
    re.IGNORECASE,
)

# Leading markers on item lines
LEADING_INDEX_RE = re.compile(r"^\s*(?:\d{1,3}[.)]|\d{3}\s+|#\d+\s+)")
TAX_EXEMPT_PREFIX_RE = re.compile(r"^\s*(?:\*|면\s+|\[면세\]\s*|\(면세\)\s*)")
TAX_EXEMPT_SUFFIX_RE = re.compile(r"(?:\s+(?:면|면세|\*)|\[면세\]|\(면세\))\s*$")

# Trailing POS columns on a single item line: `<unit_price> <qty> <total_price>`
TRAILING_POS_3COL_RE = re.compile(
    r"(?P<sep>\s+)"
    r"(?P<unit_price>\d{1,3}(?:,\d{3})+|\d{2,7})\s*원?\s+"
    r"(?P<qty>\d+(?:\.\d{1,3})?)\s*(?:개|ea)?\s+"
    r"(?P<total_price>\d{1,3}(?:,\d{3})+|\d{2,7})\s*원?"
    r"(?:\s*(?P<tax>[과면*T]))?\s*$",
    re.IGNORECASE,
)

# Trailing POS 2 columns when unit_price/total_price or qty/total_price are tab/multi-space separated
TRAILING_POS_2COL_RE = re.compile(
    r"(?:\t+|\s{2,})"
    r"(?P<qty>\d+)\s*(?:개|ea)?(?:\t+|\s+)"
    r"(?P<total_price>\d{1,3}(?:,\d{3})+|\d{3,7})\s*원?"
    r"(?:\s*(?P<tax>[과면*T]))?\s*$",
    re.IGNORECASE,
)

# Trailing won price (e.g. "7,980원", "₩11,980", "11980원")
WON_PRICE_RE = re.compile(
    r"(?:₩\s*|(?<!\d))(?P<price>\d{1,3}(?:,\d{3})+|\d{2,7})\s*원(?![가-힣])|"
    r"₩\s*(?P<won_price>\d{1,3}(?:,\d{3})+|\d{2,7})(?!\d)"
)

# Trailing bare price with comma (e.g. "서울우유 1L 2,980")
TRAILING_COMMA_PRICE_RE = re.compile(
    r"\s+(?P<price>\d{1,3}(?:,\d{3})+)(?:\s*(?P<tax>[과면*T]))?\s*$"
)

# Explicit order quantity patterns (in segments or trailing)
EXPLICIT_QTY_LABEL_RE = re.compile(
    r"(?:수량|주문수량|구매수량)\s*[:：]?\s*(?P<qty>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")?",
    re.IGNORECASE,
)
SEGMENT_QTY_ONLY_RE = re.compile(
    r"^\s*(?:x\s*)?(?P<qty>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")\s*$|^\s*[x*]\s*(?P<xqty>\d+)\s*$",
    re.IGNORECASE,
)
SEGMENT_PRICE_ONLY_RE = re.compile(
    r"^\s*(?:₩\s*)?(?P<price>\d{1,3}(?:,\d{3})+|\d{2,7})\s*원?\s*$"
)
TRAILING_ORDER_QTY_RE = re.compile(
    r"(?:(?<=[\s,/|·\-])|^)"
    r"(?:(?:수량\s*[:：]?\s*(?P<label_qty>\d+)\s*(?:" + ORDER_QTY_UNIT_PATTERN + r")?)"
    r"|(?:[x*]\s*(?P<x_qty>\d+))"
    r"|(?P<unit_qty>\d+)\s*(?P<unit>" + ORDER_QTY_UNIT_PATTERN + r"))\s*$",
    re.IGNORECASE,
)

# Protection patterns that must NOT be misread as 1+1 promotions
GRADE_PLUS_RE = re.compile(r"\b1\+{1,2}\s*등급\b")
BONUS_MEASURE_RE = re.compile(
    r"(?P<v1>\d+(?:\.\d+)?)\s*(?P<u1>" + MEASURE_UNIT_PATTERN + r"|" + COUNT_SPEC_UNIT_PATTERN + r")"
    r"\s*\+\s*"
    r"(?P<v2>\d+(?:\.\d+)?)\s*(?P<u2>" + MEASURE_UNIT_PATTERN + r"|" + COUNT_SPEC_UNIT_PATTERN + r")",
    re.IGNORECASE,
)

# Promotion patterns (1+1, 2+1, 3+1, 원플러스원, 투플러스원, 증정, 덤)
N_PLUS_M_RE = re.compile(
    r"(?:[\[(]\s*)?"
    r"(?P<cross>교차\s*)?"
    r"(?<!\d)(?P<buy>[1-9])\s*\+\s*(?P<free>[1-9])(?!\s*(?:\d|등급|"
    + MEASURE_UNIT_PATTERN
    + r"|"
    + COUNT_SPEC_UNIT_PATTERN
    + r"))"
    r"(?:\s*(?:행사|증정|교차|기획|특가|적용|이벤트))?"
    r"(?:\s*[\])])?",
    re.IGNORECASE,
)
KOREAN_PLUS_PROMO_RE = re.compile(
    r"(?:[\[(]\s*)?(?P<word>원\s*플러스\s*원|투\s*플러스\s*원|쓰리\s*플러스\s*원)(?:\s*행사)?(?:\s*[\])])?"
)
FREEBIE_PROMO_RE = re.compile(
    r"(?:[\[(]\s*(?:추가\s*증정|교차\s*증정|증정품?|사은품|덤\s*증정|덤)\s*[\])]"
    r"|\b(?:추가\s*증정|교차\s*증정|증정품|사은품|덤\s*증정)\b)"
)

# Spec patterns (ordered from most specific to most general)
# 1a. Measure + explicit multiplier (`*`, `x`, `(`) + optional bonus (e.g., 210g*6입, 500ml x 24캔, 27m*30롤, 120g(5입))
SPEC_MEASURE_X_PACK_EXPLICIT_RE = re.compile(
    r"(?<![a-zA-Z0-9])"
    r"(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>" + MEASURE_UNIT_PATTERN + r")"
    r"(?:\s*(?:\*|x)\s*|\s*\(\s*)"
    r"(?P<pack>\d+)\s*(?:(?P<pack_unit>" + PACK_UNIT_PATTERN + r")|(?![a-zA-Z]))"
    r"(?:\s*\))?"
    r"(?:\s*\+\s*(?P<bval>\d+(?:\.\d+)?)\s*(?P<bunit>" + MEASURE_UNIT_PATTERN + r"|" + PACK_UNIT_PATTERN + r"))?",
    re.IGNORECASE,
)

# 1b. Measure + bonus measure (e.g., 1L+200ml, 500ml+500ml, 300g+100g)
SPEC_MEASURE_BONUS_RE = re.compile(
    r"(?<![a-zA-Z0-9])"
    r"(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>" + MEASURE_UNIT_PATTERN + r")"
    r"\s*\+\s*"
    r"(?P<bval>\d+(?:\.\d+)?)\s*(?P<bunit>" + MEASURE_UNIT_PATTERN + r")",
    re.IGNORECASE,
)

# 1c. Measure + whitespace + pack count with unit (e.g., 100g 10팩, 27m 30롤, 20L 10매, 1000ml 2개입)
SPEC_MEASURE_SPACE_PACK_RE = re.compile(
    r"(?<![a-zA-Z0-9])"
    r"(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>" + MEASURE_UNIT_PATTERN + r")"
    r"\s+"
    r"(?P<pack>\d+)\s*(?P<pack_unit>" + PACK_UNIT_PATTERN + r")"
    r"(?:\s*\+\s*(?P<bval>\d+(?:\.\d+)?)\s*(?P<bunit>" + MEASURE_UNIT_PATTERN + r"|" + PACK_UNIT_PATTERN + r"))?",
    re.IGNORECASE,
)

# 3. Count spec + multiplier (e.g., 70매*10팩, 30구*2판, 20티백 x 3박스, 80매+20매)
SPEC_COUNT_X_PACK_RE = re.compile(
    r"(?<![a-zA-Z0-9])"
    r"(?P<val>\d+)\s*(?P<unit>" + COUNT_SPEC_UNIT_PATTERN + r")"
    r"\s*(?:\*|x)\s*"
    r"(?P<pack>\d+)\s*(?P<pack_unit>" + PACK_UNIT_PATTERN + r")?",
    re.IGNORECASE,
)
SPEC_COUNT_BONUS_RE = re.compile(
    r"(?<![a-zA-Z0-9])"
    r"(?P<val>\d+)\s*(?P<unit>" + COUNT_SPEC_UNIT_PATTERN + r")"
    r"\s*\+\s*"
    r"(?P<bval>\d+)\s*(?P<bunit>" + COUNT_SPEC_UNIT_PATTERN + r")",
    re.IGNORECASE,
)

# 4. Standalone measure (e.g., 1.05kg, 500ml, 300g, 2L, 20L)
SPEC_MEASURE_ONLY_RE = re.compile(
    r"(?<![a-zA-Z0-9])(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>" + MEASURE_UNIT_PATTERN + r")(?![a-zA-Z])",
    re.IGNORECASE,
)

# 5. Standalone count spec (e.g., 30구, 30롤, 100매, 12입, 5개입, 6봉)
SPEC_COUNT_ONLY_RE = re.compile(
    r"(?<![a-zA-Z0-9])(?P<val>\d+)\s*(?P<unit>" + COUNT_SPEC_UNIT_PATTERN + r")(?![a-zA-Z가-힣])",
    re.IGNORECASE,
)

# Bracketed noise tags to strip from item names (preserved in ParsedItem.tags)
NOISE_TAG_RE = re.compile(
    r"[\[(]\s*(?P<tag>"
    r"새벽배송|샛별배송|로켓프레시|로켓배송|쓱배송|당일배송|무료배송|직배송|"
    r"냉장|냉동|상온|실온|신선|산지직송|"
    r"특가|초특가|행사|기획|기획상품|할인|타임세일|한정|단독|인기|베스트|추천|신상|재구매|"
    r"면세|과세|행사상품|e카드|카드할인|쿠폰"
    r")\s*[\])]",
    re.IGNORECASE,
)
