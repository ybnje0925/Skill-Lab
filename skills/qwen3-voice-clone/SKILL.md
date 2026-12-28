---
name: qwen3-voice-clone
description: Clone a speaker's voice from a 6-9 second reference recording using Qwen3-TTS 1.7B (HF Space default, with fal/DashScope provider hooks), isolate raw recordings inside voice_private/, and master outputs to -14 LUFS / <= -1.0 dBTP. Reuse across Skill-Lab, naver-blog-studio, and YouTube narration workflows.
---

# Qwen3-TTS 내 목소리 클론 스킬 (`qwen3-voice-clone`)

6~9초 분량의 짧은 기준 음성(레퍼런스)으로 본인 목소리를 복제하고, 블로그 클립·쇼츠·유튜브 내레이션에 바로 쓸 수 있는 `-14 LUFS` 방송/웹 표준 음원으로 마스터링하는 재사용 워크플로다.

## 1. 사전 조건

- **Python 3.10+**
- **FFmpeg / FFprobe** (`ffmpeg`, `ffprobe`가 PATH에 등록되어 있어야 함)
- **Python 패키지**:
  ```bash
  pip install gradio_client edge-tts
  ```
  *(실측 확인 버전: `gradio_client 2.7.2`, `edge-tts 7.4.2`, `FFmpeg 9.1`)*
- **선택 환경변수**:
  - `HF_TOKEN`: Hugging Face Space ZeroGPU 대기열·할당량 완화용(미설정 시 무료 익명 호출)
  - `FAL_KEY`: `--provider fal` 대량·상용 API 전환 시 사용
  - `DASHSCOPE_API_KEY`: `--provider dashscope` Alibaba Cloud Model Studio API 전환 시 사용

## 2. 원본 녹음 프라이버시 원칙 (`voice_private/`)

원본 목소리 파일은 생체 정보이므로 저장소나 배포 서버에 절대 올라가면 안 된다.

기본 합성 과정에서 전처리한 WAV와 실제 발화 전사, 합성 대본을 Hugging Face의 Qwen Space로 전송한다. Git 및 Vercel 제외 규칙은 저장소와 배포 파일에 적용된다.

1. 원본 녹음과 대본은 반드시 프로젝트 내부의 `voice_private/` 폴더에만 보관한다.
2. 프로젝트 루트의 `.gitignore`와 `.vercelignore`(배포 대상인 경우) 모두에 아래 규칙을 넣는다.
   ```gitignore
   **/voice_private/
   **/_work/
   ```
3. 녹음 투입 전에 차단 여부를 실측 확인한다.
   ```bash
   git check-ignore -v "episodes/07-qwen3-tts/voice_private/sample.m4a"
   ```

## 3. 레퍼런스 녹음 요령 (6~9초)

- **환경**: 에어컨·선풍기·TV를 끈 조용한 실내, 입에서 15~20cm 거리.
- **형식**: 스마트폰 기본 음성 메모(`.m4a`, `.wav`, `.mp3`, `.ogg`, `.flac`, `.aac`) 아무 형식이나 가능.
- **분량**: 최소 3초 ~ 최대 15초, **권장 6~9초** (2~3문장, 한 호흡에 무리 없이 읽는 길이).
- **발화 톤**: 실제 영상/블로그에서 쓸 평소 속도와 억양으로 과장 없이 읽는다.
- **전사 일치**: 실제 말한 문장을 조사·어미까지 정확히 `voice_private/ref_text.txt`에 적는다. (`use_xvector_only=False` 모드에서 `ref_text`가 정확할수록 억양과 음색 재현력이 높다.)

추천 7초 기준 문장:
> 안녕하세요, 용쨔입니다. 오늘은 주말에 다녀온 곳 이야기를 천천히 정리해 보려고 합니다. 편하게 들어주세요.

## 4. 전처리 규칙 (`prep_reference.py`)

`voice_private/`에서 가장 최근 수정된 오디오를 자동 탐지해 아래 기준으로 정리한다.

- **포맷**: 24kHz, 모노(1ch), 16-bit PCM WAV (`pcm_s16le`)
- **무음 정리**: 앞뒤 불필요한 무음(`-42dB` 이하)만 부드럽게 트리밍
- **레벨 정리**: EBU R128 `-16 LUFS` / `-1.5 dBTP` 기준 정규화
- **길이 검증**: 3.0~15.0초 범위 확인 (6~9초 밖이면 경고 출력)
- **출력 위치**: `_work/ref_clean.wav` (Git/Vercel 차단 대상)

## 5. 실측된 Hugging Face Space API (`Qwen/Qwen3-TTS`)

`Client("Qwen/Qwen3-TTS").view_api(all_endpoints=True, return_format="dict")`로 실측 확인한 음성 복제 엔드포인트 명세다.

- **Space**: `Qwen/Qwen3-TTS` (`https://qwen-qwen3-tts.hf.space`)
- **엔드포인트**: `api_name="/generate_voice_clone"`
- **파라미터 (순서·이름·타입)**:
  1. `ref_audio` (`filepath`, 필수): `gradio_client.handle_file("_work/ref_clean.wav")`
  2. `ref_text` (`str`, 필수): 레퍼런스 음성의 정확한 텍스트
  3. `target_text` (`str`, 필수): 합성할 대상 대본
  4. `language` (`Literal['Auto','Chinese','English','Japanese','Korean','French','German','Spanish','Portuguese','Russian']`, 기본 `'Auto'`): 한국어는 `'Korean'` 명시 권장
  5. `use_xvector_only` (`bool`, 기본 `False`): `False` 유지(인컨텍스트 복제 품질 우선)
  6. `model_size` (`Literal['0.6B','1.7B']`, 기본 `'1.7B'`): `'1.7B'` 권장
- **반환값**: `(generated_audio: filepath, status: str)`

### 프로바이더 확장 구조

| 프로바이더 | 플래그 | 용도 | 필요 환경변수 |
|---|---|---|---|
| Hugging Face Space | `--provider hf` (기본) | 무료 ZeroGPU 테스트·소량 생성 | 없음 (`HF_TOKEN` 선택) |
| fal.ai | `--provider fal` | 빠른 서버리스 배치·상용 전환 | `FAL_KEY` |
| Alibaba DashScope | `--provider dashscope` | 공식 API·대량 제작 전환 | `DASHSCOPE_API_KEY` |

## 6. 마스터링 기준 (`-14 LUFS` / `<= -1.0 dBTP`)

합성 모델마다 기본 음량이 다르므로 비교 공정성과 유튜브·쇼츠·웹 재생 호환을 위해 모든 출력 음원을 FFmpeg EBU R128 2-pass `loudnorm`으로 맞춘다.

1. **1-pass 측정**: `loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json`으로 `input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset` 추출
2. **2-pass 적용**: `linear=true`로 측정값을 대입해 48kHz 모노 192kbps MP3로 인코딩
3. **최종 검증**: 결과 MP3를 다시 측정한다. 목표에서 0.5 LU 이상 벗어나거나 피크가 높으면 원본에서 게인과 피크 제한을 조정해 다시 인코딩한다. Qwen 음원 끝에는 0.45초의 여백을 둔다.

## 7. 빠른 실행 (Skill-Lab 7화 기준)

```bash
# 원본 녹음을 episodes/07-qwen3-tts/voice_private/ 에 넣은 뒤 1줄 실행
python episodes/07-qwen3-tts/scripts/build_episode.py

# 기존 Edge TTS 대조군 유지 + Qwen3 클론만 생성
python episodes/07-qwen3-tts/scripts/build_episode.py --skip-edge

# 7화에서 첫 인사 전의 접촉음을 제거할 때 사용한 설정
python episodes/07-qwen3-tts/scripts/build_episode.py --skip-edge --silence-threshold-db -30

# 대량 제작 시 프로바이더 전환 예시
python episodes/07-qwen3-tts/scripts/build_episode.py --provider fal --skip-edge
```

## 8. 다른 프로젝트로 복사·재사용하기

1. 이 폴더(`skills/qwen3-voice-clone/SKILL.md`)와 `episodes/07-qwen3-tts/scripts/`의 파이썬 스크립트(`audio_utils.py`, `prep_reference.py`, `run_qwen3_clone.py`)를 대상 프로젝트로 복사한다.
2. 대상 프로젝트의 `.gitignore`에 `**/voice_private/`와 `**/_work/`를 추가한다.
3. 대본 JSON(`tracks.json` 형식: `[{"id": "track1", "title": "...", "text": "..."}]`)만 교체해 `run_qwen3_clone.py`를 호출하면 동일한 음색·음량 규격으로 내레이션 MP3를 바로 뽑을 수 있다.

## 9. 검증 체크리스트

- [ ] `git check-ignore -v "<path>/voice_private/sample.m4a"`가 `.gitignore` 규칙을 반환하는가
- [ ] `prep_reference.py` 결과가 24kHz 모노 16-bit WAV이며 길이가 3~15초(권장 6~9초)인가
- [ ] 최종 MP3의 `ffprobe` 길이·샘플레이트(48000Hz)·코덱(mp3)이 정상인가
- [ ] 최종 MP3의 EBU R128 측정값이 약 `-14.0 LUFS`(±0.5 LU 이내)이고 `True Peak <= -1.0 dBTP`인가
- [ ] 한영 혼용(`AI`, `Qwen3`, `1.7B`)과 숫자(`7초`) 발음에 끊김·노이즈·클리핑이 없는가
