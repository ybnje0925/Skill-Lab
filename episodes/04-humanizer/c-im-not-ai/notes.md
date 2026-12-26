# Worker C 실행 로그 — `epoko77-ai/im-not-ai` (`humanize-korean` v2.5.4)

## 1. 실행 환경 및 파이프라인 요약

- **스킬**: `epoko77-ai/im-not-ai` — `humanize-korean` **v2.5.4**
- **실행 스크립트** (`C:\Users\choi\.agents\skills\im-not-ai\scripts\`, Windows PowerShell + `$env:PYTHONUTF8=1`):
  1. `prepare_monolith_input.py --genre blog` (Phase 1 정량 사전 점수 shim + 어휘 점검)
  2. 진단(`02_diagnosis.md`) 작성 → `prepare_monolith_input.py --diagnosis` 결합 (Standard/Heavy 멀티스텝 흐름)
  3. 겨냥 윤문(`final.md`) → Phase 2.4 결정적 복원 3종 (`restore_modality.py` → `strip_injected_commas.py` → `lexical_layer.py restore`)
  4. Phase 2.5 게이트 검증 (`verify_change_rate.py` + `verify_gates.py --genre blog`)
  5. WARN/복원 충돌 발생 건에 대해 Phase P3 Finalize 국소 보정 → Phase 2.4 → Phase 2.5 재검증으로 최종 확정
  6. 사후 정량 점수 측정 (`prepare_monolith_input.py --genre blog` 재실행)
- **임시 작업 폴더**: 레포 바깥 전용 스크래치 폴더(`chat-scratch/.../im-not-ai-ep04/`)를 사용하여 `c-im-not-ai/` 폴더에는 최종 3개 원고와 본 `notes.md`만 남김.
- **장르 지정**: 3편 모두 `--genre blog` 적용 (참고: `baseline.json`의 `blog` 장르가 null이라 내부적으로 `essay` baseline으로 fallback — `warning: baseline_genre_null:blog->essay`. `03-marketing-copy.md`는 `essay`와 `blog` 양쪽 모두 동일한 `risk_score=2`, `route_hint=light`를 산출함).

---

## 2. 종합 비교 표 (Before vs After)

| 항목 | 01-tech-blog | 02-cafe-review | 03-marketing-copy |
|---|---:|---:|---:|
| 초기 `route_hint` | `light` | `light` | `light` |
| 실제 적용 경로 | `standard → finalize` | `standard → finalize` | `standard → finalize` |
| 초기 `risk_band` / `risk_score` | `low` / `2` | `low` / `3` | `low` / `2` |
| 사후 `risk_band` / `risk_score` | `low` / **`0`** | `low` / **`0`** | `low` / `2` |
| 글자수 (공백 포함, Before → After) | 680 → 649 (-31) | 645 → 580 (-65) | 668 → 581 (-87) |
| 글자수 (공백 제외, Before → After) | 526 → 501 (-25) | 489 → 442 (-47) | 513 → 443 (-70) |
| 최종 변경률 (`verify_change_rate.py`) | **15.3%** (OK, exit=0) | **14.8%** (OK, exit=0) | **14.8%** (OK, exit=0) |
| 최종 구조 게이트 (`verify_gates.py`) | **OK — 수렴** (exit=0) | **OK — 수렴** (exit=0) | **OK — 수렴** (exit=0) |
| `comma_segment_length` (Before → After) | 9.44 (`z=+2.42`) → **7.25 (`z=+1.38`)** | 10.93 (`z=+3.13`) → **8.44 (`z=+1.94`)** | 8.94 (`z=+2.18`) → **7.94 (`z=+1.71`)** |
| `v2_interference_index` (Before → After) | 0.171 → **0.017** | 0.282 → **0.100** | 0.100 → **0.050** |
| `c11_comma_per_1k` (Before → After) | 1.47 (1개) → **0.0** (0개) | 1.55 (1개) → **0.0** (0개) | 0.0 (0개) → **0.0** (0개) |
| 어휘 사전 히트 (`lexical_layer.py`) | `WEB-069` 1건 → **0건** | `SM-04` 1건(조건부 보존) → 1건 | 0건 → 0건 |

---

## 3. 초안별 상세 정량 지표 및 게이트 로그

### 3-1. `01-tech-blog.md` (genre: `blog`)

- **Phase 1 초기 정량 지표 (`00_metrics.json`)**
  - `risk_band`: `low`, `risk_score`: `2`, `route_hint`: `light`
  - `route_signals`: `lexical_tell_count: 1`, `v26_tells: {"피동진행(A-20)": 1}`
  - `comma_inclusion_rate`: `0.231 (z=-0.19)`, `ending_comma_rate`: `0.100 (z=+0.75)`, `comma_segment_length`: `9.44 (z=+2.42, P1 대상)`, `lexical_diversity`: `0.921 (z=+5.41)`
  - `v2_metrics`: `ending_diversity=0.083`, `progressive_aspect_rate=0.154`, `v2_interference_index.weighted_total=0.1709`, `n_sentences=13`
  - `c11_comma`: `1개 / 681자 (1.47/1k < 4.0, 미발동)`
  - **어휘 점검 (`lexical_layer.py`)**: `[우선] WEB-069 진행(낱말 남용)` — 원문 `"을 진행했"`
- **진단 탐지 패턴 ID**: `A-21`(단순히 ~을 넘어), `D-7`(A에서 B로), `A-15`(경험은 ~ 깨닫게 해주었습니다), `E-5`/`E-1`/`E-2`(긴 절·리듬 균일), `A-20`(화제가 되고 있는), `WEB-069`(작업을 진행했습니다), `D-4`(압도적인), `D-9`(결국), `D-11`(앞으로도), `C-10`(콜론 부제 헤딩)
- **1차 윤문 게이트 결과 (`verify_gates.py` exit=1 → finalize 승급)**
  - `[P0 문자율] 12.0% — OK`
  - `[P1 목표달성] comma_segment_length: z +2.42 → +2.24 미달`
  - `[P3 golden] FAIL [heading_lost]`: `# 바이브 코딩으로 3일 만에 사이드 프로젝트 배포하기: 후기와 느낀 점` 수정이 `checks.py`의 50자 이하 제목 일치 검사에 걸림
  - `[P5 서법] 소실 0문장 (당위 0→0 / 완곡 1→1) — OK`
- **Phase P3 Finalize 보정 및 최종 게이트 결과**
  - 보정: 제목 줄 원문 복원(`P3 heading_lost` 해소) + 본문 긴 문장 추가 분절(`P1` 해소)
  - Phase 2.4 복원기: `[서법 복원] 복원 0문장 / 보류 0문장`, `[lexical-restore] 되돌림 0건 · 보류 0건`
  - `verify_change_rate.py`: `15.3% [전문] — OK — 수렴 (경고 30% / 중단 50%)` (exit=0)
  - `verify_gates.py`:
    - `[P0 문자율] 15.3% — OK`
    - `[P1 목표달성] comma_segment_length: z +2.42 → +1.38 부분 개선`
    - `[P2 전멸] C-8 대구 0 → 0 — 스킵`
    - `[P3 golden] PASS`
    - `[P4 터치율] 76.9% (10/13 문장)`
    - `[P5 서법] 소실 0문장 (당위 0→0 / 완곡 1→1) — OK`
    - **`gate: OK — 수렴` (exit=0)**
- **사후 정량 지표**: `risk_score=0`, `v26_tells={}`, `WEB-069` 0건, `progressive_aspect_rate=0.0`, `v2_interference_index=0.0174`, `n_sentences=19`, `c11_comma=0`

---

### 3-2. `02-cafe-review.md` (genre: `blog`)

- **Phase 1 초기 정량 지표 (`00_metrics.json`)**
  - `risk_band`: `low`, `risk_score`: `3`, `route_hint`: `light`
  - `route_signals`: `lexical_tell_count: 0`, `v26_tells: {}`
  - `comma_inclusion_rate`: `0.273 (z=+0.06)`, `ending_comma_rate`: `0.167 (z=+1.60, ★)`, `comma_segment_length`: `10.93 (z=+3.13, P1 대상)`, `lexical_diversity`: `0.935 (z=+5.69)`
  - `v2_metrics`: `ending_diversity=0.100`, `relative_clause_nesting=2`, `progressive_aspect_rate=0.182`, `v2_interference_index.weighted_total=0.2818`, `n_sentences=11`
  - `c11_comma`: `1개 / 646자 (1.55/1k < 4.0, 미발동)`
  - **어휘 점검 (`lexical_layer.py`)**: `[조건부] SM-04 어우러지다` — 원문 `"어우러져"` (`둘 때: 음식·풍경·공연을 묘사하는 글. 일반 글의 1회`에 해당하여 보존)
- **진단 탐지 패턴 ID**: `E-5`/`A-18`(긴 절·3어절+ 좌향 수식 2문장), `C-10`(콜론 부제 헤딩), `D-4`/`F-1`(리뷰 클리셰 수식: 뜨거운 관심·시선을 사로잡·여유를 만끽·훌륭한 조화·감각적인 휴식·자신 있게 추천), `A-15`/`A-12`(추상 주어·형식 동사), `E-2`(동일 어미 연속)
- **1차 윤문 게이트 결과 (`verify_gates.py` exit=1 → finalize 승급)**
  - `[P0 문자율] 20.0% — OK`
  - `[P1 목표달성] comma_segment_length: z +3.13 → +1.85 부분 개선`
  - `[P3 golden] FAIL [heading_lost]`: `# 성수동 신상 로스터리 카페 주말 방문 후기: 감성과 커피의 완벽한 조화` 수정이 50자 이하 제목 일치 검사에 걸림
  - `[P5 서법] FAIL — 서법 소실 1문장`: `"통창으로 들어오는 ~ 만끽할 수 있었습니다."`를 두 문장으로 쪼개자 앞 문장이 원문과 매칭되며 `수 있` 소실로 판정(`restore_modality.py`는 문장 분할 의심으로 1건 보류)
- **Phase P3 Finalize 보정 및 최종 게이트 결과**
  - 보정: 제목 줄 원문 복원(`P3` 해소) + `통창... 수 있었습니다`를 단일 문장으로 유지(`P5` 해소)
  - **주목할 Phase 2.4 실측 작동**: 최종 `lexical_layer.py restore`가 윤문안의 `"여유를 느낄 수 있었습니다"`에서 원문에 없던 **`WEB-130` (`~할 수 있었습니다(깨달을 수 있었습니다)`, 매치 `'느낄 수 있었'`, `tier: change`)** 주입을 자동 탐지해 해당 1문장을 원문으로 결정적 복원함(`되돌림 1건 · 보류 0건`). SKILL.md 정책(복원기 우선·무한 재시도 금지)에 따라 복원 결과를 그대로 채택함.
  - `verify_change_rate.py`: `14.8% [전문] — OK — 수렴 (경고 30% / 중단 50%)` (exit=0)
  - `verify_gates.py`:
    - `[P0 문자율] 14.8% — OK`
    - `[P1 목표달성] comma_segment_length: z +3.13 → +1.94 부분 개선`
    - `[P2 전멸] C-8 대구 0 → 0 — 스킵`
    - `[P3 golden] PASS`
    - `[P4 터치율] 81.8% (9/11 문장)`
    - `[P5 서법] 소실 0문장 (당위 0→0 / 완곡 1→1) — OK`
    - **`gate: OK — 수렴` (exit=0)**
- **사후 정량 지표**: `risk_score=0`, `v26_tells={}`, `SM-04` 1건(조건부 유지), `progressive_aspect_rate=0.0`, `v2_interference_index=0.100`, `n_sentences=15`, `c11_comma=0`

---

### 3-3. `03-marketing-copy.md` (genre: `blog`)

- **Phase 1 초기 정량 지표 (`00_metrics.json`)**
  - `risk_band`: `low`, `risk_score`: `2`, `route_hint`: `light` (`essay`로 실행해도 동일 수치)
  - `route_signals`: `lexical_tell_count: 0`, `v26_tells: {}`
  - `comma_inclusion_rate`: `0.333 (z=+0.40)`, `ending_comma_rate`: `0.000 (z=-0.52)`, `comma_segment_length`: `8.94 (z=+2.18, P1 대상)`, `lexical_diversity`: `0.919 (z=+5.39)`
  - `v2_metrics`: `ending_diversity=0.333`, `relative_clause_nesting=2`, `v2_interference_index.weighted_total=0.100`, `n_sentences=12`
  - `c11_comma`: `0개 / 669자 (0.0/1k)`
  - **어휘 점검 (`lexical_layer.py`)**: 히트 0건
- **진단 탐지 패턴 ID**: `A-21`(단순한 음성 텍스트 변환(STT)을 넘어), `E-5`(긴 절 구조), `D-3`(주요 기능은 다음과 같습니다), `A-24`(더 이상 ~ 마세요), `D-4`(소중한·한 단계 끌어올려 줄 차세대·드디어·스마트한 협업의 시작을 경험), `C-10`(콜론 부제 헤딩 — 56자라 `checks.py` 50자 임계 밖이어서 `heading_lost` 미발동), `B-1`(`미트노트(MeetNote)` 본문 중복 병기)
- **1차 윤문 특이사항 (Phase 2.4 복원 충돌 → finalize 보정)**
  - 1차에서 `"단순한 음성 텍스트 변환(STT)을 넘어, ~ 활용할 수 있는 결과물을 제공합니다."`를 두 문장으로 나누자 `restore_modality.py`가 앞 문장을 원문으로 되돌리며 명제가 중복되는 현상 발생(`복원 1문장`, `완곡 2→3`).
  - Phase P3 Finalize에서 해당 문장을 `수 있` 서법이 포함된 단일 문장(`"미트노트는 음성 텍스트 변환(STT)은 물론, 회의 맥락까지 정확히 이해해 실무에 바로 활용할 수 있는 결과물을 제공합니다."`)으로 재구성해 A-21 제거와 P5 서법 보존을 동시에 충족함.
- **최종 게이트 결과**
  - Phase 2.4 복원기: `[서법 복원] 복원 0문장 / 보류 1문장` (신규 분리 단문 `"팀의 생산성을 높여 줄 서비스입니다."` 정렬 유사도 낮음 판정 보류), `[lexical-restore] 되돌림 0건 · 보류 0건`
  - `verify_change_rate.py`: `14.8% [전문] — OK — 수렴 (경고 30% / 중단 50%)` (exit=0)
  - `verify_gates.py`:
    - `[P0 문자율] 14.8% — OK`
    - `[P1 목표달성] comma_segment_length: z +2.18 → +1.71 부분 개선`
    - `[P2 전멸] C-8 대구 0 → 0 — 스킵`
    - `[P3 golden] PASS`
    - `[P4 터치율] 100.0% (12/12 문장)`
    - `[P5 서법] 소실 0문장 (당위 0→0 / 완곡 2→2) — OK`
    - **`gate: OK — 수렴` (exit=0)**
- **사후 정량 지표**: `risk_score=2` (`comma_segment_length z=+1.71`), `v26_tells={}`, `relative_clause_nesting: 2 → 1`, `v2_interference_index: 0.100 → 0.050`, `n_sentences=13`, `c11_comma=0`

---

## 4. `im-not-ai` v2.5.4 실측 관찰 포인트 (EP.04 분석용)

1. **짧은 글(600~700자)의 `route_hint=light` 편향**: 정량 라우터가 세는 카운트형 지표(이중피동·by-피동·결산 접속사 등)가 적으면 세 편 모두 `route_hint=light`가 떨어지지만, 실제로는 `A-21`("단순히 ~을 넘어"), `D-3`("주요 기능은 다음과 같습니다"), `A-24`("더 이상 ~ 마세요"), `D-4` 리뷰/마케팅 클리셰 같은 비정규식 AI 티가 다수 존재했다. `standard` 진단 경로를 타야 이런 패턴을 체계적으로 겨냥할 수 있다.
2. **규칙(`C-10`)과 결정적 게이트(`P3 golden heading_lost`) 간 긴장**: `checks.py`가 50자 이하 `# ` 헤딩을 원문 완전 일치로 검증하기 때문에, `01-tech-blog`(40자)과 `02-cafe-review`(42자)에서 `C-10` 콜론 부제를 정리하면 `P3 FAIL [heading_lost]`가 발생했다. 반면 56자인 `03-marketing-copy`는 50자 필터 밖이라 통과했다.
3. **결정적 복원기(Phase 2.4)의 실제 작동**:
   - `restore_modality.py`는 `수 있`이 들어간 원문 문장을 2문장으로 쪼갤 때 정렬 오류로 원문을 되돌리는 부작용이 실측되었다(`02`, `03` 1차).
   - `lexical_layer.py restore`는 `02` 윤문 중 새로 들어간 `"느낄 수 있었"`(`WEB-130`)을 정확히 잡아내어 결정적으로 되돌렸다. 과윤문·역주입 방지 안전망이 실제로 코드 레벨에서 강하게 작동한다.
4. **과윤문 억제와 레지스터 보존**: 3편 모두 변경률 `14.8%~15.3%`로 수렴하여 원문의 팩트·수치(`3일`, `7분`, `오후 2시`, `14일`, `30%`)·고유명사·합쇼체/해요체 레지스터를 훼손하지 않고 안정적으로 다듬어졌다.
