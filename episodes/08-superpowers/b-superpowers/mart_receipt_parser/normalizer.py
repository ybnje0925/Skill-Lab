from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from mart_receipt_parser.models import PromoInfo


class LineKind(Enum):
    ITEM = "item"
    DISCOUNT_SUBLINE = "discount_subline"
    NOISE = "noise"


@dataclass(frozen=True)
class DiscountSubline:
    amount: int
    promo: Optional[PromoInfo]
    raw_line: str


_SYMBOL_TRANSLATION = str.maketrans(
    {
        "×": "*",
        "✕": "*",
        "✖": "*",
        "￦": "₩",
        "원": "원",
        "\u00a0": " ",
        "\u3000": " ",
    }
)

_SEPARATOR_RE = re.compile(r"^[\s\-=_*~•·.]+$")
_BARCODE_RE = re.compile(r"^(?:[Pp]\s+)?\d{8,14}$")
_PRICE_ONLY_RE = re.compile(r"^[+-]?\s*₩?\s*\d{1,3}(?:,\d{3})*\s*원?$")
_DATE_META_RE = re.compile(
    r"^(?:거래일시|주문일시|결제일시|판매일시|발행일시|일시|날짜|주문일)\s*[:：]?"
)
_HEADER_META_RE = re.compile(
    r"^(?:사업자(?:등록)?번호|대표자|대표이사|전화|TEL|Tel|FAX|주소|매장명|점포명|POS|포스|거래번호|주문번호|승인번호|카드번호|영수증\s*번호|고객센터|교환|환불)\b",
    re.IGNORECASE,
)
_STORE_BRACKET_ONLY_RE = re.compile(r"^\[[^\]]*(?:마트|점|스토어|슈퍼|편의점|컬리|쿠팡|SSG|GS25|CU|세븐일레븐|이마트24)[^\]]*\]$")
_STORE_TITLE_ONLY_RE = re.compile(
    r"^(?:이마트|홈플러스|롯데마트|하나로마트|노브랜드|트레이더스|코스트코|쿠팡(?:\s*로켓프레시)?|마켓컬리|SSG닷컴|GS25|CU|세븐일레븐|이마트24)(?:\s+[가-힣A-Za-z0-9]*(?:점|몰|주문내역|영수증|온라인|장바구니))*\s*$"
)
_TABLE_HEADER_RE = re.compile(
    r"^(?:No\.?\s*)?(?:상품명|품목명|품목|상품)(?:\s|/|\||,)+(?:단가|수량|가격|금액)"
)
_LEGEND_RE = re.compile(r"^[*#※]\s*(?:면세|과세|행사|표시)")

_SUMMARY_KEYWORDS = (
    "합계",
    "총액",
    "총 결제금액",
    "총결제금액",
    "총 주문금액",
    "총주문금액",
    "총 상품금액",
    "결제금액",
    "결제예정금액",
    "받을금액",
    "받은금액",
    "거스름돈",
    "과세물품",
    "과세물품가액",
    "과세금액",
    "과세가액",
    "공급가액",
    "면세물품",
    "면세물품가액",
    "면세금액",
    "면세가액",
    "부가세",
    "부가가치세",
    "VAT",
    "신용카드",
    "체크카드",
    "현금결제",
    "현금영수증",
    "카카오페이",
    "네이버페이",
    "삼성페이",
    "애플페이",
    "포인트",
    "적립",
    "배송비",
    "배달팁",
    "배달비",
    "무료배송",
    "로켓배송",
    "로켓프레시",
    "새벽배송",
    "배송완료",
    "주문완료",
    "결제완료",
    "구매확정",
)

_GLOBAL_DISCOUNT_PREFIXES = (
    "총 할인",
    "총할인",
    "전체할인",
    "전체 할인",
    "장바구니",
    "주문할인",
    "등급할인",
    "결제할인",
)

_BAG_ITEM_KEYWORDS = ("종량제", "재사용봉투", "쇼핑백", "쓰레기봉투", "음식물봉투", "비닐봉투")

_DISCOUNT_KEYWORDS_RE = re.compile(
    r"(?:할인|에누리|증정|쿠폰|행사|차감|1\s*\+\s*1|2\s*\+\s*1|3\s*\+\s*1)"
)
_NEG_AMOUNT_RE = re.compile(r"-\s*₩?\s*(\d{1,3}(?:,\d{3})+|\d+)\s*원?\s*$")
_SUBLINE_N_PLUS_M_RE = re.compile(r"(?<![A-Za-z0-9가-힣])(\d{1,2})\s*\+\s*(\d{1,2})(?![A-Za-z0-9가-힣])")

_INDEX_PREFIX_RE = re.compile(r"^(?:\d{1,3}\s*[.)]\s*|\d{3}\s+)")
_MARKER_PREFIX_RE = re.compile(r"^(?:[*#ㆍ•·]\s*|(?:면|과)\)\s*)")
_BRACKET_TAG_RE = re.compile(r"^[\[(]([^\]\)]+)[\])]\s*")

_NOISE_BRACKET_TAGS = {
    "면세",
    "과세",
    "면",
    "과",
    "냉장",
    "냉동",
    "실온",
    "상온",
    "새벽배송",
    "로켓프레시",
    "로켓배송",
    "로켓와우",
    "당일배송",
    "무료배송",
    "특가",
    "기획",
    "행사",
    "인기",
    "추천",
    "베스트",
    "신상",
    "할인",
    "세일",
    "단독",
    "한정",
    "국내산",
    "국산",
    "유기농",
    "무항생제",
}

_NON_FOOD_HINT_TAGS = {
    "생활",
    "생활용품",
    "비식품",
    "주방용품",
    "주방",
    "욕실",
    "욕실용품",
    "청소",
    "세제",
    "문구",
    "가전",
    "반려동물",
    "애견",
    "애묘",
    "위생",
    "화장품",
    "뷰티",
}


def normalize_text(text: str) -> str:
    """Normalize full-width characters, multiplication symbols, and whitespace."""
    normalized = unicodedata.normalize("NFKC", text)
    normalized = normalized.translate(_SYMBOL_TRANSLATION)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"[ \t]+", " ", normalized)
    return normalized.strip()


def _is_global_discount_line(norm: str) -> bool:
    return any(norm.startswith(prefix) for prefix in _GLOBAL_DISCOUNT_PREFIXES)


def parse_discount_subline(line: str) -> Optional[DiscountSubline]:
    """Parse a POS discount sub-line (e.g. '1+1 행사할인 -1,700')."""
    norm = normalize_text(line)
    if not norm or _is_global_discount_line(norm):
        return None

    m_amt = _NEG_AMOUNT_RE.search(norm)
    if not m_amt:
        return None
    if not _DISCOUNT_KEYWORDS_RE.search(norm):
        return None

    amount = int(m_amt.group(1).replace(",", ""))
    promo: Optional[PromoInfo] = None
    m_promo = _SUBLINE_N_PLUS_M_RE.search(norm[: m_amt.start()])
    if m_promo:
        buy = int(m_promo.group(1))
        free = int(m_promo.group(2))
        if 1 <= buy <= 10 and 1 <= free <= 5:
            promo = PromoInfo(
                kind="n_plus_m",
                buy=buy,
                free=free,
                label=f"{buy}+{free}",
                scope="discount_line",
            )

    return DiscountSubline(amount=amount, promo=promo, raw_line=line)


def classify_line(line: str, has_prev_item: bool = False) -> LineKind:
    """Classify a receipt line into ITEM, DISCOUNT_SUBLINE, or NOISE."""
    norm = normalize_text(line)
    if not norm:
        return LineKind.NOISE

    if _SEPARATOR_RE.match(norm) or _BARCODE_RE.match(norm) or _PRICE_ONLY_RE.match(norm):
        return LineKind.NOISE

    if _DATE_META_RE.match(norm) or _HEADER_META_RE.match(norm):
        return LineKind.NOISE

    if _STORE_BRACKET_ONLY_RE.match(norm) or _STORE_TITLE_ONLY_RE.match(norm):
        return LineKind.NOISE

    if _TABLE_HEADER_RE.match(norm) or _LEGEND_RE.match(norm):
        return LineKind.NOISE

    if _is_global_discount_line(norm):
        return LineKind.NOISE

    # Explicit bag/packaging items should never be swallowed by summary heuristics
    if any(kw in norm for kw in _BAG_ITEM_KEYWORDS):
        return LineKind.ITEM

    # Check discount sub-line before general summary noise
    if parse_discount_subline(norm) is not None:
        return LineKind.DISCOUNT_SUBLINE if has_prev_item else LineKind.NOISE

    # Check summary / payment / delivery metadata lines
    upper = norm.upper()
    for kw in _SUMMARY_KEYWORDS:
        kw_upper = kw.upper()
        if upper == kw_upper or upper.startswith(kw_upper + " ") or upper.startswith(kw_upper + ":") or upper.startswith(kw_upper + "("):
            return LineKind.NOISE

    # Standalone date-only or order-date lines like "2026.03.15 주문"
    if re.match(r"^\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?(?:\s*(?:주문|결제|배송))?$", norm):
        return LineKind.NOISE

    return LineKind.ITEM


def strip_item_prefixes(line: str) -> tuple[str, list[str]]:
    """Strip receipt line numbers, tax markers, and delivery/storage bracket tags.

    Returns (cleaned_text, non_food_hint_tags).
    Preserves promo tags like [1+1] or (2+1) for downstream promo extraction.
    """
    text = normalize_text(line)
    hint_tags: list[str] = []

    changed = True
    while changed:
        changed = False

        m_idx = _INDEX_PREFIX_RE.match(text)
        if m_idx:
            text = text[m_idx.end() :].lstrip()
            changed = True
            continue

        m_mk = _MARKER_PREFIX_RE.match(text)
        if m_mk:
            text = text[m_mk.end() :].lstrip()
            changed = True
            continue

        m_tag = _BRACKET_TAG_RE.match(text)
        if m_tag:
            inner = m_tag.group(1).strip()
            if inner in _NON_FOOD_HINT_TAGS:
                hint_tags.append(inner)
                text = text[m_tag.end() :].lstrip()
                changed = True
                continue
            if inner in _NOISE_BRACKET_TAGS:
                text = text[m_tag.end() :].lstrip()
                changed = True
                continue

    return text.strip(), hint_tags
