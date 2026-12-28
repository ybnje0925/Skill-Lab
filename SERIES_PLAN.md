# Skill-Lab 공식 시리즈 기획안 (`SERIES_PLAN.md`)

> **이 파일은 `Skill-Lab` 프로젝트의 단일 기준 문서(Source of Truth)입니다.**  
> 앞으로 새로운 에피소드를 제작하는 모든 세션과 워커는 반드시 이 기획안의 **에피소드 번호·스킬 구성·공정성 규칙·산출물 포맷**을 기준으로 진행합니다.

---

## 1. 시리즈 콘셉트 & 공통 포맷

- **시리즈 가제**: **〈스킬 하나 켰을 뿐인데〉 — AI 에이전트 스킬 Before / After 실험실**
- **목적**: 유명한 AI 에이전트 스킬(`SKILL.md`)을 실제로 적용해 **스킬 없음(Baseline) vs 스킬 적용(With-Skill)** 산출물을 공정하게 비교해 공부하고, **블로그 · X · Threads** 3채널 콘텐츠로 발행

### 공정성 3원칙 (모든 에피소드 필수)
1. **동일 모델 · 동일 프롬프트 · 완전 격리 실행**:
   - 각 비교군(A/B/C)은 형제 폴더를 보지 않는 독립 워커(또는 격리된 서브에이전트)로 실행합니다.
   - **A(스킬 없음 대조군)**는 어떤 `SKILL.md`도 열람하지 않습니다.
   - **B/C(스킬 적용군)**는 지정된 스킬 문서(`SKILL.md`)만 읽고 적용합니다.
2. **실제 원문 프롬프트 공개**: 독자도 그대로 재현할 수 있게 공통 프롬프트를 고정합니다.
3. **장점 + 한계/오버엔지니어링까지 솔직 기록**: 실제 렌더링 스크린샷 육안 검수·정량 수치·결함을 숨기지 않고 원고와 비교표에 반영합니다.

### 에피소드별 표준 폴더 & 3채널 산출물
```text
episodes/<NN>-<slug>/
├── a-no-skill/            # 대조군 산출물 + notes.md
├── b-<skill-name>/        # 스킬 적용군 1 산출물 + notes.md
├── c-<skill-name>/        # (3파전일 때) 스킬 적용군 2 산출물 + notes.md
├── screenshots/           # 실제 렌더링 캡처 + SNS 업로드용 합본 비교 PNG
├── compare.html           # 2~3분할 라이브 비교 뷰어 + 정량 감사표 + 장단점 결론
└── publish/
    ├── blog.md            # 블로그 본문 (원리 해부 + 비교표 + 스크린샷 + 한계)
    ├── x-thread.md        # X 스레드 (핵심 수치 + 비교 포인트)
    └── threads.md         # Threads 대화체 이어쓰기 + 독자 의견 질문
```

---

## 2. 완료된 공식 에피소드 (EP.01 ~ EP.08)

| 회차 | 폴더 슬러그 | 비교 스킬 | 상태 | 핵심 실측 결과 (Before vs After) |
|---|---|---|---|---|
| **1편** | `01-frontend-design-vs-ui-ux-pro-max` | 스킬 없음 vs `frontend-design` vs `ui-ux-pro-max` | ✅ 완료 | 71줄 원칙형(AI 슬롭 탈피) vs 로컬 DB형(접근성·WCAG AA) UI 3파전 |
| **2편** | `02-frontend-slides` | 스킬 없음 vs `slides` vs `frontend-slides` | ✅ 완료 | 세로폰 4장 본문 글자 크기 17.55px vs 17.12px vs 약 8.94px 실측 비교 |
| **3편** | `03-grill-me` | 스킬 없음 vs `grill-me` (`grilling`) | ✅ 완료 | 2라운드 8문항 인터뷰 전후 영수증 냉장고 앱 수량·소비기한·추천 비교 |
| **4편** | `04-humanizer` | 기본 AI 원문 vs `blader/humanizer` vs `epoko77-ai/im-not-ai` | ✅ 완료 | 한국어 3종 원문(기술·후기·마케팅)에 영어 원조 vs 한국어 전용 윤문 Diff 비교 |
| **5편** | `05-agent-browser` | 소스 검토 vs `vercel-labs/agent-browser` | ✅ 완료 · 순차 검증 | Foood 영수증 QA 6건, 스냅샷 정보 누락과 키보드 포커스 실측 |
| **6편** | `06-hyperframes` | 직접 제작 vs `HyperFrames` | ✅ 완료 · 단일 세션 | 〈퇴근〉 한글 15초 모션 포스터(450프레임)와 1초 앞당기기 수정 실험 |
| **7편** | `07-qwen3-tts` | Edge TTS vs Qwen3-TTS 1.7B | ✅ 완료 | 6.66초 전처리 음성 복제 블라인드 테스트 — 카페 후기 22.90초 vs 14.43초, 모델명 발음 오독 검증 |
| **8편** | `08-superpowers` | 스킬 없음 vs `superpowers` (`brainstorming`→`writing-plans`→`TDD`→`verification`) | ✅ 완료 · 완전 격리 | 한국 마트 영수증 파서 히든 `pytest` 32건: A 28/32(87.5%, 392초, 프로덕션 2,015줄) vs B 25/32(78.1%, 570초, 프로덕션 1,366줄·자체 테스트 135개) |

---

## 3. 향후 실험 과제 (Upcoming Backlog · 10종)

> 아래 10개 과제는 루트 `index.html`의 **향후 실험 과제** 섹션과 100% 동기화됩니다. 신규 후보(`taste`, `Hypit`, `ponytail`)는 로컬에 설치하지 않고 공식 출처와 실험 주제를 먼저 등록했습니다.

| # | 스킬 / 도구 | 공식 출처 | 카테고리 | 상태 | 핵심 포인트 & 예상 실험 주제 |
|---:|---|---|---|---|---|
| 1 | **`taste`** (`design-taste-frontend`) | `Leonxlnx/taste-skill` | 디자인·UI | 후보 · 신규 추가 | AI 슬롭(뻔한 보라 그라디언트·획일적 카드)을 걷어내는 디자인 감각 규칙 + 실제 브라우저 시각 검수 루프. 랜딩페이지 3파전(없음 vs `taste` vs `frontend-design`). |
| 2 | **하이핏 (`Hypit`)** | `hypit-ai/hypit` | 영상·미디어 | 후보 · 신규 추가 | 바이럴 영상 스타일 복제 및 워드 앵커(`.svml`) 기반 Video-as-Code 에이전트 스킬. 15초 숏폼 싱크·수정 속도 비교. |
| 3 | **포니테일 (`ponytail`)** | `DietrichGebert/ponytail` | 코딩·아키텍처 | 후보 · 신규 추가 | “게으른 시니어 개발자” 철학으로 과잉 구현·불필요한 추상화·토큰 낭비를 줄이는 미니멀 코딩 스킬(`full`/`lite`/`ultra`, `/ponytail-review`). EP.08 영수증 파서 리매치(`superpowers` vs `ponytail`). |
| 4 | **`skill-creator`** | Anthropic 공식 (`anthropics/skills`) | 문서·자동화 / 메타 | 피날레 예정 | 나만의 커스텀 스킬 설계·제작·eval 벤치마크 검증. 내 블로그 문체·검수 스킬 제작 및 Before/After 비교. |
| 5 | **`verify`** | 보리스 처니 방식 ([사전 조사](episodes/07-verify/RESEARCH.md)) | 코딩·아키텍처 / 검증 | 예정 | 프로젝트별 실제 실행·자가 검증 루프 스킬(조사 완료). 소스 검토 vs 프로젝트별 실행 검증 버그 포착률 비교. |
| 6 | **`remotion-best-practices`** | `remotion-dev/skills` | 영상·미디어 | 후보 | React/TSX 코드 기반 영상 제작, EP.06 HyperFrames와 15초 모션 포스터 리매치 후보. |
| 7 | **`vercel-react-best-practices`** | `vercel-labs/agent-skills` | 디자인·UI / 프론트엔드 | 후보 | React·Next.js 워터폴 제거·번들·렌더 성능 최적화 실측 비교. |
| 8 | **`xlsx` / `pptx` / `pdf`** | Anthropic 공식 (`anthropics/skills`) | 문서·자동화 | 후보 | 수식 오류 0건 엑셀 재무모델·발표자료·PDF 자동 생성 및 수식/레이아웃 검수 비교. |
| 9 | **`diagnosing-bugs` / `code-review`** | `mattpocock/skills` | 코딩·아키텍처 / 검증 | 후보 | 추측 대신 재현·로그 기반 근본 원인 디버깅 & PR 양축(표준+스펙) 코드 리뷰 결함 탐지율 비교. |
| 10 | **`domain-modeling` / `codebase-design`** | `mattpocock/skills` | 코딩·아키텍처 | 후보 | 용어집(`GLOSSARY.md`)·ADR 기반 도메인 경계 및 깊은 모듈 설계의 요구사항 변경 내성 비교. |

---

## 4. 완료 회차별 상세 기록

### 1편. `frontend-design` vs `ui-ux-pro-max` vs 스킬 없음 — ✅ 완료
- **공통 프롬프트**: `"동네 스페셜티 로스터리 카페의 원두 정기구독 랜딩페이지 1장 만들어줘"`
- **산출물**: `episodes/01-frontend-design-vs-ui-ux-pro-max/compare.html`

### 2편. `slides` vs `frontend-slides` vs 스킬 없음 — ✅ 완료
- **공통 프롬프트**: `"바이브 코딩 입문자를 위한 8장짜리 웹 프레젠테이션을 단일 HTML 파일(index.html)로 만들어줘"`
- **산출물**: `episodes/02-frontend-slides/compare.html`

### 3편. `grill-me` (`grilling`) vs 스킬 없음 — ✅ 완료
- **공통 프롬프트**: `"장보기 영수증 찍으면 냉장고 소비기한이랑 레시피 알려주는 앱 만들어줘"`
- **산출물**: `episodes/03-grill-me/compare.html`

### 4편. `blader/humanizer` vs `epoko77-ai/im-not-ai` — ✅ 완료
- **핵심 포인트**: 영어 원조 단일 규칙형(`humanizer v5.0.2`) vs 한국어 전용 풀스택 파이프라인(`im-not-ai v2.5.4`) Diff 비교.
- **산출물**: `episodes/04-humanizer/compare.html`

### 5편. `agent-browser` · Foood 영수증 QA — ✅ 완료 · 순차 검증
- **산출물**: `episodes/05-agent-browser/compare.html`, `episodes/05-agent-browser/audit.md`

### 6편. `HyperFrames` · 〈퇴근〉 모션 포스터 — ✅ 완료 · 단일 세션
- **산출물**: `episodes/06-hyperframes/compare.html`, `episodes/06-hyperframes/audit.md`

### 7편. `Qwen3-TTS 1.7B` vs `Edge TTS` · 내 목소리 클론 — ✅ 완료
- **핵심 실측**: 8.17초 원본에서 전처리한 6.66초 음성으로 클론 생성. 카페 후기 22.90초(Edge) vs 14.43초(Qwen), 정보 설명 트랙의 `Qwen3` 모델명 발음 오독을 원문 그대로 기록. 원본 음성(`voice_private/`)은 `.gitignore` 및 `.vercelignore`로 격리.
- **산출물**: `episodes/07-qwen3-tts/compare.html`, `episodes/07-qwen3-tts/audit.md`, `skills/qwen3-voice-clone/SKILL.md`

### 8편. `superpowers` (`brainstorming` → `writing-plans` → `TDD` → `verification-before-completion`) — ✅ 완료 · 완전 격리
- **공통 프롬프트**: `"한국 마트 영수증·주문내역 문자열에서 품목·규격×수량·1+1·비식품을 파싱하는 Python 모듈 만들어줘"`
- **실행 조건**: 동일 모델 `Gemini 4 Neon (High)`, 완전 격리 워커 A/B, Phase 1 산출물 코드 사후 무변경, 공용 히든 `pytest` 32케이스(64실행) 채점.
- **핵심 실측**:
  - A(스킬 없음): 28/32 통과(87.5%), 4실패, 392초(6분 32초), 7파일 2,358줄(프로덕션 2,015줄·최대 `parser.py` 822줄, 테스트 15건).
  - B(`superpowers`): 25/32 통과(78.1%), 7실패, 570초(9분 30초), 15파일 2,541줄(프로덕션 1,366줄·최대 `classifier.py` 328줄, 테스트 135건, 설계/계획 문서 496줄).
  - 핵심 교훈: TDD와 설계 문서는 설계 안의 요구사항과 모듈 유지보수성을 강력히 지켜주지만, 초기 설계서(`design.md`)에서 빠진 현실 포맷(POS/온라인 2줄 분리, `1L+200ml`, `카드결제` 푸터)은 135개 테스트가 전부 통과해도 막지 못한다.
- **산출물**: `episodes/08-superpowers/compare.html`, `episodes/08-superpowers/audit.md`, `episodes/08-superpowers/metrics.json`, `episodes/08-superpowers/tests/test_hidden_receipts.py`, `episodes/08-superpowers/publish/{blog,x-thread,threads}.md`

---

## 5. 보관 중인 예비 폴더 (메인 완료 목록 미노출)
- `episodes/07-verify/`: 보리스 처니 방식 `verify` 사전 조사 문서 보관 (`RESEARCH.md`, Backlog 5번 연결).
- `episodes/07-superpowers-plans-tdd/`: 초기 예비 실험 보관 폴더(삭제하지 않고 보존, 정식 EP.08은 `episodes/08-superpowers/`로 발행).
