from __future__ import annotations

import re
from typing import Optional

from mart_receipt_parser.models import PromoInfo
from mart_receipt_parser.normalizer import normalize_text

# Pack-scoped N+M: e.g. "(5+1입)", "12+2개", "4+1봉", "3+1캔"
_PACK_UNIT_PATTERN = r"(?:개입|병입|캔입|봉입|팩입|매입|롤입|입|봉|팩|병|캔|매|롤|포|줄|구|개)"
_PACK_N_PLUS_M_RE = re.compile(
    rf"(?P<wrap_l>[\[(])?\s*(?P<buy>\d{{1,2}})\s*\+\s*(?P<free>\d{{1,2}})\s*{_PACK_UNIT_PATTERN}\s*(?P<wrap_r>[\])])?"
)

# Line-scoped bracketed or standalone N+M: e.g. "[1+1]", "(2+1)", " 2+1 ", "3+1"
_LINE_BRACKET_N_PLUS_M_RE = re.compile(
    r"[\[(]\s*(?P<buy>\d{1,2})\s*\+\s*(?P<free>\d{1,2})\s*(?:행사|기획)?\s*[\])]"
)
_LINE_PLAIN_N_PLUS_M_RE = re.compile(
    r"(?<![A-Za-z0-9가-힣])(?P<buy>\d{1,2})\s*\+\s*(?P<free>\d{1,2})(?![A-Za-z0-9가-힣%])"
)

# Korean spoken N+1 names
_KOREAN_PROMO_RE = re.compile(r"(?P<word>원플러스원|투플러스원|쓰리플러스원)")
_KOREAN_PROMO_MAP = {
    "원플러스원": (1, 1, "1+1"),
    "투플러스원": (2, 1, "2+1"),
    "쓰리플러스원": (3, 1, "3+1"),
}

# Explicit bonus gift patterns: "+1증정", "+2개 증정", "1개 증정", "(증정)", "[증정]", "덤"
_PLUS_BONUS_RE = re.compile(
    r"(?:[\[(]\s*)?\+\s*(?P<free>\d{1,2})\s*(?:개|입|봉|팩|병|캔)?\s*증정(?:\s*[\])])?"
)
_GENERIC_BONUS_RE = re.compile(r"[\[(]\s*(?:증정|덤|사은품)\s*[\])]|(?<=\s)(?:증정|덤)(?=\s|$)")


def _clean_spaces(text: str) -> str:
    return re.sub(r"\s{2,}", " ", text).strip()


def _remove_span(text: str, start: int, end: int) -> str:
    left = text[:start].rstrip()
    right = text[end:].lstrip()
    if left and right:
        return _clean_spaces(f"{left} {right}")
    return _clean_spaces(left or right)


def extract_promo(text: str) -> tuple[Optional[PromoInfo], str]:
    """Extract 1+1 / N+M / bonus promotion info from an item text."""
    norm = normalize_text(text)
    if not norm:
        return None, ""

    # 1. Pack-scoped N+M (e.g. "(5+1입)", "12+2개", "4+1봉")
    m_pack = _PACK_N_PLUS_M_RE.search(norm)
    if m_pack:
        buy = int(m_pack.group("buy"))
        free = int(m_pack.group("free"))
        if 1 <= buy <= 30 and 1 <= free <= 10:
            promo = PromoInfo(
                kind="n_plus_m",
                buy=buy,
                free=free,
                label=f"{buy}+{free}",
                scope="pack",
            )
            return promo, _remove_span(norm, m_pack.start(), m_pack.end())

    # 2. Bracketed line-scoped N+M (e.g. "[1+1]", "(2+1)")
    m_brk = _LINE_BRACKET_N_PLUS_M_RE.search(norm)
    if m_brk:
        buy = int(m_brk.group("buy"))
        free = int(m_brk.group("free"))
        if 1 <= buy <= 10 and 1 <= free <= 5:
            promo = PromoInfo(
                kind="n_plus_m",
                buy=buy,
                free=free,
                label=f"{buy}+{free}",
                scope="line",
            )
            return promo, _remove_span(norm, m_brk.start(), m_brk.end())

    # 3. Plain standalone N+M (e.g. "코카콜라 500ml 2+1")
    m_plain = _LINE_PLAIN_N_PLUS_M_RE.search(norm)
    if m_plain:
        buy = int(m_plain.group("buy"))
        free = int(m_plain.group("free"))
        if 1 <= buy <= 10 and 1 <= free <= 5:
            promo = PromoInfo(
                kind="n_plus_m",
                buy=buy,
                free=free,
                label=f"{buy}+{free}",
                scope="line",
            )
            return promo, _remove_span(norm, m_plain.start(), m_plain.end())

    # 4. Korean word promos ("원플러스원", "투플러스원", "쓰리플러스원")
    m_kr = _KOREAN_PROMO_RE.search(norm)
    if m_kr:
        buy, free, label = _KOREAN_PROMO_MAP[m_kr.group("word")]
        promo = PromoInfo(
            kind="n_plus_m",
            buy=buy,
            free=free,
            label=label,
            scope="line",
        )
        return promo, _remove_span(norm, m_kr.start(), m_kr.end())

    # 5. Explicit "+N 증정"
    m_plus_bonus = _PLUS_BONUS_RE.search(norm)
    if m_plus_bonus:
        free = int(m_plus_bonus.group("free"))
        if 1 <= free <= 10:
            promo = PromoInfo(
                kind="bonus",
                buy=1,
                free=free,
                label=f"+{free}증정",
                scope="line",
            )
            return promo, _remove_span(norm, m_plus_bonus.start(), m_plus_bonus.end())

    # 6. Generic bonus "(증정)" / "[증정]" / "덤"
    m_bonus = _GENERIC_BONUS_RE.search(norm)
    if m_bonus:
        promo = PromoInfo(
            kind="bonus",
            buy=1,
            free=0,
            label="증정",
            scope="line",
        )
        return promo, _remove_span(norm, m_bonus.start(), m_bonus.end())

    return None, norm


def compute_unit_breakdown(
    pack_count: int,
    quantity: int,
    promo: Optional[PromoInfo],
) -> tuple[int, int, int]:
    """Return (paid_units, free_units, total_units) for the given pack, qty, and promo."""
    pack = max(1, pack_count)
    qty = max(1, quantity)

    if promo is None:
        total = pack * qty
        return total, 0, total

    if promo.scope == "pack":
        total = pack * qty
        free = promo.free * qty
        paid = max(0, total - free)
        return paid, free, total

    if promo.scope == "discount_line":
        total = pack * qty
        group_size = promo.buy + promo.free
        groups = qty // group_size if group_size > 0 else 0
        free = pack * groups * promo.free
        paid = max(0, total - free)
        return paid, free, total

    # scope == "line"
    if promo.free == 0:
        total = pack * qty
        return total, 0, total

    paid = pack * qty * promo.buy
    free = pack * qty * promo.free
    total = paid + free
    return paid, free, total
