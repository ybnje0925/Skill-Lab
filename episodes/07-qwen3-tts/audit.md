# 〈Qwen3-TTS 내 목소리 클론〉 검증 기록

[비교 페이지](compare.html) · [비교 대본 JSON](tracks.json) · [실측 metrics.json](metrics.json) · [재사용 스킬](../../skills/qwen3-voice-clone/SKILL.md)

## 1. 실험 개요 및 조건

같은 한국어 대본 2편을 아래 두 방식으로 생성해 비교한다.

- **A (대조군)**: Microsoft Edge TTS (`edge-tts 7.4.2`, 음성 `ko-KR-InJoonNeural`, 기본 속도 `+0%`, 피치 `+0Hz`)
- **B (클론군)**: `Qwen/Qwen3-TTS` (`1.7B`, `use_xvector_only=False`, `language="Korean"`)
- **음량 기준**: FFmpeg 9.1 EBU R128 투패스(`loudnorm`) — 목표 `-14.0 LUFS`, `True Peak <= -1.0 dBTP`, 48kHz 모노 192kbps MP3

## 2. 프라이버시 격리 검증 (`voice_private/`)

원본 녹음 파일이 Git 저장소와 Vercel 배포에 올라가지 않도록 `.gitignore`와 `.vercelignore`에 `**/voice_private/` 및 `**/_work/`를 등록했다.

실측 명령 결과:
```text
$ git check-ignore -v "episodes/07-qwen3-tts/voice_private/sample.m4a"
.gitignore:28:**/voice_private/	episodes/07-qwen3-tts/voice_private/sample.m4a

$ git check-ignore -v "episodes/07-qwen3-tts/voice_private/ref_text.txt"
.gitignore:28:**/voice_private/	episodes/07-qwen3-tts/voice_private/ref_text.txt
```

## 3. Hugging Face Space API 실측 (`Qwen/Qwen3-TTS`)

`gradio_client 2.7.2`로 `Client("Qwen/Qwen3-TTS").view_api(all_endpoints=True, return_format="dict")`를 직접 호출해 확인한 음성 복제 엔드포인트 명세다.

- **Space URL**: `https://qwen-qwen3-tts.hf.space`
- **엔드포인트**: `api_name="/generate_voice_clone"`
- **입력 파라미터**:
  1. `ref_audio`: `[Audio]` filepath (`gradio_client.handle_file(...)`)
  2. `ref_text`: `[Textbox]` `str`
  3. `target_text`: `[Textbox]` `str`
  4. `language`: `[Dropdown]` `Literal['Auto','Chinese','English','Japanese','Korean','French','German','Spanish','Portuguese','Russian']` (기본 `'Auto'`)
  5. `use_xvector_only`: `[Checkbox]` `bool` (기본 `False`)
  6. `model_size`: `[Dropdown]` `Literal['0.6B','1.7B']` (기본 `'1.7B'`)
- **반환값**: `(generated_audio: filepath, status: str)`

## 4. 음원 실측 결과

### 1단계 · 대조군 A (`Edge TTS · ko-KR-InJoonNeural`) 실측 완료

| 트랙 | 파일 | 길이 | 코덱 · 포맷 | 파일 크기 | Integrated | True Peak | LRA | 생성 시간 | 마스터링 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 트랙 1 (구어체) | [track1-edge.mp3](media/track1-edge.mp3) | 22.896초 | mp3 · 48kHz · 1ch · 192kbps | 550,701 B | -14.46 LUFS | -1.25 dBTP | 3.2 LU | 3.252초 | 1.634초 |
| 트랙 2 (정보체) | [track2-edge.mp3](media/track2-edge.mp3) | 20.448초 | mp3 · 48kHz · 1ch · 192kbps | 491,949 B | -14.46 LUFS | -1.24 dBTP | 3.0 LU | 3.238초 | 1.616초 |

### 2단계 · Qwen3-TTS 1.7B

8.171초짜리 AAC 녹음 앞부분에 짧은 접촉음이 있어 무음 판정 기준을 −30 dB로 조정했다. 앞뒤에 각각 최대 0.1초를 남겼다. 실제 발화에 맞춰 전사를 수정하고 6.663초 분량의 24 kHz 모노 16비트 WAV와 전사를 Hugging Face의 Qwen Space에 전송했다. 원본과 전처리 파일이 Git에서 제외되는 것도 확인했다.

| 트랙 | 파일 | 길이 | 파일 크기 | Integrated | True Peak | LRA | 생성 | 마스터링 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 카페 후기 | [track1-qwen3.mp3](media/track1-qwen3.mp3) | 14.434초 | 347,949 B | −14.33 LUFS | −1.39 dBTP | 1.1 LU | 29.467초 | 4.048초 |
| 정보 설명 | [track2-qwen3.mp3](media/track2-qwen3.mp3) | 18.656초 | 449,325 B | −14.25 LUFS | −1.40 dBTP | 2.6 LU | 30.048초 | 3.131초 |

두 트랙 모두 원문으로 처음 생성한 파일을 사용했다. 최초 마스터링 결과는 각각 −16.99, −15.40 LUFS였다. 원본 합성 WAV에서 다시 인코딩하면서 피크를 제한하고 파일 끝에 0.45초의 여백을 넣었다. 최종 MP3는 네 개 모두 48 kHz 모노 192 kbps이며 −14±0.5 LUFS, 최대 −1.0 dBTP 조건을 만족한다. 출력 길이에는 무음이 포함된다. 생성 시간은 각 채택본의 호출부터 다운로드까지 측정했다.

## 5. 청취 기록

- 카페 후기는 Edge가 인사와 문장 사이를 길게 쉰다. Qwen은 “편하더라고요” 뒤에 숨을 들이쉬는 소리가 들린다. 전체 길이는 Qwen이 8.462초 짧았다.
- 정보 설명의 Qwen 버전은 첫 문장에서 `Qwen3` 자리에 대본에 없는 영문자와 숫자 소리를 덧붙였다. 이어지는 “일 점 칠 비”와 “칠 초”는 구분해서 들린다. Edge는 모델명과 버전 숫자를 이어 읽는다. 두 방식에 같은 표기를 넣어 비교하려고 오독을 그대로 두었다.
- 한글로 모델명을 풀어 쓴 추가 합성은 Hugging Face ZeroGPU 익명 할당량 소진으로 완료하지 못했다.
- 블라인드 테스트는 두 트랙의 순서를 각각 섞는다. 선택하면 해당 트랙의 정답을 공개한다. 점수는 브라우저에서만 계산하며 실제 청취자 결과는 수집하지 않았다.

## 6. 비교 페이지 검증

Edge 브라우저에서 HTTP 데스크톱(1440×900), 모바일(390×844), 로컬 파일(1280×850)을 점검했다. 세 환경 모두 가로 넘침 0px, 콘솔 오류 0건, 실패 요청 0건이었다. MP3 네 개의 재생과 자동 정지, 구간 이동, 블라인드 모드의 정답 공개와 점수 계산, 다시 섞기를 확인했다.

## 7. 재현 명령

```bash
python episodes/07-qwen3-tts/scripts/build_episode.py --skip-edge --silence-threshold-db -30
```

기존 Edge 음원을 유지하고 Qwen을 다시 호출한다. 같은 대본도 호출마다 발음과 길이가 달라질 수 있다.
