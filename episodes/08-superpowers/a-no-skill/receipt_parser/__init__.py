"""Korean mart receipt and online order history parser.

Extracts item names (품목), specifications & quantities (규격×수량),
promotions (1+1 / 2+1 / 증정), and food vs non-food classification (비식품).
"""

from .classifier import classify_non_food
from .models import (
    NonFoodClassification,
    ParsedItem,
    ParseResult,
    ParseSummary,
    PromotionInfo,
    SkippedLine,
    SpecInfo,
)
from .parser import parse_line, parse_receipt

__all__ = [
    "NonFoodClassification",
    "ParsedItem",
    "ParseResult",
    "ParseSummary",
    "PromotionInfo",
    "SkippedLine",
    "SpecInfo",
    "classify_non_food",
    "parse_line",
    "parse_receipt",
]
