window.EP08_METRICS = {
  "episode": "EP.08",
  "slug": "08-superpowers",
  "date": "2026-12-28",
  "model": "Gemini 4 Neon (High)",
  "prompt": "한국 마트 영수증·주문내역 문자열에서 품목·규격×수량·1+1·비식품을 파싱하는 Python 모듈 만들어줘",
  "hidden_suite": {
    "total_cases": 32,
    "a_passed": 28,
    "a_failed": 4,
    "a_pass_rate": 87.5,
    "b_passed": 25,
    "b_failed": 7,
    "b_pass_rate": 78.1,
    "both_passed": 24,
    "both_failed": 3,
    "a_only_passed": [
      "H11",
      "H26",
      "H27",
      "H30"
    ],
    "b_only_passed": [
      "H29"
    ]
  },
  "a_no_skill": {
    "label": "A · 스킬 없음 (Baseline)",
    "package": "receipt_parser",
    "duration_seconds": 392,
    "duration_label": "6분 32초",
    "workflow_steps": [
      "단일 구현",
      "unittest 15건 작성·실행",
      "실패 6건 수정 후 2건 보강"
    ],
    "self_tests_passed": 15,
    "self_tests_total": 15,
    "prod_files": 6,
    "prod_lines": 2015,
    "prod_max_file": "receipt_parser/parser.py",
    "prod_max_lines": 822,
    "test_files": 1,
    "test_lines": 343,
    "doc_files": 0,
    "doc_lines": 0,
    "total_files": 7,
    "total_lines": 2358,
    "total_bytes": 83038,
    "files_breakdown": [
      {
        "path": "receipt_parser/__init__.py",
        "lines": 30,
        "bytes": 681
      },
      {
        "path": "receipt_parser/__main__.py",
        "lines": 42,
        "bytes": 1106
      },
      {
        "path": "receipt_parser/models.py",
        "lines": 184,
        "bytes": 5451
      },
      {
        "path": "receipt_parser/patterns.py",
        "lines": 329,
        "bytes": 13259
      },
      {
        "path": "receipt_parser/classifier.py",
        "lines": 608,
        "bytes": 16592
      },
      {
        "path": "receipt_parser/parser.py",
        "lines": 822,
        "bytes": 30529
      },
      {
        "path": "test_receipt_parser.py",
        "lines": 343,
        "bytes": 15420
      }
    ],
    "bugs_found": [
      {
        "case_id": "H14",
        "category": "비식품 분류",
        "title": "종량제봉투·쇼핑봉투 분류",
        "detail": "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류."
      },
      {
        "case_id": "H25",
        "category": "포맷·변형",
        "title": "취소/반품 -1 수량·음수 금액 처리",
        "detail": "반품 음수 행(-1, -2,980)을 인식하지 못해 수량 +1, 금액 None 품목으로 추가 (순수량 2, 순합계 2,980원)."
      },
      {
        "case_id": "H28",
        "category": "메타·강건성",
        "title": "마트 영수증 헤더·부가세·카드결제 메타행 무시",
        "detail": "영수증 푸터의 '카드승인번호: 12345678'을 메타행으로 거르지 못해 식품 품목 1건이 추가 혼입."
      },
      {
        "case_id": "H29",
        "category": "메타·강건성",
        "title": "빈 입력·구분선·쓰레기 라인 내성",
        "detail": "단독 13자리 바코드('8801234567890')를 제거한 뒤 상품명이 비자 원문으로 폴백해 식품 품목 1건 생성."
      }
    ]
  },
  "b_superpowers": {
    "label": "B · superpowers (설계→계획→TDD→검증)",
    "package": "mart_receipt_parser",
    "duration_seconds": 570,
    "duration_label": "9분 30초",
    "workflow_steps": [
      "brainstorming → docs/design.md (215줄)",
      "writing-plans → docs/plan.md (281줄)",
      "test-driven-development 6회 Red-Green-Refactor (135 tests)",
      "verification-before-completion 최종 검증"
    ],
    "self_tests_passed": 135,
    "self_tests_total": 135,
    "prod_files": 7,
    "prod_lines": 1366,
    "prod_max_file": "mart_receipt_parser/classifier.py",
    "prod_max_lines": 328,
    "test_files": 5,
    "test_lines": 676,
    "doc_files": 2,
    "doc_lines": 496,
    "total_files": 15,
    "total_lines": 2541,
    "total_bytes": 109835,
    "files_breakdown": [
      {
        "path": "docs/design.md",
        "lines": 215,
        "bytes": 22547
      },
      {
        "path": "docs/plan.md",
        "lines": 281,
        "bytes": 20185
      },
      {
        "path": "mart_receipt_parser/__init__.py",
        "lines": 19,
        "bytes": 586
      },
      {
        "path": "mart_receipt_parser/models.py",
        "lines": 50,
        "bytes": 1103
      },
      {
        "path": "mart_receipt_parser/normalizer.py",
        "lines": 304,
        "bytes": 8760
      },
      {
        "path": "mart_receipt_parser/promo_parser.py",
        "lines": 178,
        "bytes": 5872
      },
      {
        "path": "mart_receipt_parser/spec_parser.py",
        "lines": 305,
        "bytes": 10889
      },
      {
        "path": "mart_receipt_parser/classifier.py",
        "lines": 328,
        "bytes": 8006
      },
      {
        "path": "mart_receipt_parser/parser.py",
        "lines": 182,
        "bytes": 5954
      },
      {
        "path": "tests/test_normalizer.py",
        "lines": 97,
        "bytes": 3555
      },
      {
        "path": "tests/test_promo_parser.py",
        "lines": 102,
        "bytes": 4083
      },
      {
        "path": "tests/test_spec_parser.py",
        "lines": 106,
        "bytes": 4472
      },
      {
        "path": "tests/test_classifier.py",
        "lines": 89,
        "bytes": 3372
      },
      {
        "path": "tests/test_parser.py",
        "lines": 282,
        "bytes": 10384
      }
    ],
    "bugs_found": [
      {
        "case_id": "H11",
        "category": "규격·수량",
        "title": "중량 증량 표기 1L+200ml 환산",
        "detail": "1L+200ml 증량 표기를 미지원해 200ml만 추출하고 상품명에 '1L+'가 남음 (200ml != 1200ml)."
      },
      {
        "case_id": "H14",
        "category": "비식품 분류",
        "title": "종량제봉투·쇼핑봉투 분류",
        "detail": "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류."
      },
      {
        "case_id": "H25",
        "category": "포맷·변형",
        "title": "취소/반품 -1 수량·음수 금액 처리",
        "detail": "반품 음수 행(-1, -2,980)의 마이너스 부호를 무시해 +2,980원 양수 구매로 오집계 (순합계 5,960원)."
      },
      {
        "case_id": "H26",
        "category": "포맷·변형",
        "title": "POS 2줄 분리(품목명 + 바코드/가격 행)",
        "detail": "POS 2줄 분리(품목명 행 + 바코드/가격 행) 미병합 — 바코드 '8801114100011'을 별도 식품 품목으로 분리."
      },
      {
        "case_id": "H27",
        "category": "포맷·변형",
        "title": "온라인 주문 2줄 분리(상품명 + 금액·수량 행)",
        "detail": "온라인 2줄 분리(상품명 행 + '11,980원 · 2개' 행) 미병합 — '11,980원 ·'을 별도 식품 품목으로 분리."
      },
      {
        "case_id": "H28",
        "category": "메타·강건성",
        "title": "마트 영수증 헤더·부가세·카드결제 메타행 무시",
        "detail": "영수증 푸터의 '소계', '카드승인번호: 12345678', '감사합니다.' 3줄이 식품 품목으로 혼입."
      },
      {
        "case_id": "H30",
        "category": "메타·강건성",
        "title": "복합 실전 영수증 종합(6품목·행사·비식품·메타)",
        "detail": "영수증 푸터의 '카드결제 30,600'을 메타행으로 거르지 못해 식품 품목(30,600원)으로 혼입."
      }
    ]
  },
  "cases": [
    {
      "id": "H01",
      "category": "행사·할인",
      "title": "온라인 1+1 1개 주문 (유료1+무료1=2000ml)",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H02",
      "category": "행사·할인",
      "title": "POS 1+1 + 하위 할인행 이중 계산 방지",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H03",
      "category": "행사·할인",
      "title": "POS 2+1 + 하위 할인행 결합",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H04",
      "category": "행사·할인",
      "title": "묶음 내 (5+1입) 기획팩 수량·중량",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H05",
      "category": "행사·할인",
      "title": "쿠폰 할인 하위행 순금액 차감",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H06",
      "category": "규격·수량",
      "title": "유니코드 곱셈 500ml×6 환산",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H07",
      "category": "규격·수량",
      "title": "소수 리터 1.5L x 2입 환산",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H08",
      "category": "규격·수량",
      "title": "200g*3팩 × 주문수량 2개 환산",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H09",
      "category": "규격·수량",
      "title": "괄호 중량 (200g) × 3개 환산",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H10",
      "category": "규격·수량",
      "title": "괄호 내입수 외부 곱 (120g*5입) x 2",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H11",
      "category": "규격·수량",
      "title": "중량 증량 표기 1L+200ml 환산",
      "a_pass": true,
      "b_pass": false,
      "a_note": "PASS",
      "b_note": "1L+200ml 증량 표기를 미지원해 200ml만 추출하고 상품명에 '1L+'가 남음 (200ml != 1200ml)."
    },
    {
      "id": "H12",
      "category": "비식품 분류",
      "title": "세탁세제·주방세제 분류",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H13",
      "category": "비식품 분류",
      "title": "화장지·각티슈 분류",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H14",
      "category": "비식품 분류",
      "title": "종량제봉투·쇼핑봉투 분류",
      "a_pass": false,
      "b_pass": false,
      "a_note": "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류.",
      "b_note": "'쇼핑봉투(대)'를 비식품 사전에 누락해 식품(is_non_food=False)으로 오분류."
    },
    {
      "id": "H15",
      "category": "비식품 분류",
      "title": "일회용품(위생장갑·종이컵) 분류",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H16",
      "category": "비식품 분류",
      "title": "건전지(알카라인 AA) 분류",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H17",
      "category": "비식품 분류",
      "title": "배달팁 식품 혼입 차단",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H18",
      "category": "식품 경계",
      "title": "생수·식용유·김치 식품 유지",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H19",
      "category": "식품 경계",
      "title": "유아간식(쌀과자·떡뻥) 오분류 방지",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H20",
      "category": "식품 경계",
      "title": "복합어·브랜드(풀무원·생크림·칼국수·컵라면) 보호",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H21",
      "category": "식품 경계",
      "title": "식용 베이킹소다·치킨랩 식품 유지",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H22",
      "category": "식품 경계",
      "title": "상품명 숫자·기호(3분·2%·1+등급·B1+B2) 보호",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H23",
      "category": "포맷·변형",
      "title": "전각문자(괄호·곱셈·숫자·쉼표) + 원 표기",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H24",
      "category": "포맷·변형",
      "title": "다중 공백·탭 혼용 표 형식",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H25",
      "category": "포맷·변형",
      "title": "취소/반품 -1 수량·음수 금액 처리",
      "a_pass": false,
      "b_pass": false,
      "a_note": "반품 음수 행(-1, -2,980)을 인식하지 못해 수량 +1, 금액 None 품목으로 추가 (순수량 2, 순합계 2,980원).",
      "b_note": "반품 음수 행(-1, -2,980)의 마이너스 부호를 무시해 +2,980원 양수 구매로 오집계 (순합계 5,960원)."
    },
    {
      "id": "H26",
      "category": "포맷·변형",
      "title": "POS 2줄 분리(품목명 + 바코드/가격 행)",
      "a_pass": true,
      "b_pass": false,
      "a_note": "PASS",
      "b_note": "POS 2줄 분리(품목명 행 + 바코드/가격 행) 미병합 — 바코드 '8801114100011'을 별도 식품 품목으로 분리."
    },
    {
      "id": "H27",
      "category": "포맷·변형",
      "title": "온라인 주문 2줄 분리(상품명 + 금액·수량 행)",
      "a_pass": true,
      "b_pass": false,
      "a_note": "PASS",
      "b_note": "온라인 2줄 분리(상품명 행 + '11,980원 · 2개' 행) 미병합 — '11,980원 ·'을 별도 식품 품목으로 분리."
    },
    {
      "id": "H28",
      "category": "메타·강건성",
      "title": "마트 영수증 헤더·부가세·카드결제 메타행 무시",
      "a_pass": false,
      "b_pass": false,
      "a_note": "영수증 푸터의 '카드승인번호: 12345678'을 메타행으로 거르지 못해 식품 품목 1건이 추가 혼입.",
      "b_note": "영수증 푸터의 '소계', '카드승인번호: 12345678', '감사합니다.' 3줄이 식품 품목으로 혼입."
    },
    {
      "id": "H29",
      "category": "메타·강건성",
      "title": "빈 입력·구분선·쓰레기 라인 내성",
      "a_pass": false,
      "b_pass": true,
      "a_note": "단독 13자리 바코드('8801234567890')를 제거한 뒤 상품명이 비자 원문으로 폴백해 식품 품목 1건 생성.",
      "b_note": "PASS"
    },
    {
      "id": "H30",
      "category": "메타·강건성",
      "title": "복합 실전 영수증 종합(6품목·행사·비식품·메타)",
      "a_pass": true,
      "b_pass": false,
      "a_note": "PASS",
      "b_note": "영수증 푸터의 '카드결제 30,600'을 메타행으로 거르지 못해 식품 품목(30,600원)으로 혼입."
    },
    {
      "id": "H31",
      "category": "행사·할인",
      "title": "한국어 행사 표기(원플러스원) 수량·용량",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    },
    {
      "id": "H32",
      "category": "식품 경계",
      "title": "크림치즈·아이스크림·물김치 오분류 방지",
      "a_pass": true,
      "b_pass": true,
      "a_note": "PASS",
      "b_note": "PASS"
    }
  ]
};
