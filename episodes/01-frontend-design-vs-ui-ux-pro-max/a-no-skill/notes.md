# Worker A — Baseline (No-Skill) 작업 노트

- **skills_used**: `none (baseline)`
- **출력 파일**: `D:\블로그\바이브 코딩\Skill-Lab\episodes\01-frontend-design-vs-ui-ux-pro-max\a-no-skill\index.html`

## 브랜드 & 비주얼 구성
- **브랜드명**: 온기 로스터스 (`ONGI ROASTERS`) — 서울 성수동 골목의 소량 배치 스페셜티 로스터리 카페 콘셉트
- **컬러 팔레트 (HEX)**
  - 배경 (Cream / Sand / Card): `#FAF7F2`, `#F2ECE1`, `#FFFFFF`
  - 텍스트 (Primary / Secondary / Muted): `#231915`, `#4A372D`, `#6E5E55`
  - 포인트 (Terracotta Accent / Hover / Soft): `#C46D3B`, `#A8582B`, `#F7E8DE`
  - 신선 로스팅 배지 (Botanical Green / Soft): `#3F6A4E`, `#E5F0E8`
  - 테두리 & 푸터 다크: `#E4DACB`, `#1D1511`
- **폰트 패밀리**
  - 제목(Serif): `Noto Serif KR` (Google Fonts CDN, fallback `Georgia, serif`)
  - 본문(Sans): `Pretendard` (jsDelivr CDN, fallback `-apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif`)
- **비주얼 에셋**: 외부 이미지 URL 없이 인라인 SVG(로고 마크, 히어로 원두 봉투·핸드드립 일러스트, 4종 원두 패키지 아이콘, 특징 아이콘)와 CSS 그라데이션·컴포넌트로 구성

## 섹션 구성
1. 상단 프로모션 공지 바 (첫 구독 3,000원 할인 + 드립백 2종, 매장 픽업 안내)
2. 스티키 헤더 & 모바일 내비게이션 드로어
3. 히어로 섹션 (실시간 다음 화요일 로스팅/출고 일정 배지, 핵심 지표 3종, 인라인 SVG 패키지 일러스트)
4. 로스터리 철학 (`WHY ONGI ROASTERS` — 소량 배치 로스팅, SCA 85+ 생두, 유연한 구독 관리)
5. 30초 원두 취향 진단 (`TASTE FINDER`)
6. 이달의 로스팅 원두 라인업 (4종 카드 + 산미/바디 미터)
7. 정기구독 플랜 & 실시간 가격 계산기 (4단계 옵션 + 스티키 요약 카드)
8. 구독 진행 프로세스 3단계 (`HOW IT WORKS`)
9. 구독자 후기 3선 (`CUSTOMER STORIES`)
10. 자주 묻는 질문 아코디언 (`FAQ`)
11. 하단 전환 배너 & 오프라인 로스터리 푸터 + 정기구독 신청 모달 / 토스트 알림

## 구현한 인터랙션 요소
- **동적 로스팅 일정 계산**: 현재 날짜 기준으로 다음 화요일 로스팅·수요일 출고 날짜 자동 표시
- **모바일 햄버거 메뉴 토글**: 반응형 내비게이션 열기/닫기 및 앵커 클릭 시 자동 닫힘
- **30초 원두 취향 진단**: 추출 방식·선호 향미·카페인 여부 선택에 따라 실시간 원두 추천 갱신 및 '이 원두로 구독 플랜 적용하기' 원클릭 연동
- **이달의 원두 카테고리 필터**: 전체 / 싱글오리진 / 시그니처 블렌드 / 디카페인 탭 필터링
- **실시간 정기구독 가격 계산기**: 원두·용량(200g/400g/1kg)·배송 주기(매주 15% / 2주 10% / 4주 5% 할인)·분쇄도 선택 시 정가, 할인가, 1잔당 단가 즉시 반영
- **FAQ 아코디언**: 단일 펼침/접힘 부드러운 높이 전환
- **구독 신청 모달 & 폼 검증 + 토스트 알림**: 선택한 구성과 첫 배송 3,000원 할인가 요약 표시, 신청 완료 뷰 전환 및 ESC/배경 클릭 닫기

## 파일 크기 및 줄 수
- `index.html`: **80,372 bytes (약 78.5 KB)** / **2,406 lines** (UTF-8, 인라인 JS `node --check` 통과)
