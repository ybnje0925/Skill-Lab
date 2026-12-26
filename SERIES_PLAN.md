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
   - **B/C(스킬 적용군)**는 지정된 `C:\Users\choi\.agents\skills\<스킬명>\SKILL.md`만 읽고 적용합니다.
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
    ├── x-thread.md        # X 6~7트윗 스레드 (비교 이미지 훅 + 핵심 3가지)
    └── threads.md         # Threads 대화체 이어쓰기 + 독자 의견 질문
```

---

## 2. 전체 8편 공식 로드맵

| 회차 | 폴더 슬러그 | 비교 스킬 | 상태 | 핵심 볼거리 (Before vs After) |
|---|---|---|---|---|
| **1편** | `01-frontend-design-vs-ui-ux-pro-max` | 스킬 없음 vs `frontend-design` vs `ui-ux-pro-max` | ✅ 완료 | 71줄 원칙형(AI 슬롭 탈피) vs 로컬 DB형(접근성·WCAG AA) UI 3파전 |
| **2편** | `02-frontend-slides` | 스킬 없음 vs `slides` vs `frontend-slides` | ✅ 완료 | 투박한 웹 슬라이드 vs `1920×1080` 고정 16:9 인터랙티브 HTML 발표자료 |
| **3편** | `03-grill-me` | 스킬 없음 vs `grill-me` (`grilling`) | ✅ 완료 | "바로 코딩" vs "시니어 테크리드처럼 엣지케이스 6연타 인터뷰 후 설계·구현" |
| **4편** | `04-humanizer` | 기본 AI 원문 vs `blader/humanizer` vs `epoko77-ai/im-not-ai` | ✅ 완료 | 한국어 3종 원문(기술·후기·마케팅)에 영어 원조 vs 한국어 전용 윤문 스킬 Diff & 6대 AI 티 비교 |
| **5편** | `05-agent-browser` | 소스 검토 vs `vercel-labs/agent-browser` | ✅ 완료 · 순차 검증 | Foood 영수증 QA 6건, 스냅샷 정보 누락과 키보드 포커스 |
| **6편** | `06-hyperframes` | 스킬 없음 vs `HyperFrames` | ✅ 완료 · 단일 세션 | 〈퇴근〉 한글 두 글자로 만든 15초 모션 포스터와 1초 수정 실험 |
| **7편** | `07-verify` | 보리스 처니가 소개한 프로젝트용 `verify` 방식 | 🔎 조사 | 일반 확인 요청과 실제 프로그램 실행을 명시한 스킬의 차이 |
| **8편** | `08-skill-creator` | 스킬 없음 vs 직접 만든 커스텀 스킬 (`skill-creator`) | ⏳ 예정 | 나만의 블로그 글쓰기/한국어 Humanizer 스킬 제작 및 전/후 검증 피날레 |

---

## 3. 회차별 상세 기획안

### 1편. `frontend-design` vs `ui-ux-pro-max` vs 스킬 없음 (UI 3파전) — ✅ 완료
- **공통 프롬프트**: `"동네 스페셜티 로스터리 카페의 원두 정기구독 랜딩페이지 1장 만들어줘"`
- **비교 포인트**: 71줄 원칙형(`frontend-design`)의 시각적 클리셰 탈피 vs 로컬 DB형(`ui-ux-pro-max`)의 접근성(`aria-*`, WCAG AA, 44px 터치 타깃) 바닥 비교.
- **시각 증거**: 데스크톱/모바일 3분할 비교 이미지(`compare-hero-3way.png`, `compare-mobile-3way.png`) + `compare.html`.

### 2편. `frontend-slides` (+ `slides` 보너스 비교, HTML 발표자료)
- **공통 프롬프트**: `"바이브 코딩 입문자를 위한 8장짜리 웹 프레젠테이션을 단일 HTML 파일(index.html)로 만들어줘"`
- **핵심 메커니즘**:
  - `frontend-slides`: 의존성 없는 단일 HTML, `1920×1080` 고정 16:9 무대, 스타일 프리뷰, CSS 모션.
  - `slides`: 전략적 프레젠테이션 구성, 디자인 토큰, 카피라이팅 공식, 차트/레이아웃.
- **보여주는 방식**: 표지 + 본문 슬라이드 3분할 비교 이미지(`compare-ep02-3way.png`) + 키보드 전환 가능한 3분할 `compare.html` + "16:9 비율 유지·모션·가독성" 체크리스트.

### 3편. `grill-me` (Matt Pocock — "코딩 전에 AI한테 탈탈 털려보기")
- **공통 프롬프트**: `"장보기 영수증 찍으면 냉장고 소비기한이랑 레시피 알려주는 앱 만들어줘"`
- **핵심 메커니즘**: `grill-me`(`grilling`)는 바로 코드를 짜지 않고 시니어 테크리드처럼 엣지케이스·결정 트리·실패 모드를 집요하게 반문해 합의를 끌어낸 뒤 스펙을 확정합니다.
- **보여주는 방식**:
  - **대화 흐름 비교 카드**: Before(5초 만에 "네, 만들겠습니다!" 하고 대충 생성) vs After("1+1 행사는 수량 2배인가요? 표시 소비기한과 추정일은 분리하나요?" 등 핵심 질문 시뮬레이션 + 최종 스펙/프로토타입).
  - **엣지케이스 결함 체크리스트**: 두 결과물이 실제로 놓친 엣지케이스 개수(예: 수량×규격, 비식품, 확정/추정 기한 분리, 부분 차감, 만료 재료 레시피 제외 등) 정량 비교 + `compare.html` & 캡처 PNG.

### 4편. `blader/humanizer` vs `epoko77-ai/im-not-ai` — ✅ 완료
- **핵심 포인트**: 영어 원조 단일 규칙형(`blader/humanizer v5.0.2`, 408줄) vs 한국어 전용 풀스택 파이프라인(`epoko77-ai/im-not-ai v2.5.4`, 86패턴 + 197어휘 사전 + Python 정량/게이트 스크립트).
- **실험 구성**: 기본 AI가 쓴 한국어 원문 3편(기술 블로그·성수동 카페 후기·SaaS 마케팅 문구)을 그대로 두고 B(`humanizer`)와 C(`im-not-ai`)가 각각 윤문한 결과를 Diff와 6대 AI 티 패턴·⑥ 날조 여부로 비교.
- **보여주는 방식**: 원고 탭 + 빨간 취소선 / 초록 수정선 Diff 뷰어(`compare.html`) + 요약 비교 PNG(`compare-ep04-3way.png`).

### 5편. agent-browser · 냉장고에 두부가 몇 모 남았을까?
- [공통 요청](episodes/05-agent-browser/mission.md)을 Foood의 로컬 웹 빌드에서 검증했다. 입력창에 나온 영수증 네 줄을 쓰고 인위적인 버그는 추가하지 않았다.
- **방법상 예외** · 한 세션에서 소스 검토를 먼저 기록하고 Vercel Labs CLI 0.45.1에 동봉된 스킬로 브라우저에서 확인했다. 독립 워커와 블라인드 조건은 충족하지 않았다. 스킬 단독 효과에 대한 주장은 하지 않는다.
- [비교 화면](episodes/05-agent-browser/compare.html) · [측정값과 한계](episodes/05-agent-browser/audit.md). 6개 조건과 추가 키보드 문제, 화면 한 곳의 출력량을 구분했다.

### 6편. HyperFrames · 퇴근을 1초 앞당겨 주세요
- 독립 주제인 한글 모션 포스터 〈퇴근〉을 기획했다. [정지 시안 5장](episodes/06-hyperframes/storyboard.html)과 [공통 요청](episodes/06-hyperframes/brief.md)을 준비했다. [원본과 수정본 4편](episodes/06-hyperframes/compare.html)을 완성했다. 같은 세션에서 두 구현을 만들었고 수정 과제를 미리 알고 있었다.
- 직장인의 하루를 15초, 450프레임으로 표현한다. 직접 렌더한 A와 HyperFrames B를 비교하고, 퇴근을 1초 앞당기는 수정에서 다른 구간에 미친 영향을 검사한다. [세부 계획](episodes/06-hyperframes/PLAN.md)

### 7편 후보. 프로젝트별 verify
- [원출처와 제안 실험](episodes/07-verify/RESEARCH.md). 본인 배포 패키지 여부는 미확인. Claude Code 내장 /verify와 프로젝트별 스킬을 구분한다.

### 예비 실험 보관 · `obra/superpowers` (`brainstorming` → `writing-plans` → `tdd`/`test-driven-development`)
- **공통 프롬프트**: `"한국 마트 영수증·주문내역 문자열에서 품목·규격×수량·1+1·비식품을 파싱하는 Python 모듈 만들어줘"`
- **보여주는 방식**: 동일한 숨은 엣지케이스 `pytest` 스위트 통과율 성적표 + 작업 타임라인 비교 + "언제 과하고 언제 필수인지" 결론.

### 8편. `skill-creator` (피날레 — "내 스타일을 스킬로 만들어 비교하기")
- **실험 구성**: 1~7편에서 쌓은 감각으로 나만의 커스텀 스킬(예: 한국어 Humanizer 또는 내 블로그 글쓰기 스킬)을 `skill-creator`로 제작하고 Before/After 검증.
