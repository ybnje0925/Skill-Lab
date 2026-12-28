# EP.08 · Worker A (대조군: 스킬 없음) 실측 기록

## 1. 실험 메타데이터
- **역할**: 대조군 Worker A (스킬 미사용)
- **사용한 외부 스킬**: 없음
- **작업 디렉터리**: `D:\블로그\바이브 코딩\Skill-Lab\episodes\08-superpowers\a-no-skill`
- **실행 환경**: Python 3.13.3 (표준 라이브러리만 사용, 외부 패키지 의존성 없음)
- **시작 시각**: `2026-12-28T12:53:12+09:00`
- **종료 시각**: `2026-12-28T12:59:44+09:00`
- **총 소요 시간**: `392초` (6분 32초)

## 2. 생성한 파일 목록 및 실측 크기
| 파일 경로 (a-no-skill 기준) | 줄 수 | 바이트 수 | 역할 |
|---|---:|---:|---|
| `receipt_parser/__init__.py` | 30 | 681 | 공개 API export |
| `receipt_parser/__main__.py` | 42 | 1,106 | CLI 진입점 (`python -m receipt_parser`) |
| `receipt_parser/models.py` | 184 | 5,451 | 데이터클래스 스키마 및 `to_dict()` 직렬화 |
| `receipt_parser/patterns.py` | 329 | 13,259 | 전각 정규화·영수증/주문내역·규격·행사·메타데이터 정규식 |
| `receipt_parser/classifier.py` | 608 | 16,592 | 식품/비식품 분류기 (오분류 방지 규칙 + 9개 비식품 하위 분류) |
| `receipt_parser/parser.py` | 822 | 30,529 | 단일 행·다중 행 영수증/주문내역 파서 및 행사 수량·할인 연동 |
| `test_receipt_parser.py` | 343 | 15,420 | 단위 테스트 스위트 (15개 테스트 케이스) |
| **합계 (코드/테스트 7개 파일)** | **2,358** | **83,038** | — |

## 3. 공개 진입 함수 및 반환 스키마

### Import 경로
`D:\블로그\바이브 코딩\Skill-Lab\episodes\08-superpowers\a-no-skill`을 `PYTHONPATH`(또는 `sys.path`)에 두고 다음과 같이 임포트한다.

```python
from receipt_parser import (
    parse_receipt,
    parse_line,
    classify_non_food,
    ParseResult,
    ParsedItem,
    SpecInfo,
    PromotionInfo,
    NonFoodClassification,
    ParseSummary,
    SkippedLine,
)
```

### 함수 시그니처
1. `parse_receipt(text: str, *, extra_non_food_keywords: Iterable[str] | None = None, extra_food_keywords: Iterable[str] | None = None) -> ParseResult`
   - 다중 행 오프라인 마트 영수증(POS/OCR) 및 온라인 장보기 주문내역 문자열을 파싱한다.
   - 헤더/푸터/합계/배송비/구분선 필터링, 바코드·가격 연속 행 병합, `└ 1+1 행사할인 -2,480` 형태의 하위 할인 행 자동 연결을 수행한다.
2. `parse_line(line: str, *, line_number: int = 1, extra_non_food_keywords: Iterable[str] | None = None, extra_food_keywords: Iterable[str] | None = None) -> ParsedItem | None`
   - 단일 품목 행을 파싱해 `ParsedItem`을 반환한다. 빈 행이나 메타데이터/할인 하위 행이면 `None`을 반환한다.
3. `classify_non_food(name: str, raw_text: str = "", *, extra_non_food_keywords: Iterable[str] | None = None, extra_food_keywords: Iterable[str] | None = None) -> NonFoodClassification`
   - 품목명과 원문 문자열을 기반으로 식품(`food`) / 비식품(`non_food`) 여부를 분류한다.
4. CLI 실행: `python -m receipt_parser [파일경로] [--compact]`
   - 파일 또는 표준입력에서 영수증/주문내역을 읽어 JSON으로 출력한다.

### 반환 스키마
- **`ParseResult`** (`.to_dict()` 지원, 편의 프로퍼티: `.food_items`, `.non_food_items`, `.promo_items`, `.one_plus_one_items`)
  - `items: list[ParsedItem]`
  - `skipped_lines: list[SkippedLine]` (`line_number`, `raw_line`, `reason`)
  - `summary: ParseSummary` (`total_items`, `food_items`, `non_food_items`, `promo_items`, `one_plus_one_items`, `total_gross_price`, `total_discount`, `total_net_price`, `food_net_price`, `non_food_net_price`)
- **`ParsedItem`** (`.to_dict()` 지원, 프로퍼티: `.is_one_plus_one`, `.has_promotion`)
  - `raw_line: str`, `name: str`
  - `quantity: int | float`, `paid_quantity: int | float`, `free_quantity: int | float`, `received_quantity: int | float`
  - `spec: SpecInfo | None`
    - `raw`, `unit_value`, `unit`, `pack_count`, `pack_unit`, `bonus_value`, `bonus_unit`, `base_unit` (`"g" | "ml" | "cm" | "ea"`), `per_item_base_amount`, `total_base_amount`
  - `promotion: PromotionInfo | None`
    - `kind` (`"n_plus_m" | "freebie" | "discount"`), `label`, `buy_count`, `free_count`, `cross_mix`, `discount_applied`, `is_one_plus_one`
  - `is_non_food: bool`, `category: Literal["food", "non_food"]`, `non_food_category: str | None`, `non_food_reason: str | None`
  - `unit_price: int | None`, `total_price: int | None`, `discount_amount: int`, `net_price: int | None`
  - `tax_exempt: bool`, `barcode: str | None`, `tags: list[str]`, `line_numbers: list[int]`

## 4. 자체 확인 결과
- 실행 명령:
  ```powershell
  python -m unittest discover -s "D:\블로그\바이브 코딩\Skill-Lab\episodes\08-superpowers\a-no-skill" -v
  ```
- 1차 실행에서 13개 중 6개 실패(원인: Python 3 정규식에서 한글 `원` 앞 `\b` 경계 불일치로 `7,890원` 쉼표 분리 오류 및 `1L+200ml` 증량 규격 매칭 우선순위) 발견 후 `patterns.py`와 `parser.py` 수정.
- 추가 엣지 케이스(`125g*5봉+1봉`, `80매+20매`, 하위 행 전용 `[1+1 할인]`, 소수점 계량 중량 `0.542`, 빈 입력 JSON 직렬화) 2건 보강 후 최종 재실행:
  - **결과**: `Ran 15 tests in 0.233s — OK` (15/15 통과, CLI JSON 출력 포함)
