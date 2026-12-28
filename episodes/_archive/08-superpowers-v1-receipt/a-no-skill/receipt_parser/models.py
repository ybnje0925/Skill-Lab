"""Data models for Korean mart receipt and order history parsing."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

CategoryType = Literal["food", "non_food"]
PromoKind = Literal["n_plus_m", "freebie", "discount"]


@dataclass(slots=True)
class SpecInfo:
    """Parsed product specification (규격) and internal pack multiplier (입수)."""

    raw: str
    unit_value: float | None = None
    unit: str | None = None
    pack_count: int = 1
    pack_unit: str | None = None
    bonus_value: float | None = None
    bonus_unit: str | None = None
    base_unit: str | None = None  # Canonical unit: "g", "ml", "cm", "ea"
    per_item_base_amount: float | None = None
    total_base_amount: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class PromotionInfo:
    """Parsed promotion metadata such as 1+1, 2+1, or freebie tags."""

    kind: PromoKind
    label: str
    buy_count: int | None = None
    free_count: int | None = None
    cross_mix: bool = False
    discount_applied: bool = False

    @property
    def is_one_plus_one(self) -> bool:
        return self.kind == "n_plus_m" and self.buy_count == 1 and self.free_count == 1

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["is_one_plus_one"] = self.is_one_plus_one
        return data


@dataclass(slots=True)
class NonFoodClassification:
    """Result of food vs non-food classification."""

    is_non_food: bool
    category: CategoryType
    non_food_category: str | None = None
    matched_keyword: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ParsedItem:
    """A single parsed product item from a mart receipt or online order."""

    raw_line: str
    name: str
    quantity: int | float = 1
    paid_quantity: int | float = 1
    free_quantity: int | float = 0
    received_quantity: int | float = 1
    spec: SpecInfo | None = None
    promotion: PromotionInfo | None = None
    is_non_food: bool = False
    category: CategoryType = "food"
    non_food_category: str | None = None
    non_food_reason: str | None = None
    unit_price: int | None = None
    total_price: int | None = None
    discount_amount: int = 0
    net_price: int | None = None
    tax_exempt: bool = False
    barcode: str | None = None
    tags: list[str] = field(default_factory=list)
    line_numbers: list[int] = field(default_factory=list)

    @property
    def is_one_plus_one(self) -> bool:
        return bool(self.promotion and self.promotion.is_one_plus_one)

    @property
    def has_promotion(self) -> bool:
        return self.promotion is not None

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw_line": self.raw_line,
            "name": self.name,
            "quantity": self.quantity,
            "paid_quantity": self.paid_quantity,
            "free_quantity": self.free_quantity,
            "received_quantity": self.received_quantity,
            "spec": self.spec.to_dict() if self.spec else None,
            "promotion": self.promotion.to_dict() if self.promotion else None,
            "is_one_plus_one": self.is_one_plus_one,
            "is_non_food": self.is_non_food,
            "category": self.category,
            "non_food_category": self.non_food_category,
            "non_food_reason": self.non_food_reason,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
            "discount_amount": self.discount_amount,
            "net_price": self.net_price,
            "tax_exempt": self.tax_exempt,
            "barcode": self.barcode,
            "tags": list(self.tags),
            "line_numbers": list(self.line_numbers),
        }


@dataclass(slots=True)
class SkippedLine:
    """A line skipped or merged during receipt parsing."""

    line_number: int
    raw_line: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ParseSummary:
    """Aggregate metrics for a parsed receipt or order list."""

    total_items: int
    food_items: int
    non_food_items: int
    promo_items: int
    one_plus_one_items: int
    total_gross_price: int
    total_discount: int
    total_net_price: int
    food_net_price: int
    non_food_net_price: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ParseResult:
    """Full result returned by parse_receipt()."""

    items: list[ParsedItem]
    skipped_lines: list[SkippedLine]
    summary: ParseSummary

    @property
    def food_items(self) -> list[ParsedItem]:
        return [item for item in self.items if not item.is_non_food]

    @property
    def non_food_items(self) -> list[ParsedItem]:
        return [item for item in self.items if item.is_non_food]

    @property
    def promo_items(self) -> list[ParsedItem]:
        return [item for item in self.items if item.has_promotion]

    @property
    def one_plus_one_items(self) -> list[ParsedItem]:
        return [item for item in self.items if item.is_one_plus_one]

    def to_dict(self) -> dict[str, Any]:
        return {
            "items": [item.to_dict() for item in self.items],
            "skipped_lines": [s.to_dict() for s in self.skipped_lines],
            "summary": self.summary.to_dict(),
        }
