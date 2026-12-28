from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from mart_receipt_parser.models import SpecInfo
from mart_receipt_parser.normalizer import normalize_text


@dataclass(frozen=True)
class PriceQtyInfo:
    unit_price: Optional[int]
    quantity: int
    total_price: Optional[int]
    remaining: str


# Tabular POS columns at line end: "<unit_price> <qty> <total_price>"
_TABULAR_3COL_RE = re.compile(
    r"\s+₩?(\d{1,3}(?:,\d{3})+|\d{2,7})\s+(\d{1,3})\s+₩?(\d{1,3}(?:,\d{3})+|\d{2,7})원?\s*$"
)
# Tabular 2-col at line end: "<qty> <total_price>" when qty is small and price has comma or '원'
_TABULAR_2COL_RE = re.compile(
    r"\s+(\d{1,2})\s+₩?(\d{1,3}(?:,\d{3})+|(?:\d{3,7})원)\s*$"
)
# Trailing explicit price: "5,980원", "₩12,900", or ", 13,000원" / "/ 5,980원" / "- 39,800원"
# Never split on a thousands-separator comma between digits (e.g. "12,900원").
_TRAILING_PRICE_RE = re.compile(
    r"(?:^|(?:[\s/|-]|,(?!\d{3}\b))[\s,/|-]*)(?:₩\s*(\d{1,3}(?:,\d{3})+|\d{2,7})원?|(\d{1,3}(?:,\d{3})+|\d{2,7})\s*원|(\d{1,3}(?:,\d{3})+))\s*$"
)
# Explicit quantity markers: "(수량: 2)", "- 수량 2", "수량 2개"
_EXPLICIT_QTY_RE = re.compile(
    r"(?:[\s,/|-]*[\[(]?\s*수량\s*[:：]?\s*(\d{1,3})\s*(?:개|팩|봉|병|캔|박스|세트|묶음|판|망|송이|통|모|단)?\s*[\])]?[\s,/|-]*)"
)
# Delimited trailing quantity: "/ 2개", ", 2개", "- 2"
_DELIMITED_QTY_RE = re.compile(
    r"(?:[\s]*[/,|-][\s]*)(\d{1,3})\s*(?:개|팩|봉|병|캔|박스|세트|묶음|판|망|송이|통|모|단)?\s*$"
)
# Un-delimited trailing order quantity: " 2개", " 1판", " 2박스", " 2세트", " 2묶음"
# Must be preceded by whitespace (so "*12개" is NOT matched) and not followed by "입".
_TRAILING_ORDER_QTY_RE = re.compile(
    r"(?<=\s)(\d{1,3})\s*(개|판|박스|세트|묶음)(?!입)\s*$"
)

# Unit normalization & base conversion tables
_UNIT_CANONICAL: dict[str, str] = {
    "kg": "kg",
    "킬로": "kg",
    "킬로그램": "kg",
    "g": "g",
    "그램": "g",
    "근": "근",
    "l": "L",
    "리터": "L",
    "ml": "ml",
    "cc": "ml",
    "매": "매",
    "장": "장",
    "롤": "롤",
    "구": "구",
    "알": "알",
    "개": "개",
    "입": "입",
    "개입": "입",
    "봉": "봉",
    "팩": "팩",
    "병": "병",
    "캔": "캔",
    "포": "포",
    "통": "통",
    "줄": "줄",
    "망": "망",
    "단": "단",
    "송이": "송이",
    "모": "모",
    "판": "판",
    "박스": "박스",
    "box": "박스",
    "세트": "세트",
    "set": "세트",
    "묶음": "묶음",
    "정": "정",
    "캡슐": "캡슐",
    "스틱": "스틱",
    "p": "개",
    "ea": "개",
    "t": "개",
}

_BASE_UNIT_CONVERSION: dict[str, tuple[str, float]] = {
    "g": ("g", 1.0),
    "kg": ("g", 1000.0),
    "근": ("g", 600.0),
    "ml": ("ml", 1.0),
    "L": ("ml", 1000.0),
}

# Primary spec units (weight/volume/count-size units, ordered longest first)
_PRIMARY_UNITS = (
    r"킬로그램|킬로|그램|리터|캡슐|스틱|송이|묶음|세트|박스|개입|kg|ml|cc|ea|box|set|"
    r"g|l|근|매|장|롤|구|알|입|봉|팩|병|캔|포|통|줄|망|단|모|판|정|p|t"
)
_PACK_UNITS = r"(?:개입|병입|캔입|봉입|팩입|매입|롤입|입|개|봉|팩|병|캔|매|롤|포|줄|구|통|판|박스|세트|묶음|p|ea)"

# Multipliers that follow a primary spec:
# - "*20", "*20입", " x 24캔", "*6입*2팩"
# - "(20입)", "(2개)"
# - "/6병"
# - " 5봉", " 20입" (space-separated inner pack count)
_MULT_CHAIN_RE = re.compile(
    rf"^(?:"
    rf"\s*[*xX]\s*(?P<m1>\d{{1,4}})\s*{_PACK_UNITS}?"
    rf"|\s*/\s*(?P<m2>\d{{1,4}})\s*{_PACK_UNITS}"
    rf"|\s*\(\s*(?P<m3>\d{{1,4}})\s*{_PACK_UNITS}\s*\)"
    rf"|\s+(?P<m4>\d{{1,4}})\s*(?:개입|병입|캔입|봉입|팩입|매입|롤입|입|봉|팩|병|캔|포|줄|통)"
    rf")",
    re.IGNORECASE,
)

# Primary spec token: e.g. "500ml", "0.65kg", "1.5L", "30롤", "100매", "30구", "1송이"
# Negative lookbehind avoids matching inside alphanumeric identifiers; negative lookahead avoids
# stealing "3분", "2%", "3겹", "1등급", "6년근" (since 분/%/겹/등급/년근 are not in _PRIMARY_UNITS
# and we require boundary after unit).
_PRIMARY_SPEC_RE = re.compile(
    rf"(?<![A-Za-z0-9가-힣.])(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>{_PRIMARY_UNITS})(?![A-Za-z0-9가-힣])",
    re.IGNORECASE,
)


def _parse_int(num_str: str) -> int:
    return int(num_str.replace(",", "").replace("원", "").strip())


def _clean_tail_delims(text: str) -> str:
    text = re.sub(r"[\s,/|\-]+$", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def extract_price_and_qty(text: str) -> PriceQtyInfo:
    """Extract unit price, order quantity, and total price from an item line."""
    norm = normalize_text(text)
    if not norm:
        return PriceQtyInfo(None, 1, None, "")

    # 1. Tabular POS 3-column: "<unit_price> <qty> <total_price>"
    m3 = _TABULAR_3COL_RE.search(norm)
    if m3:
        u_price = _parse_int(m3.group(1))
        qty = _parse_int(m3.group(2))
        t_price = _parse_int(m3.group(3))
        if qty >= 1 and (u_price * qty == t_price or (u_price >= 100 and t_price >= 100)):
            rem = _clean_tail_delims(norm[: m3.start()])
            return PriceQtyInfo(u_price, qty, t_price, rem)

    # 2. Tabular 2-column: "<qty> <total_price>"
    m2 = _TABULAR_2COL_RE.search(norm)
    if m2:
        qty = _parse_int(m2.group(1))
        t_price = _parse_int(m2.group(2))
        prefix = norm[: m2.start()]
        # Avoid catching bare number that is part of a product name unless price has comma/원
        if qty >= 1 and t_price >= 100 and not prefix.rstrip().endswith(("*", "x", "X", "+")):
            u_price = t_price // qty if t_price % qty == 0 else None
            return PriceQtyInfo(u_price, qty, t_price, _clean_tail_delims(prefix))

    work = norm
    total_price: Optional[int] = None
    quantity = 1
    qty_found = False

    # 3. Trailing price
    m_price = _TRAILING_PRICE_RE.search(work)
    if m_price:
        price_str = m_price.group(1) or m_price.group(2) or m_price.group(3)
        total_price = _parse_int(price_str)
        work = _clean_tail_delims(work[: m_price.start()])

    # 4. Explicit "수량: N" anywhere
    m_exp = _EXPLICIT_QTY_RE.search(work)
    if m_exp:
        quantity = max(1, int(m_exp.group(1)))
        qty_found = True
        left = work[: m_exp.start()].rstrip(" ,/-")
        right = work[m_exp.end() :].lstrip(" ,/-")
        work = f"{left} {right}".strip() if (left and right) else (left or right)

    # 5. Delimited trailing quantity: "/ 2개", ", 2개", "- 2개"
    if not qty_found:
        m_del = _DELIMITED_QTY_RE.search(work)
        if m_del:
            quantity = max(1, int(m_del.group(1)))
            qty_found = True
            work = _clean_tail_delims(work[: m_del.start()])

    # 6. Un-delimited trailing order quantity: " 2개", " 1판" (when another spec precedes)
    if not qty_found:
        m_ord = _TRAILING_ORDER_QTY_RE.search(work)
        if m_ord:
            unit = m_ord.group(2)
            prefix = work[: m_ord.start()].strip()
            has_prior_spec = _PRIMARY_SPEC_RE.search(prefix) is not None
            if unit == "개" or has_prior_spec:
                quantity = max(1, int(m_ord.group(1)))
                qty_found = True
                work = _clean_tail_delims(prefix)

    unit_price: Optional[int] = None
    if total_price is not None and quantity >= 1 and total_price % quantity == 0:
        unit_price = total_price // quantity

    return PriceQtyInfo(
        unit_price=unit_price,
        quantity=quantity,
        total_price=total_price,
        remaining=work.strip(),
    )


def _extract_mult(m: re.Match[str]) -> int:
    mult_str = m.group("m1") or m.group("m2") or m.group("m3") or m.group("m4")
    return int(mult_str)


def extract_spec(text: str) -> tuple[Optional[SpecInfo], str]:
    """Extract unit spec, pack multiplier(s), and normalized base amount (g/ml)."""
    norm = normalize_text(text)
    if not norm:
        return None, ""

    # Prefer the rightmost primary spec match, or one that has a multiplier chain
    matches = list(_PRIMARY_SPEC_RE.finditer(norm))
    if not matches:
        return None, norm

    # Evaluate matches from left to right; prefer weight/volume units or ones with multipliers
    candidates: list[tuple[int, re.Match[str], int, int, int]] = []
    for m in matches:
        raw_unit = m.group("unit")
        canon = _UNIT_CANONICAL.get(raw_unit.lower(), raw_unit)
        pack_count = 1
        start_pos = m.start()
        end_pos = m.end()
        wrapped_in_paren = start_pos > 0 and norm[start_pos - 1] == "("
        closed_outer_paren = False
        while True:
            tail = norm[end_pos:]
            if wrapped_in_paren and not closed_outer_paren and tail.startswith(")"):
                mm_after_paren = _MULT_CHAIN_RE.match(tail[1:])
                if mm_after_paren:
                    pack_count *= _extract_mult(mm_after_paren)
                    end_pos += 1 + mm_after_paren.end()
                    closed_outer_paren = True
                    continue
            mm = _MULT_CHAIN_RE.match(tail)
            if not mm:
                break
            pack_count *= _extract_mult(mm)
            end_pos += mm.end()

        if wrapped_in_paren and closed_outer_paren:
            start_pos -= 1

        score = 0
        if canon in _BASE_UNIT_CONVERSION:
            score += 4
        if pack_count > 1:
            score += 3
        candidates.append((score, m, start_pos, pack_count, end_pos))

    # Highest score wins; on tie, prefer rightmost spec
    candidates.sort(key=lambda c: (c[0], c[1].start()))
    _, m_win, start_pos, pack_count, end_pos = candidates[-1]

    unit_value = float(m_win.group("val"))
    raw_unit = m_win.group("unit")
    canon_unit = _UNIT_CANONICAL.get(raw_unit.lower(), raw_unit)
    raw_spec = norm[start_pos:end_pos].strip()

    base_unit: Optional[str] = None
    unit_base_amount: Optional[float] = None
    if canon_unit in _BASE_UNIT_CONVERSION:
        base_unit, mult = _BASE_UNIT_CONVERSION[canon_unit]
        unit_base_amount = round(unit_value * mult, 4)

    spec = SpecInfo(
        unit_value=unit_value,
        unit=canon_unit,
        pack_count=pack_count,
        raw_spec=raw_spec,
        base_unit=base_unit,
        unit_base_amount=unit_base_amount,
    )

    left = norm[:start_pos].rstrip()
    right = norm[end_pos:].lstrip()
    # Handle enclosing parens if the whole spec was inside "(500ml*20)"
    if left.endswith("(") and right.startswith(")"):
        left = left[:-1].rstrip()
        right = right[1:].lstrip()

    remaining = re.sub(r"\s{2,}", " ", f"{left} {right}").strip()
    remaining = _clean_tail_delims(remaining)
    return spec, remaining
