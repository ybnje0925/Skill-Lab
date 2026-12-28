# Korean Mart Receipt & Order History Parser Implementation Plan

> **For agentic workers:** Implement this plan task-by-task following strict Red-Green-Refactor TDD (`test-driven-development` and `tdd` skills). Steps use checkbox (`- [ ]`) syntax for tracking. Do NOT run git commit/push per workspace constraints.

**Goal:** Build a zero-dependency Python 3.10+ module (`mart_receipt_parser`) that parses Korean mart receipts and online grocery order histories into structured items with normalized specs×quantities, 1+1/N+M promotions, and accurate food vs. non-food classification.

**Architecture:** A five-stage deterministic pipeline backed by frozen dataclasses (`models.py`): `normalizer.py` cleans text and classifies lines (`ITEM` / `DISCOUNT_SUBLINE` / `NOISE`), `promo_parser.py` extracts `1+1`/`N+M`/`증정` promotions with scope (`line`/`pack`/`discount_line`), `spec_parser.py` extracts prices, order quantities, spec×pack counts, and base metric amounts (`g`/`ml`), `classifier.py` classifies non-food items with food-override masking to prevent Korean compound false positives, and `parser.py` orchestrates `parse_line()` / `parse_receipt()` including POS discount sub-line attachment.

**Tech Stack:** Python 3.13 (3.10+ compatible, stdlib `dataclasses`, `re`, `unicodedata`, `typing`), `pytest` for testing.

**Spec:** [design.md](file:///D:/블로그/바이브%20코딩/Skill-Lab/episodes/08-superpowers/b-superpowers/docs/design.md)

## Global Constraints

- Python 3.10+ standard library only at runtime (0 external dependencies).
- Pure functional public entrypoints (`parse_receipt`, `parse_line`, `classify_non_food`, `extract_spec`, `extract_promo`) with no mutable global state or filesystem side effects.
- All outputs restricted strictly to `b-superpowers/`.
- UTF-8 with full-width digits/symbols (`×`, `Ｘ`, `＋`, `１`, `，`, `￦`), `\r\n`, tabs, and irregular spacing normalized cleanly.
- Never raise unhandled exceptions on empty or malformed receipt lines; classify unparseable/non-item lines into `skipped_lines`.

## Review Focus

1. **POS `1+1` double-counting**: A POS receipt scanning `quantity=2` followed by `1+1 행사할인 -1,700` (even if the item line also carries `[1+1]`) must yield `total_units=2, paid_units=1, free_units=1`, never `4` -> pinned in Task 5 (`test_pos_discount_subline_prevents_double_counting`).
2. **Korean brand & compound food false positives**: Items like `풀무원 국산콩 두부`, `매일 생크림`, `농심 멸치칼국수`, `육개장 컵라면`, `크림치즈`, `치킨랩` must classify as food (`is_non_food=False`), while `크림치즈 키친타올 기획` or `종량제봉투 20L` classify as non-food -> pinned in Task 4 (`test_food_compound_and_brand_overrides`).
3. **Product-name numeric preservation**: Numbers inside product names (`오뚜기 3분 카레`, `2% 부족할때 500ml`, `크리넥스 3겹 데코 화장지 30롤`, `1등급 계란 30구`) must not be stolen as order quantities or corrupted -> pinned in Task 3 (`test_preserves_numbers_embedded_in_product_names`).
4. **Full-width / OCR symbol noise**: Receipts containing `５００ｍｌ×２０`, `１＋１`, `￦12,900`, `\r\n`, and barcode lines (`8801043014830`) must normalize and parse identically to ASCII equivalents -> pinned in Task 1 & Task 6 (`test_fullwidth_and_ocr_noise_receipt`).
5. **Multi-level pack multiplication + order quantity + decimal weight**: `생수 500ml*6입*2팩 2개` (`pack_count=12, quantity=2, total_units=24, total_base_amount=12000.0 ml`) and `삼겹살 0.65kg 16,250원` (`unit_value=0.65, unit="kg", base_unit="g", total_base_amount=650.0`) -> pinned in Task 3 & Task 5 (`test_nested_pack_and_decimal_weight`).

---

## File Structure

- `pyproject.toml`: Minimal pytest config (`pythonpath = ["."]`, `testpaths = ["tests"]`).
- `mart_receipt_parser/__init__.py`: Public API exports (`parse_receipt`, `parse_line`, `classify_non_food`, `extract_spec`, `extract_promo`, `SpecInfo`, `PromoInfo`, `ReceiptItem`, `ParseResult`).
- `mart_receipt_parser/models.py`: Frozen dataclasses (`SpecInfo`, `PromoInfo`, `ReceiptItem`, `ParseResult`).
- `mart_receipt_parser/normalizer.py`: Text normalization, line type classification (`LineKind`), discount subline parsing, prefix stripping.
- `mart_receipt_parser/promo_parser.py`: `1+1`, `N+M`, `원플러스원`, `5+1입`, `+1증정` extraction and unit math helper.
- `mart_receipt_parser/spec_parser.py`: Price, order quantity, spec×pack extraction, unit normalization, and base `g`/`ml` conversion.
- `mart_receipt_parser/classifier.py`: Food-override masking + categorized non-food classifier (`classify_non_food`).
- `mart_receipt_parser/parser.py`: End-to-end `parse_line` and `parse_receipt` orchestrator.
- `tests/test_normalizer.py`, `tests/test_promo_parser.py`, `tests/test_spec_parser.py`, `tests/test_classifier.py`, `tests/test_parser.py`: Behavior-focused unit and integration test suites.

---

### Task 1: Project Config, Models, and Line Normalizer

**Files:**
- Create: `pyproject.toml`
- Create: `mart_receipt_parser/models.py`
- Create: `mart_receipt_parser/normalizer.py`
- Test: `tests/test_normalizer.py`

**Interfaces:**
- Consumes: Python stdlib only.
- Produces:
  - `models.py`: `SpecInfo`, `PromoInfo`, `ReceiptItem`, `ParseResult`
  - `normalizer.py`:
    - `LineKind(Enum)`: `ITEM`, `DISCOUNT_SUBLINE`, `NOISE`
    - `DiscountSubline(frozen dataclass)`: `amount: int`, `promo: Optional[PromoInfo]`, `raw_line: str`
    - `normalize_text(text: str) -> str`
    - `classify_line(line: str, has_prev_item: bool = False) -> LineKind`
    - `parse_discount_subline(line: str) -> Optional[DiscountSubline]`
    - `strip_item_prefixes(line: str) -> tuple[str, list[str]]` (returns cleaned line and extracted bracket tags like `["생활"]`)

- [ ] **Step 1: Write failing tests in `tests/test_normalizer.py`**

Tests to include:
- `test_normalize_text_converts_fullwidth_and_symbols`: `"５００ｍｌ×２０　１＋１　￦5,980"` -> `"500ml*20 1+1 5,980"` (or `￦` stripped/normalized consistently; let's normalize `￦`/`₩` to `₩` and fullwidth digits/latin/operators to ASCII, `×`/`✕`/`Ｘ` to `*` when between/near tokens or normalize `×` -> `*`).
- `test_classify_line_identifies_receipt_noise`: headers (`[이마트 성수점]`, `사업자등록번호: 123-45-67890`), table headers (`상품명 단가 수량 금액`), separators (`--------`), totals/tax/payment (`합계 42,800`, `부가세 3,200`, `신용카드 42,800`, `배송비 3,000원`), barcodes (`8801043014830`), legends (`* 면세상품`) all return `LineKind.NOISE`.
- `test_classify_line_keeps_bag_items_as_item`: `"종량제봉투 20L 1개 560원"` and `"재사용봉투 1 100"` return `LineKind.ITEM`.
- `test_classify_line_detects_discount_subline_only_after_item`: `"  1+1 행사할인   -1,700"` returns `LineKind.DISCOUNT_SUBLINE` when `has_prev_item=True`, and `LineKind.NOISE` when `has_prev_item=False`; `"총 할인금액 -5,000"` returns `LineKind.NOISE` even when `has_prev_item=True`.
- `test_strip_item_prefixes_removes_index_and_delivery_tags`: `"001 * [냉장] [로켓프레시] 서울우유 1000ml"` -> `("서울우유 1000ml", [])`, while `"[생활] 크리넥스 화장지"` -> `("크리넥스 화장지", ["생활"])`.

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_normalizer.py -v`
Expected: FAIL (`ModuleNotFoundError: No module named 'mart_receipt_parser'`)

- [ ] **Step 3: Implement `pyproject.toml`, `mart_receipt_parser/models.py`, and `mart_receipt_parser/normalizer.py`**

Implement frozen dataclasses in `models.py` matching Spec Section 5.1, and normalization + line classification + prefix stripping in `normalizer.py` matching Spec Section 5.2.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_normalizer.py -v`
Expected: All tests in `tests/test_normalizer.py` PASS.

---

### Task 2: Promotion Extractor (`1+1`, `N+M`, `5+1입`, `증정`)

**Files:**
- Create: `mart_receipt_parser/promo_parser.py`
- Test: `tests/test_promo_parser.py`

**Interfaces:**
- Consumes: `PromoInfo` from `mart_receipt_parser.models`
- Produces:
  - `extract_promo(text: str) -> tuple[Optional[PromoInfo], str]`
  - `compute_unit_breakdown(pack_count: int, quantity: int, promo: Optional[PromoInfo]) -> tuple[int, int, int]` (returns `(paid_units, free_units, total_units)`)

- [ ] **Step 1: Write failing tests in `tests/test_promo_parser.py`**

Tests to include:
- `test_extract_line_n_plus_m_promos`: `"[1+1] 바나나맛우유 240ml"`, `"코카콜라 500ml 2+1"`, `"원플러스원 삼각김밥"`, `"투플러스원 컵라면"` -> `PromoInfo(kind="n_plus_m", buy=1/2, free=1, label="1+1"/"2+1", scope="line")` with promo token removed from remaining text.
- `test_extract_pack_scoped_promo`: `"농심 신라면 120g (5+1입)"`, `"초코파이 12+2개"` -> `PromoInfo(kind="n_plus_m", buy=5/12, free=1/2, label="5+1"/"12+2", scope="pack")`.
- `test_extract_bonus_gift_promo`: `"참치캔 100g +1증정"` -> `PromoInfo(kind="bonus", buy=1, free=1, label="+1증정", scope="line")`; `"삼푸 500ml (증정)"` -> `PromoInfo(kind="bonus", buy=1, free=0, label="증정", scope="line")`.
- `test_ignores_non_promo_plus_expressions`: `"비타민B1+B2 60정"`, `"오메가3+루테인"`, `"1등급 계란 30구"`, `"A+ 한우"` -> `(None, unchanged_text)`.
- `test_compute_unit_breakdown_across_scopes`: verifies `(paid_units, free_units, total_units)` for no promo, `scope="line"` (`1+1` × qty 1 = `(1,1,2)`; `1+1` × pack 6 × qty 1 = `(6,6,12)`), `scope="pack"` (`5+1입`, pack_count=6, qty=2 -> `(10,2,12)`), and `scope="discount_line"` (POS qty=2, `1+1` -> `(1,1,2)`; qty=4 -> `(2,2,4)`).

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_promo_parser.py -v`
Expected: FAIL (`ModuleNotFoundError: No module named 'mart_receipt_parser.promo_parser'`)

- [ ] **Step 3: Implement `mart_receipt_parser/promo_parser.py`**

Implement `extract_promo` and `compute_unit_breakdown` per Spec Section 5.3.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_promo_parser.py -v`
Expected: PASS.

---

### Task 3: Spec × Pack Count, Price & Order Quantity Extractor

**Files:**
- Create: `mart_receipt_parser/spec_parser.py`
- Test: `tests/test_spec_parser.py`

**Interfaces:**
- Consumes: `SpecInfo` from `mart_receipt_parser.models`
- Produces:
  - `PriceQtyInfo(frozen dataclass)`: `unit_price: Optional[int]`, `quantity: int`, `total_price: Optional[int]`, `remaining: str`
  - `extract_price_and_qty(text: str) -> PriceQtyInfo`
  - `extract_spec(text: str) -> tuple[Optional[SpecInfo], str]`

- [ ] **Step 1: Write failing tests in `tests/test_spec_parser.py`**

Tests to include:
- `test_extract_tabular_price_qty`: `"신라면 120g*5봉   4,500   2   9,000"` -> `unit_price=4500, quantity=2, total_price=9000, remaining="신라면 120g*5봉"`.
- `test_extract_inline_price_and_qty_formats`: slash (`"서울우유 1000ml / 2개 / 5,980원"`), comma (`"삼다수 2L*6입, 2개, 13,000원"`), label (`"햇반 210g*12개 (수량: 2) 25,800원"`), trailing qty+price (`"다우니 1L 2개 15,800원"`), implicit qty=1 (`"삼겹살 600g 15,800원"`).
- `test_extract_spec_with_pack_multiplier`: `"제주삼다수 500ml*20"` -> `SpecInfo(unit_value=500.0, unit="ml", pack_count=20, base_unit="ml", unit_base_amount=500.0)`; `"코카콜라 355ml x 24캔"`, `"서울우유 1L(2입)"`, `"신라면 120g 5봉"`, `"물티슈 100매*10팩"`.
- `test_nested_pack_and_decimal_weight` *(Review Focus #5)*: `"생수 500ml*6입*2팩"` -> `unit_value=500.0, unit="ml", pack_count=12`; `"삼겹살 0.65kg"` -> `unit_value=0.65, unit="kg", pack_count=1, base_unit="g", unit_base_amount=650.0`; `"한우 등심 1근"` -> `unit_value=1.0, unit="근", base_unit="g", unit_base_amount=600.0`.
- `test_preserves_numbers_embedded_in_product_names` *(Review Focus #3)*: `"오뚜기 3분 카레 200g 2개 3,600원"` keeps `"오뚜기 3분 카레"`, `"롯데 2% 부족할때 500ml 1,500원"` keeps `"롯데 2% 부족할때"`, `"크리넥스 3겹 데코 화장지 30롤 18,900원"` keeps `"크리넥스 3겹 데코 화장지"`, `"1등급 계란 30구 1판 7,980원"` keeps `"1등급 계란"`.

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_spec_parser.py -v`
Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: Implement `mart_receipt_parser/spec_parser.py`**

Implement tabular & inline price/qty extraction and unit/pack extraction with base metric normalization per Spec Section 5.4.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_spec_parser.py -v`
Expected: PASS.

---

### Task 4: Non-Food Classifier with Compound & Brand Disambiguation

**Files:**
- Create: `mart_receipt_parser/classifier.py`
- Test: `tests/test_classifier.py`

**Interfaces:**
- Consumes: Python stdlib only.
- Produces:
  - `classify_non_food(name: str, tags: Optional[list[str]] = None) -> tuple[bool, Optional[str]]`

- [ ] **Step 1: Write failing tests in `tests/test_classifier.py`**

Tests to include:
- `test_classifies_all_non_food_categories`: verifies representative items across all 7 categories (`household` 화장지/물티슈/키친타올/칫솔/치약/지퍼백/크린랩, `cleaning` 주방세제/섬유유연제/락스/과탄산소다, `personal_care` 샴푸/바디워시/핸드크림/선크림, `kitchenware` 프라이팬/밀폐용기/텀블러, `stationery_electronics` 건전지/멀티탭/볼펜/딱풀, `pet` 강아지 사료/고양이 츄르/배변패드, `bag_packaging` 종량제봉투/재사용봉투/쇼핑백).
- `test_explicit_non_food_tags_override`: `classify_non_food("프리미엄 세트", tags=["생활"])` -> `(True, "household")`; `classify_non_food("신상품", tags=["비식품"])` -> `(True, "household")`.
- `test_food_compound_and_brand_overrides` *(Review Focus #2)*: `풀무원 국산콩 두부`, `매일 생크림`, `휘핑크림`, `하겐다즈 아이스크림`, `필라델피아 크림치즈`, `단팥 크림빵`, `농심 멸치칼국수`, `육개장 컵라면`, `오뚜기 컵밥`, `솜사탕`, `치킨랩`, `크랩 맛살`, `식용 베이킹소다`, `비비고 물만두`, `배즙`, `치즈볼` -> all `(False, None)`.
- `test_mixed_override_and_real_non_food_still_detected`: `"크림치즈 증정 키친타올"` -> `(True, "household")` (masking food token does not hide real non-food keyword).

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_classifier.py -v`
Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: Implement `mart_receipt_parser/classifier.py`**

Implement explicit tag check, food-override masking, and categorized non-food lexicon matching per Spec Section 5.5.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_classifier.py -v`
Expected: PASS.

---

### Task 5: Unified Parser Orchestration & Public API

**Files:**
- Create: `mart_receipt_parser/parser.py`
- Create: `mart_receipt_parser/__init__.py`
- Test: `tests/test_parser.py`

**Interfaces:**
- Consumes: `models`, `normalizer`, `promo_parser`, `spec_parser`, `classifier`
- Produces:
  - `parse_line(line: str) -> Optional[ReceiptItem]`
  - `parse_receipt(text: str) -> ParseResult`
  - Public exports in `mart_receipt_parser/__init__.py`

- [ ] **Step 1: Write failing tests in `tests/test_parser.py`**

Tests to include:
- `test_parse_line_basic_food_with_spec_pack`: `"제주삼다수 500ml*20 2개 16,800원"` -> `name="제주삼다수"`, `spec.unit_value=500.0`, `spec.unit="ml"`, `spec.pack_count=20`, `quantity=2`, `total_units=40`, `total_base_amount=20000.0`, `base_unit="ml"`, `total_price=16800`, `is_non_food=False`.
- `test_parse_line_online_1_plus_1`: `"[1+1] 빙그레 바나나맛우유 240ml 1개 1,700원"` -> `promo.label="1+1"`, `promo.scope="line"`, `paid_units=1`, `free_units=1`, `total_units=2`, `total_base_amount=480.0`, `base_unit="ml"`.
- `test_parse_line_pack_5_plus_1`: `"농심 신라면 120g (5+1입) 2개 9,000원"` -> `spec.pack_count=6`, `promo.label="5+1"`, `promo.scope="pack"`, `paid_units=10`, `free_units=2`, `total_units=12`, `total_base_amount=1440.0`, `base_unit="g"`.
- `test_pos_discount_subline_prevents_double_counting` *(Review Focus #1)*:
  - Case A: `"빙그레 바나나맛우유 240ml   1,700   2   3,400\n  1+1 행사할인   -1,700"` -> 1 item, `quantity=2`, `paid_units=1`, `free_units=1`, `total_units=2`, `discount_amount=1700`, `total_price=1700`, `total_base_amount=480.0`.
  - Case B: `"[1+1] 빙그레 바나나맛우유 240ml   1,700   2   3,400\n  1+1 행사할인   -1,700"` -> same `total_units=2` (no double counting to 4!).
- `test_parse_line_returns_none_for_noise`: `"합계 42,800"` and `""` return `None`.
- `test_parse_receipt_empty_or_noise_only`: returns `ParseResult(items=[], skipped_lines=[...], food_items=[], non_food_items=[])`.

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_parser.py -v`
Expected: FAIL (`ModuleNotFoundError` / `ImportError`)

- [ ] **Step 3: Implement `mart_receipt_parser/parser.py` and `mart_receipt_parser/__init__.py`**

Wire the 5 stages cleanly: normalize -> classify -> strip prefixes -> extract price/qty -> extract promo -> extract spec (merging pack-scoped promo into `pack_count`) -> clean product name -> classify non-food -> compute unit & metric totals -> attach POS discount sub-lines in `parse_receipt`.

- [ ] **Step 4: Run full test suite to verify it passes**

Run: `pytest -v`
Expected: All tests across all files PASS.

---

### Task 6: Real-World Multi-Format Korean Receipt Integration Tests & Refactoring

**Files:**
- Modify: `tests/test_parser.py`
- Modify (if needed): `mart_receipt_parser/*.py`

**Interfaces:**
- Consumes: `mart_receipt_parser.parse_receipt`

- [ ] **Step 1: Add realistic end-to-end integration tests in `tests/test_parser.py`**

Tests to include:
- `test_emart_pos_receipt_end_to_end`: Multi-line 이마트 영수증 with header, business number, date, table header, numbered items, tax markers (`*`), barcodes, POS `1+1 행사할인` subline, `5+1입` ramen pack, `풀무원 두부`, `크리넥스 3겹 화장지 30롤`, `종량제봉투 20L`, VAT/totals/credit card footer -> asserts exact item count, food vs non-food split, total units, discounts, and prices.
- `test_coupang_kurly_online_order_history`: Online order list with `[새벽배송]`, `[냉장]`, `[1+1]`, slash/comma delimiters, decimal meat weight `0.65kg`, nested `500ml*6입*2팩 2개`, `다우니 섬유유연제`, `배송비 3,000원` skipped -> asserts exact fields.
- `test_convenience_store_2_plus_1_receipt`: CU/GS25 style receipt with `2+1` POS discount subline (`qty=3`, `-1,800`) and inline `원플러스원` item.
- `test_fullwidth_and_ocr_noise_receipt` *(Review Focus #4)*: Full-width characters `５００ｍｌ×２０`, `１＋１`, `￦12,900`, `\r\n`, tabs, and malformed gibberish lines cleanly handled without exceptions.

- [ ] **Step 2: Run full test suite to check for any failures (RED if any gap found)**

Run: `pytest -v`
Observe any failures on real-world integration cases.

- [ ] **Step 3: Fix any discovered gaps cleanly & refactor if duplication exists**

Keep all functions concise and clean without adding speculative features.

- [ ] **Step 4: Run full verification (`pytest -v`)**

Run: `pytest -v`
Expected: 100% PASS, 0 warnings, exit code 0.

---

## Plan Self-Review

1. **Spec coverage**: Every section of `docs/design.md` (5.1 Models, 5.2 Normalizer, 5.3 Promo, 5.4 Spec/Price/Qty, 5.5 Non-food Classifier, 6 Builder Check decisions) maps 1:1 to Tasks 1–6.
2. **Step scan**: Every step names exact files, public signatures, test names, assertions, and verification commands.
3. **Type consistency**: `SpecInfo`, `PromoInfo`, `ReceiptItem`, `ParseResult`, `LineKind`, `DiscountSubline`, `PriceQtyInfo`, `extract_promo`, `extract_spec`, `classify_non_food`, `parse_line`, `parse_receipt` match across every task's `Interfaces` block.
4. **Review Focus**: All 5 high-risk failure modes are listed at top and explicitly pinned to named tests in Tasks 1, 3, 4, 5, and 6.
5. **Proportion**: Plan stays concise and specification-driven without pre-writing implementation bodies.
