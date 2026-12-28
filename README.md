# Skill-Lab

[전체 회차와 향후 과제 10종](index.html) · [공식 시리즈 기획안 · SERIES_PLAN.md](SERIES_PLAN.md)

AI 코딩 에이전트용 스킬(Skill)을 실제로 적용해 비교하고, 실제 렌더링 스크린샷과 정량 실측 수치로 기록하는 실험실입니다.

## 완료된 에피소드 (EP.01 ~ EP.08)

루트의 `index.html`을 열면 완료된 8편과 향후 실험 과제 10종(카테고리 필터 지원)을 한눈에 볼 수 있습니다.

| 번호 | 비교 뷰어 | 비교 대상 | 관찰한 실측 차이 |
| --- | --- | --- | --- |
| EP.01 | [카페 랜딩 페이지](episodes/01-frontend-design-vs-ui-ux-pro-max/compare.html) | 없음 vs `frontend-design` vs `ui-ux-pro-max` | 브랜드 표현과 접근성 구현 방식 |
| EP.02 | [웹 발표자료 8장](episodes/02-frontend-slides/compare.html) | 없음 vs `slides` vs `frontend-slides` | 세로폰 4장 본문이 17.55px, 17.12px, 약 8.94px로 갈렸습니다. |
| EP.03 | [영수증 냉장고 앱](episodes/03-grill-me/compare.html) | 없음 vs `grill-me` (`grilling`) | 2라운드 8문항 인터뷰 전후의 수량·날짜·추천 처리 비교 |
| EP.04 | [AI 글 윤문](episodes/04-humanizer/compare.html) | 기본 원문 vs `humanizer` vs `im-not-ai` | 한국어 세 편의 수정 전후 Diff 비교 |
| EP.05 | [Foood QA](episodes/05-agent-browser/compare.html) | 소스 검토 vs `agent-browser` | 검수 수량과 키보드 포커스 실측. [실험 한계](episodes/05-agent-browser/audit.md) |
| EP.06 | [퇴근 모션 포스터](episodes/06-hyperframes/compare.html) | 직접 제작 vs `HyperFrames` | [15초 포스터와 1초 수정 실험](episodes/06-hyperframes/audit.md) |
| EP.07 | [7초 녹음으로 내 목소리 복제하기](episodes/07-qwen3-tts/compare.html) | Edge TTS vs Qwen3-TTS 1.7B | [카페 후기 22.90초 vs 14.43초, 모델명 발음 검증](episodes/07-qwen3-tts/audit.md) |
| EP.08 | [superpowers 설계·계획·TDD 비교](episodes/08-superpowers/compare.html) | 없음 vs `superpowers` | [히든 pytest 32건 A 28/32(87.5%) vs B 25/32(78.1%), 프로덕션 B 1,366줄(-32%)](episodes/08-superpowers/audit.md) |

## 향후 실험 과제 (Backlog 10종)

1. **`taste`** (`Leonxlnx/taste-skill`) — 디자인·UI *(후보 · 신규 추가)*
2. **하이핏 (`Hypit`)** (`hypit-ai/hypit`) — 영상·미디어 *(후보 · 신규 추가)*
3. **포니테일 (`ponytail`)** (`DietrichGebert/ponytail`) — 코딩·아키텍처 *(후보 · 신규 추가)*
4. **`skill-creator`** (Anthropic 공식) — 문서·자동화 / 메타 *(피날레 예정)*
5. **`verify`** (보리스 처니 방식, [사전 조사](episodes/07-verify/RESEARCH.md)) — 코딩·아키텍처 / 검증 *(예정)*
6. **`remotion-best-practices`** (`remotion-dev/skills`) — 영상·미디어 *(후보)*
7. **`vercel-react-best-practices`** (`vercel-labs/agent-skills`) — 디자인·UI / 프론트엔드 *(후보)*
8. **`xlsx` / `pptx` / `pdf`** (오피스 문서 자동화) — 문서·자동화 *(후보)*
9. **`diagnosing-bugs` / `code-review`** (`mattpocock/skills`) — 코딩·아키텍처 / 검증 *(후보)*
10. **`domain-modeling` / `codebase-design`** (`mattpocock/skills`) — 코딩·아키텍처 *(후보)*

## 다음 에피소드 추가 규칙

1. [공식 기획안](SERIES_PLAN.md)의 회차와 폴더 이름, 스킬 구성을 따릅니다.
2. 동일 모델·동일 프롬프트로 각 워커를 격리합니다. 대조군은 스킬을 열지 않고 적용군은 지정된 스킬 본문만 읽습니다.
3. 각 비교군에 원본과 `notes.md`를 남깁니다. 캡처와 정량 점검 결과를 대조하고 차이와 한계를 기록합니다.
4. `compare.html`, `screenshots/`의 비교 PNG와 `publish/{blog,x-thread,threads}.md`를 완성한 뒤 목록을 갱신합니다.
5. 개인 음성 원본(`**/voice_private/`)은 `.gitignore`와 `.vercelignore`로 영구 제외합니다.
