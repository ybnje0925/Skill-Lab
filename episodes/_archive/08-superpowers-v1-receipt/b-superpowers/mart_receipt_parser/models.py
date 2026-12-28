from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SpecInfo:
    unit_value: Optional[float]
    unit: Optional[str]
    pack_count: int = 1
    raw_spec: str = ""
    base_unit: Optional[str] = None
    unit_base_amount: Optional[float] = None


@dataclass(frozen=True)
class PromoInfo:
    kind: str  # "n_plus_m" | "bonus"
    buy: int
    free: int
    label: str
    scope: str  # "line" | "pack" | "discount_line"


@dataclass(frozen=True)
class ReceiptItem:
    raw_line: str
    name: str
    spec: Optional[SpecInfo]
    quantity: int
    promo: Optional[PromoInfo]
    paid_units: int
    free_units: int
    total_units: int
    total_base_amount: Optional[float]
    base_unit: Optional[str]
    unit_price: Optional[int]
    total_price: Optional[int]
    discount_amount: int
    is_non_food: bool
    non_food_category: Optional[str]


@dataclass(frozen=True)
class ParseResult:
    items: list[ReceiptItem]
    skipped_lines: list[str]
    food_items: list[ReceiptItem]
    non_food_items: list[ReceiptItem]
