# Skill-Lab 1편 — 워커 C 구현 노트 (`ui-ux-pro-max`)

- **skills_used**: `ui-ux-pro-max`
- **산출물**: `index.html` (단일 HTML 파일, 외부 이미지 없음, Google Fonts CDN + 인라인 CSS/JS/SVG)
- **가상 브랜드**: 온도 로스터리 (ONDO ROASTERY, 서울 마포구 망원동 동네 스페셜티 로스터리)

---

## 1. `ui-ux-pro-max` 로컬 검색 및 우선순위 적용 내역

### 1) 실행한 로컬 디자인 인텔리전스 검색 (`scripts/search.py`)
- `--design-system --density 3` (`"specialty coffee roastery subscription cafe artisan"` / `"coffee shop cafe bakery warm editorial" --tokens css`)
- `--domain style` (`"coffee cafe restaurant warm organic"`) → **`Nature Distilled` (`nature-distilled`)** 채택
- `--domain color` (`"coffee cafe roastery artisan"`) → **`Bakery/Cafe`** 시맨틱 팔레트 채택
- `--domain typography` (`"coffee cafe editorial culinary"`) → **`Restaurant Menu`** 페어링 채택
- `--domain landing` (`"subscription ecommerce hero social proof pricing"`) → **`Pricing-Focused Landing` + `Funnel (3-Step)` + `Hero + Testimonials + CTA`** 결합
- `--domain ux` (`"error summary validation"`, `"focus not obscured"`, `"touch target size spacing"`, `"reduced motion animation"`) 및 `--domain icons` (`"decorative icon aria hidden"`)
- `references/quick-reference.md` (§1–§9) 및 `references/pro-rules.md` 체크리스트 최종 점검

### 2) 스타일 & 디자인 토큰 (Hex / CSS Variables)
- **스타일 방향 (`Nature Distilled`)**: 유기적 라운드(`8px/14px/22px/999px`), 부드러운 자연 그림자, 미세한 크래프트 페이퍼 그레인 텍스처(`opacity: 0.045`), 여유로운 섹션 간격(`Density 3/10`, `4px~96px` 4/8px 배수 스케일)
- **시맨틱 컬러 팔레트 (`Bakery/Cafe` + `Nature Distilled` 표면 톤 결합, 전 조합 WCAG 2.1 AA 4.5:1 이상 검증)**:
  - Primary / Ring / Accent: `#92400E` (`--color-primary`, On-Primary `#FFFFFF` 대비 **7.09:1**)
  - Primary Hover / Warm Foreground: `#78350F` (`--color-foreground`, 배경 `#F5F0E1` 대비 **7.96:1**, 카드 `#FFFFFF` 대비 **9.07:1**)
  - Deep Espresso 본문·제목: `#451A03` (`--color-espresso`, 배경 `#F5F0E1` 대비 **13.15:1**, 카드 `#FFFFFF` 대비 **14.98:1**)
  - Secondary: `#B45309` (`--color-secondary`, `#FFFFFF` 대비 **5.02:1**)
  - Background: `#F5F0E1` (`Nature Distilled` Soft Cream) / Warm Highlight `#FEF3C7` (`Bakery/Cafe` Background)
  - Card Surface: `#FFFFFF` / Subtle Paper `#FAF6EC`
  - Muted Foreground: `#475569` (카드 대비 **7.58:1**, 배경 대비 **6.65:1**)
  - Borders: `#D4C4A8` (`Sand Beige`) / `#FDE68A` (`Warm Gold`)
  - Status Olive Badge: `#3F4B21` on `#EEF2E6` (**8.25:1**) / Decorative Accent `#C67B5C` (Terracotta), `#6B7B3C` (Olive)
  - Destructive: `#DC2626` on `#FFFFFF` (**4.83:1**) / Error Surface `#FEF2F2`

### 3) 폰트 페어링 (`Restaurant Menu` + 한글 매칭)
- **Heading**: `Playfair Display SC` (영문 스몰캡스 라벨·메뉴 헤더) + `Noto Serif KR` (한글 세리프 헤딩), `text-wrap: balance` 적용
- **Body**: `Karla` + `Noto Sans KR` (기본 `16px`, `line-height: 1.65`, 본문 최대 폭 `65ch`, 가격·중량·일정에 `font-variant-numeric: tabular-nums` 적용)
- Google Fonts `display=swap` 및 `preconnect` 적용

### 4) 우선순위 UX · 접근성 규칙 반영 (Priority 1 → 9)
- **Accessibility (P1)**: 본문 바로가기 Skip Link, 시맨틱 랜드마크(`<header>/<nav>/<main>/<section>/<footer>`), 순차 헤딩 계층(`h1→h2→h3→h4` 건너뜀 없음), 고대비 포커스 링(`3px solid #92400E`, `outline-offset: 3px`), `scroll-padding-top: 94px`로 고정 헤더 포커스 가림 방지(`focus-not-obscured`), 맛 프로파일 바에 수치 텍스트 병기(`color-not-only`), 이모지 0개·통일된 `stroke-width: 1.75` 인라인 SVG 아이콘 54개(장식용 `aria-hidden="true"`, 일러스트 `role="img"` + `aria-label`).
- **Touch & Interaction (P2)**: 모든 버튼·링크·칩·아코디언·입력 필드에 최소 `44px~48px` 터치 타깃과 `8px+` 간격, `touch-action: manipulation`, `cursor: pointer`, 클릭 시 눌림 피드백(`100ms`).
- **Anti-Patterns 회피**: `Bakery/Cafe` 검색에서 경고된 `Poor food photos` → 커스텀 인라인 SVG 크래프트 원두 봉투·라벨 아트워크로 대체, `Hidden hours` → 매장 영업시간·위치·주간 로스팅/출고 마감 스케줄 전용 섹션으로 투명 공개.
- **Animation & Reduced Motion (P7)**: `prefers-reduced-motion: reduce` CSS·JS 동시 대응(자동 전환 후기 기본 일시정지, 히어로 부유 모션 정지, `scroll-behavior: auto`).
- **Forms & Feedback (P8)**: 모든 필드에 명시적 `<label for>`, 필수 표시, `autocomplete`/`inputmode`, 조기 검증 금지(값 입력 후 `blur` 시 검증, 오류 발생 후 수정 시 즉시 해제), 제출 실패 시 상단 포커스 가능한 Error Summary(`role="alert" tabindex="-1"`) + 각 필드로 이동하는 앵커 링크 + 입력값 유지(`keep-input-on-error`), 제출 버튼 사전 비활성화 금지(전송 중에만 비활성화 + 스피너), 비침해성 `aria-live="polite"` 토스트.

---

## 2. 섹션 구성

1. **Sticky Header & Mobile Drawer**: 브랜드 로고, 5개 섹션 앵커 내비게이션, 단일 Primary CTA, 모바일 포커스 트랩 드로어
2. **Hero Section**: 주간 로스팅 배치 배지, 핵심 가치 제안, 1차/2차 CTA, 3대 신뢰 약속 스트립, 인라인 SVG 원두 봉투 아트워크 & 추출 레시피 트리거
3. **구독 여정 (3-Step Funnel)**: 취향·주기 선택 → 화요일 소량 로스팅·커핑 → 수요일 출고·자유 변경
4. **이달의 로스팅 원두 (Interactive Lineup)**: 5개 취향 필터 칩(`aria-pressed`), 라이브 카운트(`aria-live="polite"`), 4종 원두 카드(커핑 노트·맛 프로파일 바·바로 담기·추출 레시피)
5. **정기구독 플랜 & 맞춤 신청서**: 2주/4주/매장 픽업(10% 할인) 토글, 3단계 플랜 카드(단골 최다 선택 강조), 실시간 구독 요약 카드, WCAG 준수 신청 폼 & 예약 완료 확인 상태
6. **동네 단골 후기 (Accessible Carousel)**: 3개 후기 카드 + 이전/다음/일시정지 컨트롤(호버·포커스·`reduced-motion` 시 자동 정지)
7. **자주 묻는 질문 (FAQ Accordion)**: 4개 핵심 질문 `aria-expanded`/`aria-controls` 아코디언
8. **망원동 로스터리 & 주간 로스팅 일정 + Footer**: 운영 시간, 위치, 화/수 로스팅·출고 타임테이블, 연락처
9. **추출 레시피 `<dialog>` 모달 & Polite Toast**: 네이티브 `showModal()` 포커스 트랩 + ESC/배경 클릭 닫기 + 호출 버튼 포커스 복귀

---

## 3. 인터랙션 요소

- **모바일 메뉴 드로어**: 열기/닫기, ESC 종료, `Tab`/`Shift+Tab` 포커스 트랩, 닫힘 시 토글 버튼 포커스 복귀
- **원두 취향 필터 칩**: 5개 카테고리 즉시 필터링 + 스크린리더용 결과 수 실시간 안내
- **수령 주기/방식 스위처 & 플랜 선택**: 2주 배송 / 4주 배송 / 매장 픽업 전환 시 3개 플랜 가격·월 예상액·배송 주소 필수 여부 및 우측 요약 카드 실시간 동기화
- **원두 카드 → 신청서 연동**: "이 원두로 구독 담기" 클릭 시 취향 라디오 자동 선택 + 토스트 안내 + 신청서 스크롤 이동
- **추출 레시피 네이티브 `<dialog>` 모달**: 원두별 도징/물 온도/추출 시간/로스터 팁 표시 및 모달 내 바로 구독 담기
- **신청 폼 검증 & 예약 시뮬레이션**: `blur`/수정 시 실시간 오류 해제, 실패 시 포커스 이동 Error Summary, 성공 시 확인 패널 전환 및 재수정 지원
- **후기 캐러셀 컨트롤 & FAQ 아코디언**: 키보드 완전 조작 가능

---

## 4. 파일 크기 및 줄 수

- `index.html`: **3,776줄**, **143,691 bytes (140.32 KB)**
  - 검증 결과: 이모지 0개, 누락된 ARIA/Label 참조 ID 0개, `node --check` JS 구문 오류 0건
