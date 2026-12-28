# Skill-Lab EP.08 · Worker B (`superpowers` 실험군) 실행 기록

## 1. 실험 메타 및 소요 시간

- **실험군**: Worker B (`superpowers` 워크플로우 적용)
- **작업 대상**: 한국 마트 영수증·주문내역 문자열 파싱 Python 모듈 (`mart_receipt_parser`)
- **시작 시각**: `2026-12-28 12:53:16 +09:00` (Unix `1798429996`)
- **종료 시각**: `2026-12-28 13:02:46 +09:00` (Unix `1798430566`)
- **총 소요 시간**: **570초** (9분 30초)
- **실행 환경**: Windows, Python 3.13.3, `pytest 9.2.0` (환경에 `pytest` 미설치 상태로 확인되어 `pip install pytest` 후 진행; 모듈 런타임 의존성은 Python 표준 라이브러리 0개 외부 의존성)

---

## 2. 적용한 스킬 워크플로우 (`superpowers` 핵심 체인)

1. **`brainstorming`** (`C:\Users\choi\.gemini\config\skills\brainstorming\SKILL.md`)
   - 의도·목표·비목표·반목표(식품 오분류, POS 1+1 이중 계산, 상품명 숫자 훼손 방지)·제약 조건·3개 접근법 비교·도메인 스키마·빌더 체크 자가 검토를 정리해 `docs/design.md` 작성.
2. **`writing-plans`** (`C:\Users\choi\.gemini\config\skills\writing-plans\SKILL.md`)
   - `docs/design.md` 기반으로 Global Constraints, Review Focus(5대 고위험 실패 모드), 파일 구조, 6개 수직 슬라이스 Task(Interfaces + 체크박스 단계), Plan Self-Review를 담아 `docs/plan.md` 작성.
3. **`test-driven-development` + `tdd`** (`test-driven-development/SKILL.md`, `writing-good-tests.md`, `tdd/SKILL.md`, `tdd/tests.md`)
   - **총 6회 Red-Green-Refactor 수직 슬라이스 사이클**을 실제로 수행(모든 프로덕션 코드 작성 전 실패 테스트 먼저 실행 확인).
4. **`verification-before-completion`** (`C:\Users\choi\.gemini\config\skills\verification-before-completion\SKILL.md`)
   - 최종 리팩터링 이후 전체 스위트 `pytest -q --tb=short` 및 공개 API 스모크 실행 결과를 직접 확인(종료 코드 `0`, `135 passed in 0.20s`, `SMOKE_OK 2 1 1`)한 뒤 완료 보고.

---

## 3. Red-Green-Refactor TDD 수행 로그 (총 6회 사이클)

| 사이클 | 대상 모듈 / 슬라이스 | RED 확인 (실패 검증) | GREEN 구현 및 검증 | REFACTOR / 발견·수정한 실제 결함 |
|---|---|---|---|---|
| **Cycle 1** | `models.py` + `normalizer.py` (정규화·행분류·접두사 제거) | `pytest tests/test_normalizer.py -v` → `ModuleNotFoundError: No module named 'mart_receipt_parser'` (1 error) | 1차 실행 시 2 failed / 32 passed (`과세물품가액`, `면세물품가액` 공백 없는 접두어 누락 발견) → 키워드 보강 후 **34 passed in 0.09s** | 테스트로 POS 세금 요약행(`과세물품가액`, `면세물품가액`) 오분류를 즉시 포착해 수정 |
| **Cycle 2** | `promo_parser.py` (`1+1`/`N+M`/`5+1입`/`증정`·수량 분해) | `pytest tests/test_promo_parser.py -v` → `ModuleNotFoundError: No module named 'mart_receipt_parser.promo_parser'` | `extract_promo`, `compute_unit_breakdown` 구현 → 전체 `pytest -v` **51 passed in 0.14s** | `비타민B1+B2`, `오메가3+루테인`, `A+` 비행사 보호 확인 |
| **Cycle 3** | `spec_parser.py` (표/인라인 가격·수량·규격×내입수·기준단위 환산) | `pytest tests/test_spec_parser.py -v` → `ModuleNotFoundError: No module named 'mart_receipt_parser.spec_parser'` | `extract_price_and_qty`, `extract_spec` 구현 → 전체 `pytest -v` **72 passed in 0.18s** | 미사용 로컬 변수 `best_match` 제거 리팩터링 |
| **Cycle 4** | `classifier.py` (7개 비식품 카테고리 + 한국어 복합어/브랜드 오탐 방지) | `pytest tests/test_classifier.py -v` → `ModuleNotFoundError: No module named 'mart_receipt_parser.classifier'` | `classify_non_food` (식품 우선 마스킹 + 사전 매칭 + 태그 폴백) 구현 → 전체 `pytest -v` **125 passed in 0.24s** | `풀무원`, `생크림`, `크림치즈`, `칼국수`, `컵라면`, `치킨랩`, `식용 베이킹소다` 등 21개 식품 오탐 방지 검증 |
| **Cycle 5** | `parser.py` + `__init__.py` (통합 파이프라인 + POS 할인 하위행 병합) | `pytest tests/test_parser.py -v` → `ImportError: cannot import name 'ParseResult'` | `parse_line`, `parse_receipt` 및 공개 API 내보내기 구현 → 전체 `pytest -v` **131 passed in 0.23s** | `[1+1]` + POS `1+1 행사할인 -1,700` 동시 존재 시 이중 계산 방지 검증 |
| **Cycle 6** | 실전 복합 영수증 통합 테스트(이마트 POS·쿠팡/컬리·편의점 2+1·전각/OCR 노이즈) + Review Focus 5종 고정 | `pytest tests/test_parser.py -v` → **2 failed, 8 passed** (실제 버그 4건 포착!) | 버그 4건 수정 후 전체 `pytest -v` **135 passed in 0.24s** | ① `쿠팡 로켓프레시 주문내역` 헤더 정규식 수정 ② `classifier.py` 구체 키워드 우선·coarse 태그 폴백 순서 개선 ③ `(120g*5입) x 2` 괄호 외부 곱셈 체인 지원 ④ 단독 금액줄 `12,900원`의 천단위 콤마 오분할 방지 + `_extract_mult` 헬퍼 추출 리팩터링 → 최종 검증 **135 passed in 0.20s** |

---

## 4. 생성 파일 목록 (줄 수 / 바이트 수)

| 파일 경로 (`b-superpowers/` 기준) | 줄 수 | 바이트 수 | 역할 |
|---|---:|---:|---|
| `docs/design.md` | 215 | 22,547 | Brainstorming 설계 명세서 |
| `docs/plan.md` | 281 | 20,185 | Writing-Plans 단계별 구현 계획서 |
| `pyproject.toml` | 3 | 67 | pytest 설정 (`pythonpath = ["."]`) |
| `mart_receipt_parser/__init__.py` | 19 | 586 | 공개 API 진입점 export |
| `mart_receipt_parser/models.py` | 50 | 1,103 | 불변 dataclass 모델 (`SpecInfo`, `PromoInfo`, `ReceiptItem`, `ParseResult`) |
| `mart_receipt_parser/normalizer.py` | 304 | 8,760 | 전각/기호 정규화, 행 분류(`ITEM`/`DISCOUNT_SUBLINE`/`NOISE`), 접두사 정리 |
| `mart_receipt_parser/promo_parser.py` | 178 | 5,872 | `1+1`/`N+M`/`5+1입`/`증정` 추출 및 유료/무료/총 수량 계산 |
| `mart_receipt_parser/spec_parser.py` | 305 | 10,889 | 표·인라인 가격/주문수량, 규격×내입수(다중 곱 포함), `g`/`ml` 환산 |
| `mart_receipt_parser/classifier.py` | 328 | 8,006 | 비식품 7개 카테고리 분류 및 한국어 식품 복합어·브랜드 보호 |
| `mart_receipt_parser/parser.py` | 182 | 5,954 | `parse_line`, `parse_receipt` 파이프라인 오케스트레이션 및 POS 할인 병합 |
| `tests/test_normalizer.py` | 97 | 3,555 | 정규화·노이즈 필터·할인 하위행 단위 테스트 (34 cases) |
| `tests/test_promo_parser.py` | 102 | 4,083 | 행사 추출·수량 계산 단위 테스트 (17 cases) |
| `tests/test_spec_parser.py` | 106 | 4,472 | 가격·수량·규격×내입수·상품명 숫자 보존 단위 테스트 (21 cases) |
| `tests/test_classifier.py` | 89 | 3,372 | 비식품 7카테고리 및 식품 오탐 방지 단위 테스트 (53 cases) |
| `tests/test_parser.py` | 282 | 10,384 | 통합 및 실전 마트/온라인/편의점/OCR 영수증 테스트 (10 cases) |
| **합계 (코드+문서+테스트 15개 파일, `notes.md` 제외)** | **2,541** | **109,835** | 프로덕션 7파일 1,366줄 / 테스트 5파일 676줄 / 문서 2파일 496줄 |

---

## 5. 공개 진입 함수 및 반환 스키마

### Import 경로
`b-superpowers/`를 `PYTHONPATH`(또는 작업 디렉터리)에 두고 import:
```python
from mart_receipt_parser import (
    parse_receipt,
    parse_line,
    classify_non_food,
    extract_spec,
    extract_promo,
    ParseResult,
    ReceiptItem,
    SpecInfo,
    PromoInfo,
)
```

### 함수 시그니처
- `parse_receipt(text: str) -> ParseResult`: 멀티라인 마트 영수증·온라인 주문내역 전체 파싱 (POS 할인 하위행 자동 병합, 노이즈 분리, 식품/비식품 분류 리스트 제공)
- `parse_line(line: str) -> Optional[ReceiptItem]`: 단일 품목 행 파싱 (노이즈·빈 줄·상품명 없는 줄은 `None`)
- `classify_non_food(name: str, tags: Optional[list[str]] = None) -> tuple[bool, Optional[str]]`: 비식품 여부와 세부 카테고리(`household` | `cleaning` | `personal_care` | `kitchenware` | `stationery_electronics` | `pet` | `bag_packaging` | `None`) 반환
- `extract_spec(text: str) -> tuple[Optional[SpecInfo], str]`: 단위 규격·내입수(다중 곱 포함)·기준 단위(`g`/`ml`) 환산값 추출 및 잔여 문자열 반환
- `extract_promo(text: str) -> tuple[Optional[PromoInfo], str]`: `1+1`/`N+M`/`5+1입`/`+N증정`/`증정` 추출 및 잔여 문자열 반환

### 반환 스키마 (`frozen=True` Dataclasses)
- **`ParseResult`**: `items: list[ReceiptItem]`, `skipped_lines: list[str]`, `food_items: list[ReceiptItem]`, `non_food_items: list[ReceiptItem]`
- **`ReceiptItem`**: `raw_line: str`, `name: str`, `spec: Optional[SpecInfo]`, `quantity: int`, `promo: Optional[PromoInfo]`, `paid_units: int`, `free_units: int`, `total_units: int`, `total_base_amount: Optional[float]`, `base_unit: Optional[str]`, `unit_price: Optional[int]`, `total_price: Optional[int]`, `discount_amount: int`, `is_non_food: bool`, `non_food_category: Optional[str]`
- **`SpecInfo`**: `unit_value: Optional[float]`, `unit: Optional[str]`, `pack_count: int`, `raw_spec: str`, `base_unit: Optional[str]`, `unit_base_amount: Optional[float]`
- **`PromoInfo`**: `kind: str` (`"n_plus_m"` | `"bonus"`), `buy: int`, `free: int`, `label: str`, `scope: str` (`"line"` | `"pack"` | `"discount_line"`)

---

## 6. `pytest` 최종 통과 결과

```text
$ cd "D:\블로그\바이브 코딩\Skill-Lab\episodes\08-superpowers\b-superpowers"
$ pytest -q --tb=short
........................................................................ [ 53%]
...............................................................          [100%]
135 passed in 0.20s
PYTEST_EXIT=0
```

- 총 **135개 테스트 케이스 100% 통과**, 실패 0건, 경고 0건, 종료 코드 `0`.
- 공개 API 스모크 검증: `SMOKE_OK 2 1 1` (총 2품목, 식품 1건, 비식품 1건 정상 반환).
