(() => {
  "use strict";

  const FALLBACK_TRACKS = [
    {
      id: "track1",
      label: "트랙 1",
      category: "블로그·클립 구어체",
      focus: "일상 후기 말투의 자연스러운 호흡, 어미 억양, 말속도 재현력",
      text: "안녕하세요, 용쨔입니다. 주말에 아이랑 동네 카페에 다녀왔습니다. 좌석 간격이 넉넉해서 유모차를 끌고 가기 편하더라고요. 아메리카노도 괜찮았고 구운 식빵이 바삭해서 좋았어요. 주차장도 바로 옆이라 다음에 또 들러 보려고 합니다.",
      files: { edge: "media/track1-edge.mp3", qwen3: "media/track1-qwen3.mp3" },
    },
    {
      id: "track2",
      label: "트랙 2",
      category: "정보·설명체",
      focus: "AI·Qwen3·1.7B·7초 등 한영·숫자 혼용 발음과 또렷한 정보 전달력",
      text: "이번 7화에서는 AI 모델 Qwen3 1.7B에 7초짜리 내 목소리를 넣어 복제해 봅니다. 기본 Edge TTS와 같은 대본을 나란히 재생하고 블라인드 테스트로 차이도 확인하는데요. 이렇게 정리한 스킬은 블로그 클립이나 유튜브 내레이션에도 그대로 쓸 수 있습니다.",
      files: { edge: "media/track2-edge.mp3", qwen3: "media/track2-qwen3.mp3" },
    },
  ];

  const state = {
    tracks: FALLBACK_TRACKS,
    metrics: null,
    bReady: false,
    blindMode: false,
    blindOrders: {},
    guesses: {},
    revealedAll: false,
  };

  const els = {
    stagePill: document.getElementById("stage-pill"),
    stageText: document.getElementById("stage-text"),
    modeStandard: document.getElementById("mode-standard"),
    modeBlind: document.getElementById("mode-blind"),
    blindBanner: document.getElementById("blind-banner"),
    blindHint: document.getElementById("blind-hint"),
    blindScore: document.getElementById("blind-score"),
    blindRevealAll: document.getElementById("blind-reveal-all"),
    blindReshuffle: document.getElementById("blind-reshuffle"),
    tracksRoot: document.getElementById("tracks-root"),
    metricsTbody: document.getElementById("metrics-tbody"),
    audioDownloads: document.getElementById("audio-downloads"),
  };

  function formatTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return "00:00";
    const total = Math.floor(sec);
    const m = Math.floor(total / 60);
    const s = total % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return "-";
    if (bytes < 1024) return `${bytes} B`;
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  function formatNum(val, suffix = "") {
    return typeof val === "number" && Number.isFinite(val) ? `${val.toFixed(2)}${suffix}` : "-";
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function stopAllAudio(exceptAudio = null) {
    document.querySelectorAll("audio[data-player-audio]").forEach((audio) => {
      if (audio !== exceptAudio && !audio.paused) {
        audio.pause();
      }
    });
  }

  function getTrackMetric(trackId, key) {
    return state.metrics && state.metrics.tracks && state.metrics.tracks[trackId]
      ? state.metrics.tracks[trackId][key] || null
      : null;
  }

  function isQwenReadyForTrack(trackId) {
    const q = getTrackMetric(trackId, "qwen3");
    return Boolean(q && q.file && typeof q.duration_sec === "number" && q.duration_sec > 0);
  }

  function recomputeReadyFlags() {
    state.bReady = state.tracks.every((t) => isQwenReadyForTrack(t.id));
  }

  function shuffleBlindOrders() {
    state.blindOrders = {};
    state.guesses = {};
    state.revealedAll = false;
    state.tracks.forEach((t) => {
      state.blindOrders[t.id] = Math.random() < 0.5 ? ["edge", "qwen3"] : ["qwen3", "edge"];
    });
  }

  function buildMetaChips(metric, hideEngine) {
    if (!metric) return "";
    if (hideEngine) {
      return [
        `<span class="meta-chip">음량 정규화 -14 LUFS</span>`,
        `<span class="meta-chip">블라인드 중 스펙 숨김</span>`,
      ].join("");
    }
    const chips = [
      `길이 ${formatNum(metric.duration_sec, "초")}`,
      `${formatNum(metric.integrated_lufs, " LUFS")}`,
      `TP ${formatNum(metric.true_peak_dbtp, " dBTP")}`,
      `${metric.sample_rate_hz ? `${(metric.sample_rate_hz / 1000).toFixed(0)}kHz` : "-"} · ${formatBytes(metric.size_bytes)}`,
    ];
    return chips.map((c) => `<span class="meta-chip">${escapeHtml(c)}</span>`).join("");
  }

  function renderPlayerCard(track, slotKind, slotIndex) {
    const isBlindActive = state.blindMode && state.bReady;
    const isRevealed = isBlindActive && (state.revealedAll || state.guesses[track.id] !== undefined);
    const hideEngine = isBlindActive && !isRevealed;
    const metric = getTrackMetric(track.id, slotKind);
    const ready = slotKind === "edge" ? Boolean(metric && metric.file) : isQwenReadyForTrack(track.id);
    const src = (metric && metric.file) || (track.files && track.files[slotKind]) || "";

    const realTitle =
      slotKind === "edge"
        ? "A · Edge TTS (ko-KR-InJoonNeural)"
        : "B · Qwen3-TTS 1.7B 내 목소리 클론";

    let title = realTitle;
    let tagClass = ready ? "ready" : "pending";
    let tagText = ready ? "재생 가능" : "녹음 투입 대기 중";

    if (isBlindActive) {
      const sampleName = `샘플 ${slotIndex + 1}`;
      title = isRevealed ? `${sampleName} → ${realTitle}` : sampleName;
      tagClass = isRevealed ? (slotKind === "qwen3" ? "ready" : "blind") : "blind";
      tagText = isRevealed ? (slotKind === "qwen3" ? "클론 정답" : "Edge TTS") : "블라인드";
    }

    if (!ready) {
      return `
        <div class="player-card is-pending" data-track="${escapeHtml(track.id)}" data-kind="${escapeHtml(slotKind)}">
          <div class="player-top">
            <span class="player-label">${escapeHtml(title)}</span>
            <span class="state-tag pending">${escapeHtml(tagText)}</span>
          </div>
          <div class="pending-box">
            <strong>원본 녹음 대기 중 (<code>voice_private/</code>)</strong><br>
            6~9초 음성 메모를 <code>episodes/07-qwen3-tts/voice_private/</code>에 넣고 아래 명령을 실행하면 B 플레이어와 블라인드 테스트가 자동 활성화됩니다.<br>
            <code>python episodes/07-qwen3-tts/scripts/build_episode.py</code>
          </div>
        </div>
      `;
    }

    const durationInit =
      metric && typeof metric.duration_sec === "number" ? formatTime(metric.duration_sec) : "00:00";

    return `
      <div class="player-card" data-track="${escapeHtml(track.id)}" data-kind="${escapeHtml(slotKind)}">
        <div class="player-top">
          <span class="player-label">${escapeHtml(title)}</span>
          <span class="state-tag ${tagClass}">${escapeHtml(tagText)}</span>
        </div>
        <div class="player-controls">
          <button type="button" class="play-btn" data-action="toggle" data-playing="false">▶ 재생</button>
          <input type="range" class="seek-bar" min="0" max="1000" value="0" aria-label="${escapeHtml(title)} 재생 위치">
          <span class="time-readout" data-time ${hideEngine ? "hidden" : ""}>00:00 / ${durationInit}</span>
        </div>
        <audio preload="metadata" data-player-audio src="${escapeHtml(src)}"></audio>
        <div class="meta-chips">${buildMetaChips(metric, hideEngine)}</div>
      </div>
    `;
  }

  function renderBlindQuiz(track) {
    if (!state.blindMode || !state.bReady) return "";
    const order = state.blindOrders[track.id] || ["edge", "qwen3"];
    const guess = state.guesses[track.id];
    const cloneIndex = order.indexOf("qwen3");

    let feedback = "";
    if (guess !== undefined) {
      const isCorrect = guess === cloneIndex;
      feedback = isCorrect
        ? `<span class="quiz-result correct">정답! 샘플 ${cloneIndex + 1}이 Qwen3-TTS 내 목소리 클론입니다.</span>`
        : `<span class="quiz-result wrong">아쉽습니다. 내 목소리 클론은 샘플 ${cloneIndex + 1}이었습니다.</span>`;
    } else if (state.revealedAll) {
      feedback = `<span class="quiz-result correct">정답 공개: 샘플 ${cloneIndex + 1}이 Qwen3-TTS 클론입니다.</span>`;
    }

    return `
      <div class="blind-quiz">
        <span class="blind-quiz-q">어느 쪽이 내 목소리 클론인가요?</span>
        <div class="blind-choice-group">
          ${order.map((_, index) => `
            <button type="button" class="choice-btn ${guess === index ? "selected" : ""}"
              data-guess-track="${escapeHtml(track.id)}" data-guess-index="${index}"
              ${guess !== undefined || state.revealedAll ? "disabled" : ""}>샘플 ${index + 1}</button>
          `).join("")}
        </div>
        ${feedback}
      </div>
    `;
  }

  function bindAudioPlayers() {
    els.tracksRoot.querySelectorAll(".player-card").forEach((card) => {
      const audio = card.querySelector("audio[data-player-audio]");
      const btn = card.querySelector('[data-action="toggle"]');
      const seek = card.querySelector(".seek-bar");
      const timeEl = card.querySelector("[data-time]");
      if (!audio || !btn || !seek || !timeEl) return;

      const updateUI = () => {
        const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 0;
        const cur = Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
        if (dur > 0) {
          seek.value = String(Math.round((cur / dur) * 1000));
          timeEl.textContent = `${formatTime(cur)} / ${formatTime(dur)}`;
        }
      };

      const setPlayingState = (playing) => {
        btn.dataset.playing = playing ? "true" : "false";
        btn.textContent = playing ? "⏸ 일시정지" : "▶ 재생";
        card.classList.toggle("is-playing", playing);
      };

      btn.addEventListener("click", () => {
        if (audio.paused) {
          stopAllAudio(audio);
          const p = audio.play();
          if (p && typeof p.catch === "function") {
            p.catch(() => {
              setPlayingState(false);
            });
          }
        } else {
          audio.pause();
        }
      });

      seek.addEventListener("input", () => {
        const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 0;
        if (dur > 0) {
          audio.currentTime = (Number(seek.value) / 1000) * dur;
          updateUI();
        }
      });

      audio.addEventListener("loadedmetadata", updateUI);
      audio.addEventListener("timeupdate", updateUI);
      audio.addEventListener("play", () => {
        stopAllAudio(audio);
        setPlayingState(true);
      });
      audio.addEventListener("pause", () => setPlayingState(false));
      audio.addEventListener("ended", () => {
        setPlayingState(false);
        seek.value = "0";
      });
    });

    els.tracksRoot.querySelectorAll("[data-guess-track]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tid = btn.getAttribute("data-guess-track");
        const idx = Number(btn.getAttribute("data-guess-index"));
        state.guesses[tid] = idx;
        renderAll();
      });
    });
  }

  function renderHeaderControls() {
    if (state.bReady) {
      els.stagePill.dataset.state = "ready";
      els.stageText.textContent = state.blindMode ? "샘플 순서를 무작위로 섞었습니다" : "A · Edge TTS　/　B · Qwen3-TTS 1.7B";
      els.modeBlind.disabled = false;
      els.blindHint.hidden = true;
    } else {
      els.stagePill.dataset.state = "pending";
      els.stageText.textContent = "1단계 · A(Edge TTS) 실측 완료 · B(Qwen3-TTS) 녹음 투입 대기 중";
      els.modeBlind.disabled = true;
      state.blindMode = false;
      els.blindHint.hidden = false;
    }

    els.modeStandard.setAttribute("aria-pressed", state.blindMode ? "false" : "true");
    els.modeBlind.setAttribute("aria-pressed", state.blindMode ? "true" : "false");

    const showBanner = state.blindMode && state.bReady;
    const pendingGuess = showBanner && !state.revealedAll && state.tracks.some(t => state.guesses[t.id] === undefined);
    document.getElementById("audit").hidden = pendingGuess;
    document.querySelector('a[href="#audit"]').hidden = pendingGuess;
    document.getElementById("files").hidden = pendingGuess;
    document.querySelector('a[href="#files"]').hidden = pendingGuess;
    els.blindBanner.hidden = !showBanner;
    if (showBanner) {
      const answered = Object.keys(state.guesses).length;
      let correct = 0;
      state.tracks.forEach((t) => {
        const order = state.blindOrders[t.id] || ["edge", "qwen3"];
        if (state.guesses[t.id] === order.indexOf("qwen3")) {
          correct += 1;
        }
      });
      els.blindScore.textContent =
        answered > 0
          ? `정답 ${correct} / ${answered} (전체 ${state.tracks.length})`
          : `선택 0 / ${state.tracks.length}`;
    }
  }

  function renderTracks() {
    stopAllAudio();
    const html = state.tracks
      .map((track) => {
        const order =
          state.blindMode && state.bReady
            ? state.blindOrders[track.id] || ["edge", "qwen3"]
            : ["edge", "qwen3"];
        return `
          <article class="track-card">
            <div class="track-header">
              <div class="track-title">
                <span class="track-badge">${escapeHtml(track.label)}</span>
                <h3>${escapeHtml(track.category)}</h3>
              </div>
              <span class="track-focus">${escapeHtml(track.focus || "")}</span>
            </div>
            <blockquote class="script-box">${escapeHtml(track.text)}</blockquote>
            <div class="players-grid">
              ${order.map((kind, idx) => renderPlayerCard(track, kind, idx)).join("")}
            </div>
            ${renderBlindQuiz(track)}
          </article>
        `;
      })
      .join("");
    els.tracksRoot.innerHTML = html;
    bindAudioPlayers();
  }

  function renderMetricsTable() {
    const rows = [];
    state.tracks.forEach((track) => {
      const edge = getTrackMetric(track.id, "edge");
      const qwen = getTrackMetric(track.id, "qwen3");

      rows.push(`
        <tr>
          <td><strong>${escapeHtml(track.label)} · A (Edge TTS)</strong></td>
          <td class="mono">${edge ? formatNum(edge.duration_sec, "초") : "-"}</td>
          <td class="mono">${edge ? formatNum(edge.integrated_lufs, " LUFS") : "-"}</td>
          <td class="mono">${edge ? formatNum(edge.true_peak_dbtp, " dBTP") : "-"}</td>
          <td class="mono">${edge ? `${edge.codec} ${edge.sample_rate_hz / 1000}kHz · ${formatBytes(edge.size_bytes)}` : "-"}</td>
          <td class="mono">${edge ? formatNum(edge.generation_sec, "초") : "-"}</td>
        </tr>
      `);

      if (qwen && typeof qwen.duration_sec === "number") {
        rows.push(`
          <tr>
            <td><strong>${escapeHtml(track.label)} · B (Qwen3-TTS 1.7B)</strong></td>
            <td class="mono">${formatNum(qwen.duration_sec, "초")}</td>
            <td class="mono">${formatNum(qwen.integrated_lufs, " LUFS")}</td>
            <td class="mono">${formatNum(qwen.true_peak_dbtp, " dBTP")}</td>
            <td class="mono">${qwen.codec} ${qwen.sample_rate_hz / 1000}kHz · ${formatBytes(qwen.size_bytes)}</td>
            <td class="mono">${formatNum(qwen.generation_sec, "초")} (${escapeHtml(qwen.provider || "hf")})</td>
          </tr>
        `);
      } else {
        rows.push(`
          <tr>
            <td><strong>${escapeHtml(track.label)} · B (Qwen3-TTS 1.7B)</strong></td>
            <td colspan="5" class="muted-cell">녹음 파일 투입 대기 중 (2단계 실행 시 자동 기록)</td>
          </tr>
        `);
      }
    });
    els.metricsTbody.innerHTML = rows.join("");
  }

  function renderFileDownloads() {
    const items = [];
    state.tracks.forEach((track) => {
      const edge = getTrackMetric(track.id, "edge");
      const qwen = getTrackMetric(track.id, "qwen3");

      const edgeFile = (edge && edge.file) || track.files.edge;
      items.push(
        `<a class="file-item" href="${escapeHtml(edgeFile)}" download><span>${escapeHtml(track.label)} · A (Edge TTS)</span><span>MP3 ↓</span></a>`
      );

      if (qwen && qwen.file) {
        items.push(
          `<a class="file-item" href="${escapeHtml(qwen.file)}" download><span>${escapeHtml(track.label)} · B (Qwen3-TTS 1.7B)</span><span>MP3 ↓</span></a>`
        );
      } else {
        items.push(
          `<span class="file-item disabled"><span>${escapeHtml(track.label)} · B (Qwen3-TTS 1.7B)</span><span>대기 중</span></span>`
        );
      }
    });
    els.audioDownloads.innerHTML = items.join("");
  }

  function renderAll() {
    recomputeReadyFlags();
    renderHeaderControls();
    renderTracks();
    renderMetricsTable();
    renderFileDownloads();
  }

  async function loadData() {
    // 1) Local bundle (works on file:// and http:// with zero CORS errors)
    if (window.EP07_DATA) {
      if (window.EP07_DATA.tracksDoc && Array.isArray(window.EP07_DATA.tracksDoc.tracks)) {
        state.tracks = window.EP07_DATA.tracksDoc.tracks;
      }
      if (window.EP07_DATA.metrics) {
        state.metrics = window.EP07_DATA.metrics;
      }
    }

    // 2) Live HTTP refresh (guarantees fresh metrics.json without rebuilding JS)
    if (window.location.protocol === "http:" || window.location.protocol === "https:") {
      try {
        const [tracksRes, metricsRes] = await Promise.all([
          fetch("tracks.json", { cache: "no-store" }),
          fetch("metrics.json", { cache: "no-store" }),
        ]);
        if (tracksRes.ok) {
          const tDoc = await tracksRes.json();
          if (Array.isArray(tDoc.tracks) && tDoc.tracks.length > 0) {
            state.tracks = tDoc.tracks;
          }
        }
        if (metricsRes.ok) {
          state.metrics = await metricsRes.json();
        }
      } catch (_err) {
        // Fallback to EP07_DATA already loaded above
      }
    }

    shuffleBlindOrders();
    renderAll();
  }

  els.modeStandard.addEventListener("click", () => {
    if (!state.blindMode) return;
    state.blindMode = false;
    renderAll();
  });

  els.modeBlind.addEventListener("click", () => {
    if (!state.bReady || state.blindMode) return;
    state.blindMode = true;
    shuffleBlindOrders();
    renderAll();
  });

  els.blindRevealAll.addEventListener("click", () => {
    state.revealedAll = true;
    renderAll();
  });

  els.blindReshuffle.addEventListener("click", () => {
    shuffleBlindOrders();
    renderAll();
  });

  loadData();
})();
