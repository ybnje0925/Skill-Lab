"""Core parser for Korean mart receipts and online grocery order histories."""

from __future__ import annotations

import re
from typing import Iterable

from .classifier import classify_non_food
from .models import (
    ParsedItem,
    ParseResult,
    ParseSummary,
    PromotionInfo,
    SkippedLine,
    SpecInfo,
)
from .patterns import (
    BARCODE_TOKEN_RE,
    CHAR_TRANSLATION,
    COLUMN_HEADER_RE,
    DATE_ONLY_LINE_RE,
    DISCOUNT_SUBLINE_RE,
    EXPLICIT_QTY_LABEL_RE,
    FREEBIE_PROMO_RE,
    GRADE_PLUS_RE,
    KOREAN_PLUS_PROMO_RE,
    LEADING_INDEX_RE,
    METADATA_LINE_RE,
    N_PLUS_M_RE,
    NOISE_TAG_RE,
    ONLINE_CONTINUATION_RE,
    POS_CONTINUATION_RE,
    SEGMENT_PRICE_ONLY_RE,
    SEGMENT_QTY_ONLY_RE,
    SEPARATOR_LINE_RE,
    SPEC_COUNT_BONUS_RE,
    SPEC_COUNT_ONLY_RE,
    SPEC_COUNT_X_PACK_RE,
    SPEC_MEASURE_BONUS_RE,
    SPEC_MEASURE_ONLY_RE,
    SPEC_MEASURE_SPACE_PACK_RE,
    SPEC_MEASURE_X_PACK_EXPLICIT_RE,
    STATUS_ONLY_RE,
    STORE_HEADER_RE,
    TAX_EXEMPT_PREFIX_RE,
    TAX_EXEMPT_SUFFIX_RE,
    TRAILING_COMMA_PRICE_RE,
    TRAILING_ORDER_QTY_RE,
    TRAILING_POS_2COL_RE,
    TRAILING_POS_3COL_RE,
    UNIT_CONVERSION,
    WON_PRICE_RE,
)


def _normalize_text(text: str) -> str:
    text = text.translate(CHAR_TRANSLATION)
    return text.strip()


def _parse_int(num_str: str) -> int:
    return int(num_str.replace(",", "").strip())


def _parse_number(num_str: str) -> int | float:
    cleaned = num_str.replace(",", "").strip()
    if "." in cleaned:
        val = float(cleaned)
        return int(val) if val.is_integer() else val
    return int(cleaned)


def _convert_to_base(value: float, unit: str) -> tuple[str, str | None, float | None]:
    """Normalize a unit string and convert value into canonical base amount."""
    key = unit.strip().lower()
    if key in UNIT_CONVERSION:
        norm_unit, base_unit, factor = UNIT_CONVERSION[key]
        return norm_unit, base_unit, round(value * factor, 6)
    return unit.strip(), None, None


def _is_plausible_pos_3col(unit_price: int, qty: int | float, total_price: int) -> bool:
    """Verify whether trailing 3 numbers represent (unit_price, qty, total_price)."""
    if unit_price < 10 or total_price < 10 or qty <= 0 or qty > 500:
        return False
    expected = unit_price * qty
    # Exact match or close match (handles scale rounding or partial item discount)
    if abs(expected - total_price) <= max(50, expected * 0.05):
        return True
    # Also accept when total_price is a multiple/divisor if unit_price is per-100g
    if isinstance(qty, float) and abs(unit_price * qty * 10 - total_price) <= 100:
        return True
    return False


def _extract_promotion(text: str) -> tuple[PromotionInfo | None, str]:
    """Extract 1+1 / N+M / freebie promotion markers without touching grades or specs."""
    working = text

    # Temporarily mask protected expressions like "1+등급", "1++등급"
    protected: list[tuple[str, str]] = []

    def _mask(match: re.Match[str]) -> str:
        token = f"__PROTECTED_{len(protected)}__"
        protected.append((token, match.group(0)))
        return token

    working = GRADE_PLUS_RE.sub(_mask, working)

    # 1. N+M numeric pattern (1+1, 2+1, 3+1, 교차1+1)
    m = N_PLUS_M_RE.search(working)
    if m:
        buy = int(m.group("buy"))
        free = int(m.group("free"))
        cross = bool(m.group("cross"))
        label = f"{'교차 ' if cross else ''}{buy}+{free}"
        working = working[: m.start()] + " " + working[m.end() :]
        promo = PromotionInfo(
            kind="n_plus_m",
            label=label,
            buy_count=buy,
            free_count=free,
            cross_mix=cross,
        )
        for token, orig in protected:
            working = working.replace(token, orig)
        return promo, working

    # 2. Korean word form (원플러스원, 투플러스원, 쓰리플러스원)
    km = KOREAN_PLUS_PROMO_RE.search(working)
    if km:
        word = re.sub(r"\s+", "", km.group("word"))
        buy_map = {"원플러스원": 1, "투플러스원": 2, "쓰리플러스원": 3}
        buy = buy_map[word]
        working = working[: km.start()] + " " + working[km.end() :]
        promo = PromotionInfo(
            kind="n_plus_m",
            label=f"{buy}+1",
            buy_count=buy,
            free_count=1,
        )
        for token, orig in protected:
            working = working.replace(token, orig)
        return promo, working

    # 3. Freebie / gift tag (증정, 추가증정, 사은품, 덤)
    fm = FREEBIE_PROMO_RE.search(working)
    if fm:
        raw_label = fm.group(0).strip("[]() ")
        cross = "교차" in raw_label
        working = working[: fm.start()] + " " + working[fm.end() :]
        promo = PromotionInfo(
            kind="freebie",
            label=raw_label,
            buy_count=None,
            free_count=1,
            cross_mix=cross,
        )
        for token, orig in protected:
            working = working.replace(token, orig)
        return promo, working

    for token, orig in protected:
        working = working.replace(token, orig)
    return None, working


def _build_spec_info(
    raw: str,
    unit_value: float,
    unit: str,
    pack_count: int = 1,
    pack_unit: str | None = None,
    bonus_value: float | None = None,
    bonus_unit: str | None = None,
) -> SpecInfo:
    norm_unit, base_unit, single_base = _convert_to_base(unit_value, unit)
    norm_pack_unit: str | None = None
    if pack_unit:
        norm_pack_unit, _, _ = _convert_to_base(1.0, pack_unit)

    per_item_base: float | None = None
    if single_base is not None:
        per_item_base = round(single_base * pack_count, 6)

    norm_bonus_unit: str | None = None
    if bonus_value is not None and bonus_unit:
        norm_bonus_unit, bonus_base_unit, bonus_base = _convert_to_base(bonus_value, bonus_unit)
        if bonus_base is not None and per_item_base is not None:
            if bonus_base_unit == base_unit:
                per_item_base = round(per_item_base + bonus_base, 6)
            elif bonus_base_unit == "ea" and single_base is not None:
                # e.g. 120g*5봉+1봉 -> add 1 * 120g
                per_item_base = round(per_item_base + single_base * bonus_value, 6)

    return SpecInfo(
        raw=raw.strip(),
        unit_value=unit_value,
        unit=norm_unit,
        pack_count=pack_count,
        pack_unit=norm_pack_unit,
        bonus_value=bonus_value,
        bonus_unit=norm_bonus_unit,
        base_unit=base_unit,
        per_item_base_amount=per_item_base,
        total_base_amount=per_item_base,
    )


def _extract_spec(text: str) -> tuple[SpecInfo | None, str]:
    """Extract product spec (규격×입수) from item text."""
    # 1. Measure + explicit multiplier (`*`, `x`, `(`), e.g. 210g*6입, 500ml x 24캔, 27m*30롤, 120g(5입)
    m = SPEC_MEASURE_X_PACK_EXPLICIT_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
            pack_count=int(m.group("pack")),
            pack_unit=m.group("pack_unit"),
            bonus_value=float(m.group("bval")) if m.group("bval") else None,
            bonus_unit=m.group("bunit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 2. Measure + bonus measure (e.g., 1L+200ml, 500ml+500ml)
    m = SPEC_MEASURE_BONUS_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
            pack_count=1,
            bonus_value=float(m.group("bval")),
            bonus_unit=m.group("bunit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 3. Measure + whitespace + pack count with unit (e.g., 100g 10팩, 27m 30롤, 20L 10매, 1000ml 2개입)
    m = SPEC_MEASURE_SPACE_PACK_RE.search(text)
    if m:
        val = float(m.group("val"))
        unit = m.group("unit")
        pack = int(m.group("pack"))
        pack_unit = m.group("pack_unit")
        bval = float(m.group("bval")) if m.group("bval") else None
        bunit = m.group("bunit")
        trailing_after = text[m.end() :].strip()
        ambiguous_order_units = {"개", "팩", "박스", "box", "세트", "묶음", "통", "판", "망"}
        if (
            not trailing_after
            and pack_unit is not None
            and pack_unit.lower() in ambiguous_order_units
            and pack <= 5
        ):
            # Treat only the measure part as spec; leave trailing `1팩`/`2개` for order quantity
            measure_end = m.end("unit")
            spec = _build_spec_info(
                raw=text[m.start() : measure_end],
                unit_value=val,
                unit=unit,
            )
            remaining = text[: m.start()] + " " + text[measure_end:]
            return spec, remaining

        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=val,
            unit=unit,
            pack_count=pack,
            pack_unit=pack_unit,
            bonus_value=bval,
            bonus_unit=bunit,
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 3. Count x pack (e.g., 70매*10팩, 30구*2판, 20티백 x 3박스)
    m = SPEC_COUNT_X_PACK_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
            pack_count=int(m.group("pack")),
            pack_unit=m.group("pack_unit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 4. Count + bonus count (e.g., 80매+20매, 30매+10매)
    m = SPEC_COUNT_BONUS_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
            pack_count=1,
            bonus_value=float(m.group("bval")),
            bonus_unit=m.group("bunit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 5. Standalone measure (e.g., 1.05kg, 500ml, 300g, 20L)
    m = SPEC_MEASURE_ONLY_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    # 6. Standalone count spec (e.g., 30구, 30롤, 100매, 12입, 5개입)
    m = SPEC_COUNT_ONLY_RE.search(text)
    if m:
        spec = _build_spec_info(
            raw=m.group(0),
            unit_value=float(m.group("val")),
            unit=m.group("unit"),
        )
        remaining = text[: m.start()] + " " + text[m.end() :]
        return spec, remaining

    return None, text


def _apply_promo_quantities(item: ParsedItem) -> None:
    """Recompute paid/free/received quantities and total spec base amount."""
    qty = item.quantity
    promo = item.promotion

    if promo is not None and promo.kind == "n_plus_m" and promo.buy_count and promo.free_count:
        buy = promo.buy_count
        free = promo.free_count
        bundle = buy + free
        if promo.discount_applied:
            # POS receipt already counted all scanned units in `quantity`,
            # and subtracted free units via a negative discount sub-line.
            if isinstance(qty, int) and qty >= bundle:
                sets = qty // bundle
                item.free_quantity = sets * free
                item.paid_quantity = qty - item.free_quantity
                item.received_quantity = qty
            else:
                item.paid_quantity = qty
                item.free_quantity = 0
                item.received_quantity = qty
        else:
            # Online listing or single-line order where `quantity` is paid units/sets
            if isinstance(qty, int) and qty >= buy:
                sets = qty // buy
                item.free_quantity = sets * free
                item.paid_quantity = qty
                item.received_quantity = qty + item.free_quantity
            else:
                item.paid_quantity = qty
                item.free_quantity = 0
                item.received_quantity = qty
    else:
        item.paid_quantity = qty
        item.free_quantity = 0
        item.received_quantity = qty

    # Update net_price
    if item.total_price is not None:
        item.net_price = max(0, item.total_price - item.discount_amount)
    elif item.unit_price is not None:
        gross = int(round(item.unit_price * item.quantity))
        item.total_price = gross
        item.net_price = max(0, gross - item.discount_amount)

    # Update spec total base amount using received_quantity
    if item.spec and item.spec.per_item_base_amount is not None:
        item.spec.total_base_amount = round(
            item.spec.per_item_base_amount * item.received_quantity, 6
        )


def _clean_item_name(text: str, fallback: str) -> tuple[str, list[str]]:
    """Strip noise tags and dangling punctuation from item name."""
    tags: list[str] = []

    def _collect_tag(match: re.Match[str]) -> str:
        tag = match.group("tag").strip()
        if tag not in tags:
            tags.append(tag)
        return " "

    cleaned = NOISE_TAG_RE.sub(_collect_tag, text)
    # Remove empty brackets/parentheses left behind after spec/promo stripping
    cleaned = re.sub(r"[\[(]\s*[\])]", " ", cleaned)
    # Remove stray delimiter tokens at start/end
    cleaned = re.sub(r"^[\s,/|·\-:*x]+|[\s,/|·\-:*x]+$", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()

    if not cleaned:
        cleaned = re.sub(r"\s{2,}", " ", fallback).strip()
    return cleaned, tags


def _extract_prices_and_qty(
    text: str,
) -> tuple[str, int | None, int | float | None, int | None, bool]:
    """Extract (remaining_text, unit_price, quantity, total_price, tax_exempt_suffix)."""
    working = text.strip()
    unit_price: int | None = None
    quantity: int | float | None = None
    total_price: int | None = None
    tax_exempt = False

    # 1. POS 3-column trailing format: `<unit_price> <qty> <total_price>`
    m3 = TRAILING_POS_3COL_RE.search(working)
    if m3:
        up = _parse_int(m3.group("unit_price"))
        qty = _parse_number(m3.group("qty"))
        tp = _parse_int(m3.group("total_price"))
        if _is_plausible_pos_3col(up, qty, tp):
            unit_price = up
            quantity = qty
            total_price = tp
            if m3.group("tax") in ("면", "*"):
                tax_exempt = True
            working = working[: m3.start()].strip()
            return working, unit_price, quantity, total_price, tax_exempt

    # 2. POS 2-column trailing format (multi-space/tab separated): `<qty> <total_price>`
    m2 = TRAILING_POS_2COL_RE.search(working)
    if m2:
        qty = _parse_number(m2.group("qty"))
        tp = _parse_int(m2.group("total_price"))
        if 1 <= qty <= 200 and tp >= 100:
            quantity = qty
            total_price = tp
            if qty == 1:
                unit_price = tp
            if m2.group("tax") in ("면", "*"):
                tax_exempt = True
            working = working[: m2.start()].strip()
            return working, unit_price, quantity, total_price, tax_exempt

    # 3. Online order delimiter-separated segments (e.g. `상품명, 1개, 7,890원` or `상품명 / 2개 / 8,900원`)
    if re.search(r"[/|·]|,(?!\d{3}(?!\d))", working):
        # Split on comma/slash/pipe/middle-dot while respecting commas inside numbers (`7,890`)
        segments = re.split(r"\s*(?:[/|·]|,(?!\d{3}(?!\d)))\s*", working)
        if len(segments) > 1:
            kept: list[str] = []
            # Scan from right to left for trailing price / qty / status segments
            idx = len(segments) - 1
            while idx >= 1:
                seg = segments[idx].strip()
                if not seg:
                    idx -= 1
                    continue
                if STATUS_ONLY_RE.match(seg):
                    idx -= 1
                    continue
                mp = SEGMENT_PRICE_ONLY_RE.match(seg)
                if mp and total_price is None and ("원" in seg or "," in seg or "₩" in seg):
                    total_price = _parse_int(mp.group("price"))
                    idx -= 1
                    continue
                mq = SEGMENT_QTY_ONLY_RE.match(seg)
                if mq and quantity is None:
                    q_str = mq.group("qty") or mq.group("xqty")
                    quantity = int(q_str)
                    idx -= 1
                    continue
                mlq = EXPLICIT_QTY_LABEL_RE.fullmatch(seg)
                if mlq and quantity is None:
                    quantity = int(mlq.group("qty"))
                    idx -= 1
                    continue
                # Stop peeling when hitting a content segment
                break
            kept = segments[: idx + 1]
            working = " ".join(s.strip() for s in kept if s.strip())

    # 4. Explicit `수량 N` anywhere in the remaining string
    if quantity is None:
        mlq = EXPLICIT_QTY_LABEL_RE.search(working)
        if mlq:
            quantity = int(mlq.group("qty"))
            working = (working[: mlq.start()] + " " + working[mlq.end() :]).strip()

    # 5. Won price (`7,980원` or `₩7,980`)
    if total_price is None:
        won_matches = list(WON_PRICE_RE.finditer(working))
        if won_matches:
            last_m = won_matches[-1]
            price_str = last_m.group("price") or last_m.group("won_price")
            total_price = _parse_int(price_str)
            working = (working[: last_m.start()] + " " + working[last_m.end() :]).strip()
            # If there was another won price earlier, it may be unit_price
            if len(won_matches) >= 2:
                prev_m = won_matches[-2]
                prev_str = prev_m.group("price") or prev_m.group("won_price")
                unit_price = _parse_int(prev_str)
                working = (working[: prev_m.start()] + " " + working[prev_m.end() :]).strip()

    # 6. Trailing comma-formatted bare price (`서울우유 1L 2,980`)
    if total_price is None:
        mc = TRAILING_COMMA_PRICE_RE.search(working)
        if mc:
            total_price = _parse_int(mc.group("price"))
            if mc.group("tax") in ("면", "*"):
                tax_exempt = True
            working = working[: mc.start()].strip()

    # 7. Check for trailing bare quantity after price was stripped (e.g. "햇반 210g*6입 2")
    if quantity is None and total_price is not None:
        m_qty = TRAILING_ORDER_QTY_RE.search(working)
        if m_qty:
            # Make sure we don't strip a count-only spec like "대란 30구" or "휴지 30롤"
            q_val_str = m_qty.group("label_qty") or m_qty.group("x_qty") or m_qty.group("unit_qty")
            q_unit = (m_qty.group("unit") or "").lower()
            if q_val_str:
                q_val = int(q_val_str)
                # Only peel trailing `<N><unit>` here if it's clearly an order quantity
                # (either explicit label/x, or preceded by an existing measure/count spec,
                # or unit is 개/박스/세트/묶음)
                before_text = working[: m_qty.start()]
                has_prior_spec = bool(
                    SPEC_MEASURE_ONLY_RE.search(before_text)
                    or SPEC_COUNT_ONLY_RE.search(before_text)
                )
                if (
                    m_qty.group("label_qty")
                    or m_qty.group("x_qty")
                    or has_prior_spec
                    or q_unit in {"개", "박스", "box", "세트", "묶음"}
                ):
                    if 1 <= q_val <= 200:
                        quantity = q_val
                        working = before_text.strip()

    if total_price is not None and unit_price is None and quantity is not None and quantity > 0:
        if isinstance(quantity, int) and total_price % quantity == 0:
            unit_price = total_price // quantity

    return working, unit_price, quantity, total_price, tax_exempt


def _classify_non_item_line(line: str) -> str | None:
    """Return skip reason if the line is metadata/header/footer, else None."""
    if not line:
        return "blank"
    if SEPARATOR_LINE_RE.match(line):
        return "separator"
    if DATE_ONLY_LINE_RE.match(line):
        return "date"
    if COLUMN_HEADER_RE.match(line):
        return "column_header"
    if STATUS_ONLY_RE.match(line):
        return "status"
    if STORE_HEADER_RE.match(line):
        return "store_header"
    if METADATA_LINE_RE.match(line):
        return "metadata"
    return None


def parse_line(
    line: str,
    *,
    line_number: int = 1,
    extra_non_food_keywords: Iterable[str] | None = None,
    extra_food_keywords: Iterable[str] | None = None,
) -> ParsedItem | None:
    """Parse a single Korean mart receipt or order item line.

    Returns None if the line is blank or recognized as non-item metadata.
    """
    raw = line.rstrip("\r\n")
    norm = _normalize_text(raw)
    if _classify_non_item_line(norm) is not None:
        return None
    if DISCOUNT_SUBLINE_RE.match(norm):
        return None

    working = norm
    tax_exempt = False

    # 1. Strip leading index (`001 `, `1. `) and tax-exempt marker (`*`, `면 `)
    working = LEADING_INDEX_RE.sub("", working, count=1).strip()
    if TAX_EXEMPT_PREFIX_RE.match(working):
        tax_exempt = True
        working = TAX_EXEMPT_PREFIX_RE.sub("", working, count=1).strip()
    if TAX_EXEMPT_SUFFIX_RE.search(working):
        tax_exempt = True
        working = TAX_EXEMPT_SUFFIX_RE.sub("", working, count=1).strip()

    # 2. Extract barcode if present
    barcode: str | None = None
    bm = BARCODE_TOKEN_RE.search(working)
    if bm:
        barcode = bm.group(1)
        working = (working[: bm.start()] + " " + working[bm.end() :]).strip()

    # 3. Extract prices and order quantity
    working, unit_price, parsed_qty, total_price, suffix_tax = _extract_prices_and_qty(working)
    tax_exempt = tax_exempt or suffix_tax

    # 4. Extract promotions (`1+1`, `2+1`, `원플러스원`, `증정`)
    promotion, working = _extract_promotion(working)

    # 5. Extract spec (`규격×입수`, e.g., `210g*6입`, `27m*30롤`, `30구`, `1L+200ml`)
    spec, working = _extract_spec(working)

    # 6. Check if a trailing order quantity remains after spec removal (e.g. `삼겹살 600g 2팩`)
    if parsed_qty is None:
        m_qty = TRAILING_ORDER_QTY_RE.search(working)
        if m_qty:
            q_val_str = m_qty.group("label_qty") or m_qty.group("x_qty") or m_qty.group("unit_qty")
            q_unit = (m_qty.group("unit") or "").lower()
            if q_val_str:
                q_val = int(q_val_str)
                if 1 <= q_val <= 200 and (
                    m_qty.group("label_qty")
                    or m_qty.group("x_qty")
                    or spec is not None
                    or q_unit in {"개", "박스", "box", "세트", "묶음"}
                ):
                    parsed_qty = q_val
                    working = working[: m_qty.start()].strip()

    quantity: int | float = parsed_qty if parsed_qty is not None else 1

    # Re-infer unit_price if total_price is known and quantity was found in step 6
    if total_price is not None and unit_price is None and isinstance(quantity, int) and quantity > 0:
        if total_price % quantity == 0:
            unit_price = total_price // quantity

    # 7. Clean item name and collect bracketed delivery/marketing tags
    name, tags = _clean_item_name(working, fallback=norm)

    # 8. Classify food vs non-food
    classification = classify_non_food(
        name,
        raw_text=norm,
        extra_non_food_keywords=extra_non_food_keywords,
        extra_food_keywords=extra_food_keywords,
    )

    item = ParsedItem(
        raw_line=raw,
        name=name,
        quantity=quantity,
        spec=spec,
        promotion=promotion,
        is_non_food=classification.is_non_food,
        category=classification.category,
        non_food_category=classification.non_food_category,
        non_food_reason=classification.matched_keyword,
        unit_price=unit_price,
        total_price=total_price,
        discount_amount=0,
        net_price=total_price,
        tax_exempt=tax_exempt,
        barcode=barcode,
        tags=tags,
        line_numbers=[line_number],
    )
    _apply_promo_quantities(item)
    return item


def _try_merge_discount_line(norm: str, raw: str, line_number: int, prev: ParsedItem) -> bool:
    """Attach a discount/promo sub-line (e.g. `└ 1+1 행사할인 -2,480`) to prev item."""
    m = DISCOUNT_SUBLINE_RE.match(norm)
    if not m:
        return False

    discount_val = abs(_parse_int(m.group(1)))
    prev.discount_amount += discount_val
    prev.line_numbers.append(line_number)

    # Enrich promo metadata if the discount sub-line reveals 1+1 / 2+1 / 증정
    sub_promo, _ = _extract_promotion(norm)
    if sub_promo is not None:
        if prev.promotion is None:
            prev.promotion = sub_promo
        prev.promotion.discount_applied = True
    elif prev.promotion is not None and discount_val > 0:
        prev.promotion.discount_applied = True

    _apply_promo_quantities(prev)
    return True


def _try_merge_continuation_line(norm: str, line_number: int, prev: ParsedItem) -> bool:
    """Merge a price/quantity continuation line (POS 2-line or online 2-line format)."""
    # Only merge if the previous item doesn't already have a total_price
    if prev.total_price is not None:
        return False

    # Case A: POS continuation (`8801115114154  5,980  1  5,980` or `5,980  2  11,960`)
    mp = POS_CONTINUATION_RE.match(norm)
    if mp:
        up = _parse_int(mp.group("col1"))
        qty = _parse_number(mp.group("col2"))
        tp = _parse_int(mp.group("col3"))
        if _is_plausible_pos_3col(up, qty, tp):
            if mp.group("barcode") and not prev.barcode:
                prev.barcode = mp.group("barcode")
            prev.unit_price = up
            prev.quantity = qty
            prev.total_price = tp
            prev.line_numbers.append(line_number)
            _apply_promo_quantities(prev)
            return True

    # Case B: Online order continuation (`7,890원 · 1개` or `2개 / 15,800원` or `7,890원`)
    mo = ONLINE_CONTINUATION_RE.match(norm)
    if mo:
        price_str = mo.group("price1") or mo.group("price2") or mo.group("price3")
        qty_str = mo.group("qty1") or mo.group("qty2") or mo.group("qty3")
        if price_str:
            prev.total_price = _parse_int(price_str)
        if qty_str:
            prev.quantity = int(qty_str)
        if prev.total_price is not None and isinstance(prev.quantity, int) and prev.quantity > 0:
            if prev.total_price % prev.quantity == 0:
                prev.unit_price = prev.total_price // prev.quantity
        prev.line_numbers.append(line_number)
        _apply_promo_quantities(prev)
        return True

    return False


def _build_summary(items: list[ParsedItem]) -> ParseSummary:
    food_items = [i for i in items if not i.is_non_food]
    non_food_items = [i for i in items if i.is_non_food]
    promo_items = [i for i in items if i.has_promotion]
    opo_items = [i for i in items if i.is_one_plus_one]

    gross = sum(i.total_price or 0 for i in items)
    discount = sum(i.discount_amount for i in items)
    net = sum(i.net_price or 0 for i in items)
    food_net = sum(i.net_price or 0 for i in food_items)
    non_food_net = sum(i.net_price or 0 for i in non_food_items)

    return ParseSummary(
        total_items=len(items),
        food_items=len(food_items),
        non_food_items=len(non_food_items),
        promo_items=len(promo_items),
        one_plus_one_items=len(opo_items),
        total_gross_price=gross,
        total_discount=discount,
        total_net_price=net,
        food_net_price=food_net,
        non_food_net_price=non_food_net,
    )


def parse_receipt(
    text: str,
    *,
    extra_non_food_keywords: Iterable[str] | None = None,
    extra_food_keywords: Iterable[str] | None = None,
) -> ParseResult:
    """Parse a multi-line Korean mart receipt or online grocery order history string.

    Args:
        text: Raw multi-line string from a mart receipt (POS/OCR) or online order list.
        extra_non_food_keywords: Optional additional keywords treated as non-food.
        extra_food_keywords: Optional additional keywords treated as food overrides.

    Returns:
        ParseResult containing `items`, `skipped_lines`, and `summary`.
    """
    items: list[ParsedItem] = []
    skipped: list[SkippedLine] = []

    for idx, raw_line in enumerate(text.splitlines(), start=1):
        norm = _normalize_text(raw_line)

        # 1. Try attaching discount/promo sub-line to previous item
        if items and _try_merge_discount_line(norm, raw_line, idx, items[-1]):
            skipped.append(SkippedLine(idx, raw_line, "merged_discount"))
            continue

        # 2. Try merging price/qty continuation line into previous item
        if items and _try_merge_continuation_line(norm, idx, items[-1]):
            skipped.append(SkippedLine(idx, raw_line, "merged_continuation"))
            continue

        # 3. Skip blank / header / footer / summary metadata lines
        skip_reason = _classify_non_item_line(norm)
        if skip_reason is not None:
            skipped.append(SkippedLine(idx, raw_line, skip_reason))
            continue

        # 4. Skip orphan discount sub-lines with no preceding item
        if DISCOUNT_SUBLINE_RE.match(norm):
            skipped.append(SkippedLine(idx, raw_line, "orphan_discount"))
            continue

        # 5. Parse as product item
        parsed = parse_line(
            raw_line,
            line_number=idx,
            extra_non_food_keywords=extra_non_food_keywords,
            extra_food_keywords=extra_food_keywords,
        )
        if parsed is None:
            skipped.append(SkippedLine(idx, raw_line, "unparsed"))
            continue

        items.append(parsed)

    return ParseResult(
        items=items,
        skipped_lines=skipped,
        summary=_build_summary(items),
    )
