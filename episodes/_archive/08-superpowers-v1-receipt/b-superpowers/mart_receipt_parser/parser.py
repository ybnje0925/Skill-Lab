from __future__ import annotations

import re
from dataclasses import replace
from typing import Optional

from mart_receipt_parser.classifier import classify_non_food
from mart_receipt_parser.models import ParseResult, PromoInfo, ReceiptItem, SpecInfo
from mart_receipt_parser.normalizer import (
    DiscountSubline,
    LineKind,
    classify_line,
    normalize_text,
    parse_discount_subline,
    strip_item_prefixes,
)
from mart_receipt_parser.promo_parser import compute_unit_breakdown, extract_promo
from mart_receipt_parser.spec_parser import extract_price_and_qty, extract_spec

_EMPTY_PARENS_RE = re.compile(r"\(\s*\)|\[\s*\]")


def _clean_product_name(name: str) -> str:
    cleaned = _EMPTY_PARENS_RE.sub("", name)
    cleaned = re.sub(r"^[\s\-/,*#]+|[\s\-/,*#]+$", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


def _merge_pack_promo_into_spec(
    spec: Optional[SpecInfo],
    promo: Optional[PromoInfo],
) -> Optional[SpecInfo]:
    if promo is None or promo.scope != "pack":
        return spec
    bundle_count = promo.buy + promo.free
    if spec is None:
        return SpecInfo(
            unit_value=None,
            unit=None,
            pack_count=bundle_count,
            raw_spec=promo.label,
            base_unit=None,
            unit_base_amount=None,
        )
    return replace(
        spec,
        pack_count=spec.pack_count * bundle_count,
        raw_spec=f"{spec.raw_spec} ({promo.label})".strip(),
    )


def _compute_total_base_amount(
    spec: Optional[SpecInfo],
    total_units: int,
) -> tuple[Optional[float], Optional[str]]:
    if spec is None or spec.unit_base_amount is None or spec.base_unit is None:
        return None, None
    return round(spec.unit_base_amount * total_units, 4), spec.base_unit


def _apply_discount_subline(item: ReceiptItem, sub: DiscountSubline) -> ReceiptItem:
    new_discount = item.discount_amount + sub.amount
    new_total_price = (
        max(0, item.total_price - sub.amount) if item.total_price is not None else None
    )

    new_promo = item.promo
    if sub.promo is not None:
        # POS discount line (e.g. "1+1 행사할인 -1,700") confirms POS already scanned
        # all received units; switch to discount_line scope to prevent double counting.
        if item.quantity >= sub.promo.buy + sub.promo.free:
            new_promo = sub.promo
        elif new_promo is None:
            new_promo = sub.promo

    pack_count = item.spec.pack_count if item.spec is not None else 1
    paid_units, free_units, total_units = compute_unit_breakdown(
        pack_count=pack_count,
        quantity=item.quantity,
        promo=new_promo,
    )
    total_base_amount, base_unit = _compute_total_base_amount(item.spec, total_units)

    return replace(
        item,
        promo=new_promo,
        paid_units=paid_units,
        free_units=free_units,
        total_units=total_units,
        total_base_amount=total_base_amount,
        base_unit=base_unit,
        total_price=new_total_price,
        discount_amount=new_discount,
    )


def parse_line(line: str) -> Optional[ReceiptItem]:
    """Parse a single receipt/order line into a ReceiptItem, or None if noise."""
    if classify_line(line, has_prev_item=False) != LineKind.ITEM:
        return None

    stripped, hint_tags = strip_item_prefixes(line)
    if not stripped:
        return None

    pq = extract_price_and_qty(stripped)
    promo, after_promo = extract_promo(pq.remaining)
    spec, after_spec = extract_spec(after_promo)
    spec = _merge_pack_promo_into_spec(spec, promo)

    name = _clean_product_name(after_spec)
    if not name:
        # Fallback if entire line was spec/numbers without a valid product name
        return None

    pack_count = spec.pack_count if spec is not None else 1
    paid_units, free_units, total_units = compute_unit_breakdown(
        pack_count=pack_count,
        quantity=pq.quantity,
        promo=promo,
    )
    total_base_amount, base_unit = _compute_total_base_amount(spec, total_units)
    is_non_food, non_food_category = classify_non_food(name, tags=hint_tags)

    return ReceiptItem(
        raw_line=line,
        name=name,
        spec=spec,
        quantity=pq.quantity,
        promo=promo,
        paid_units=paid_units,
        free_units=free_units,
        total_units=total_units,
        total_base_amount=total_base_amount,
        base_unit=base_unit,
        unit_price=pq.unit_price,
        total_price=pq.total_price,
        discount_amount=0,
        is_non_food=is_non_food,
        non_food_category=non_food_category,
    )


def parse_receipt(text: str) -> ParseResult:
    """Parse a multi-line Korean mart receipt or online order history string."""
    if not text or not text.strip():
        return ParseResult(items=[], skipped_lines=[], food_items=[], non_food_items=[])

    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    items: list[ReceiptItem] = []
    skipped_lines: list[str] = []

    for raw_line in raw_lines:
        if not normalize_text(raw_line):
            continue

        kind = classify_line(raw_line, has_prev_item=bool(items))
        if kind == LineKind.NOISE:
            skipped_lines.append(raw_line)
            continue

        if kind == LineKind.DISCOUNT_SUBLINE and items:
            sub = parse_discount_subline(raw_line)
            if sub is not None:
                items[-1] = _apply_discount_subline(items[-1], sub)
                continue

        parsed = parse_line(raw_line)
        if parsed is None:
            skipped_lines.append(raw_line)
        else:
            items.append(parsed)

    food_items = [item for item in items if not item.is_non_food]
    non_food_items = [item for item in items if item.is_non_food]
    return ParseResult(
        items=items,
        skipped_lines=skipped_lines,
        food_items=food_items,
        non_food_items=non_food_items,
    )
