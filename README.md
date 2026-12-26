# Skill-Lab

[전체 회차와 다음 기획](index.html) · [공식 8편 기획안 · SERIES_PLAN.md](SERIES_PLAN.md)

AI 코딩 에이전트용 스킬(Skill)을 실제로 적용해 비교하고, 실제 렌더링 스크린샷과 코드 실측 수치로 기록하는 실험실입니다.

## 에피소드 목록

루트의 `index.html`을 브라우저에서 열면 완성된 여섯 편을 한눈에 볼 수 있습니다. 각 비교 화면 상단에서 다른 회차로 이동하거나 Skill-Lab 로고를 눌러 전체 목록으로 돌아갈 수 있습니다.

| 번호 | 비교 뷰어 | 비교 대상 | 관찰한 차이 |
| --- | --- | --- | --- |
| EP.01 | [카페 랜딩 페이지](episodes/01-frontend-design-vs-ui-ux-pro-max/compare.html) | 없음 vs `frontend-design` vs `ui-ux-pro-max` | 브랜드 표현과 접근성 구현 방식 |
| EP.02 | [웹 발표자료 8장](episodes/02-frontend-slides/compare.html) | 없음 vs `slides` vs `frontend-slides` | 세로폰 4장 본문이 17.55px, 17.12px, 약 8.94px로 갈렸습니다. |
| EP.03 | [영수증 냉장고 앱](episodes/03-grill-me/compare.html) | 없음 vs `grill-me` (`grilling`) | 2라운드 8문항 인터뷰 전후의 수량·날짜·추천 처리 비교 |
| EP.04 | [AI 글 윤문](episodes/04-humanizer/compare.html) | 기본 원문 vs humanizer vs im-not-ai | 한국어 세 편의 수정 전후 |
| EP.05 | [Foood QA](episodes/05-agent-browser/compare.html) | 소스 검토 vs agent-browser | 검수 수량과 키보드 포커스 실측. [실험 한계](episodes/05-agent-browser/audit.md) |
| EP.06 | [퇴근 모션 포스터](episodes/06-hyperframes/compare.html) | 직접 제작 vs HyperFrames | [15초 포스터와 수정 실험](episodes/06-hyperframes/audit.md) |

## 1편 결과물 바로 열기

- **인터랙티브 3분할 비교 뷰어**: [`episodes/01-frontend-design-vs-ui-ux-pro-max/compare.html`](episodes/01-frontend-design-vs-ui-ux-pro-max/compare.html)
  - 데스크톱 3분할 라이브 미리보기, 390px 모바일 3분할, 스크린샷 비교, 정량 분석표 & 의사결정 가이드를 탭 하나로 전환해 볼 수 있습니다.
- **SNS 바로 업로드용 비교 이미지**:
  - 데스크톱 3파전: [`screenshots/compare-hero-3way.png`](episodes/01-frontend-design-vs-ui-ux-pro-max/screenshots/compare-hero-3way.png)
  - 모바일 3파전: [`screenshots/compare-mobile-3way.png`](episodes/01-frontend-design-vs-ui-ux-pro-max/screenshots/compare-mobile-3way.png)
- **채널별 발행 초안**:
  - 블로그: [`publish/blog.md`](episodes/01-frontend-design-vs-ui-ux-pro-max/publish/blog.md)
  - X 스레드: [`publish/x-thread.md`](episodes/01-frontend-design-vs-ui-ux-pro-max/publish/x-thread.md)
  - Threads: [`publish/threads.md`](episodes/01-frontend-design-vs-ui-ux-pro-max/publish/threads.md)

## 2편 · 웹 발표자료

- [세 자료 함께 넘기기](episodes/02-frontend-slides/compare.html) · [표지와 4장 합본](episodes/02-frontend-slides/screenshots/compare-ep02-3way.png) · [세로폰 합본](episodes/02-frontend-slides/screenshots/compare-mobile-3way.png)
- [A 스킬 없음](episodes/02-frontend-slides/a-no-skill/index.html) · [B slides](episodes/02-frontend-slides/b-slides/index.html) · [C frontend-slides](episodes/02-frontend-slides/c-frontend-slides/index.html)
- [블로그](episodes/02-frontend-slides/publish/blog.md) · [X](episodes/02-frontend-slides/publish/x-thread.md) · [Threads](episodes/02-frontend-slides/publish/threads.md)

## 3편 · 코딩 전 질문의 효과

- [대화·점검 결과와 앱 비교](episodes/03-grill-me/compare.html) · [요약 PNG](episodes/03-grill-me/screenshots/compare-ep03-grill-me.png) · [사전 점검 기준](episodes/03-grill-me/audit.md)
- [A 바로 구현](episodes/03-grill-me/a-no-skill/index.html) · [B 인터뷰 후 구현](episodes/03-grill-me/b-grill-me/index.html) · [모의 기획자와의 인터뷰 원문](episodes/03-grill-me/b-grill-me/interview.md) · [확정 사양](episodes/03-grill-me/b-grill-me/spec.md)
- [블로그](episodes/03-grill-me/publish/blog.md) · [X](episodes/03-grill-me/publish/x-thread.md) · [Threads](episodes/03-grill-me/publish/threads.md)

두 앱의 사진 인식과 날짜는 시연용입니다. 실제 텍스트 입력과 재고 조작으로 검증했습니다.

## 다음 에피소드 추가 규칙

1. [공식 기획안](SERIES_PLAN.md)의 회차와 폴더 이름, 스킬 구성을 따릅니다.
2. 동일 모델·동일 프롬프트로 각 워커를 격리합니다. 대조군은 스킬을 열지 않고 적용군은 지정된 스킬 본문만 읽습니다.
3. 각 비교군에 원본과 `notes.md`를 남깁니다. 캡처와 정량 점검 결과를 대조하고 차이와 한계를 기록합니다.
4. `compare.html`, `screenshots/`의 비교 PNG와 `publish/{blog,x-thread,threads}.md`를 완성한 뒤 목록을 갱신합니다.

`episodes/07-superpowers-plans-tdd/`에는 먼저 실행한 파서 실험 일부만 보관했습니다. [보리스 처니의 verify 방식](episodes/07-verify/RESEARCH.md)을 새 7화 후보로 조사했습니다.
