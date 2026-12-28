(function () {
  "use strict";

  var data = window.SKILL_LAB_INSTALLED;
  if (!data || !Array.isArray(data.curated)) return;

  var tabsEl = document.getElementById("installed-tabs");
  var untestedBtn = document.getElementById("installed-untested-toggle");
  var searchInput = document.getElementById("installed-search");
  var clearSearchBtn = document.getElementById("installed-search-clear");
  var statusEl = document.getElementById("installed-status");
  var gridEl = document.getElementById("installed-grid");
  var emptyEl = document.getElementById("installed-empty");
  var emptyResetBtn = document.getElementById("installed-empty-reset");
  var allSummaryEl = document.getElementById("installed-all-summary");
  var allBodyEl = document.getElementById("installed-all-body");

  if (!tabsEl || !gridEl) return;

  var state = {
    category: "all",
    untestedOnly: false,
    query: ""
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function normalize(str) {
    return String(str || "").toLowerCase().trim();
  }

  function buildTabs() {
    var counts = { all: data.curated.length };
    data.categories.forEach(function (cat) {
      counts[cat] = 0;
    });
    data.curated.forEach(function (item) {
      if (counts[item.category] !== undefined) {
        counts[item.category] += 1;
      }
    });

    var html =
      '<button type="button" class="installed-tab" data-cat="all" aria-pressed="true">전체 (' +
      counts.all +
      ")</button>";

    data.categories.forEach(function (cat) {
      html +=
        '<button type="button" class="installed-tab" data-cat="' +
        escapeHtml(cat) +
        '" aria-pressed="false">' +
        escapeHtml(cat) +
        " (" +
        (counts[cat] || 0) +
        ")</button>";
    });

    tabsEl.innerHTML = html;
  }

  function matchesCurated(item, q) {
    if (state.category !== "all" && item.category !== state.category) {
      return false;
    }
    if (state.untestedOnly && item.ep) {
      return false;
    }
    if (!q) return true;

    var haystack = [
      item.name,
      (item.members || []).join(" "),
      item.category,
      item.desc,
      item.keywords || "",
      item.ep || "",
      item.externalApi ? "외부 api cli" : "",
      item.custom ? "커스텀 custom" : ""
    ]
      .join(" ")
      .toLowerCase();

    return haystack.indexOf(q) !== -1;
  }

  function renderCurated(q) {
    var matched = data.curated.filter(function (item) {
      return matchesCurated(item, q);
    });

    if (!matched.length) {
      gridEl.innerHTML = "";
      if (emptyEl) emptyEl.hidden = false;
    } else {
      if (emptyEl) emptyEl.hidden = true;
      var html = matched
        .map(function (item) {
          var badges = "";
          if (item.custom) {
            badges += '<span class="skill-pill skill-pill-custom">커스텀</span>';
          }
          if (item.externalApi) {
            badges += '<span class="skill-pill skill-pill-api">외부 API/CLI</span>';
          }

          var statusHtml = item.ep
            ? '<a class="skill-status skill-status-done" href="' +
              escapeHtml(item.epHref) +
              '">' +
              escapeHtml(item.ep) +
              ' 완료 <span aria-hidden="true">↗</span></a>'
            : '<span class="skill-status skill-status-ready">바로 실험 가능</span>';

          return (
            '<article class="skill-card" data-category="' +
            escapeHtml(item.category) +
            '" data-tested="' +
            (item.ep ? "true" : "false") +
            '">' +
            '<div class="skill-card-top">' +
            '<div class="skill-card-meta">' +
            '<span class="skill-cat">' +
            escapeHtml(item.category) +
            "</span>" +
            badges +
            "</div>" +
            statusHtml +
            "</div>" +
            '<h3 class="skill-name">' +
            escapeHtml(item.name) +
            "</h3>" +
            '<p class="skill-desc">' +
            escapeHtml(item.desc) +
            "</p>" +
            "</article>"
          );
        })
        .join("");
      gridEl.innerHTML = html;
    }

    if (statusEl) {
      var parts = [];
      if (state.category !== "all") parts.push(state.category);
      if (state.untestedOnly) parts.push("미실험");
      if (q) parts.push('"' + state.query.trim() + '"');
      var prefix = parts.length ? parts.join(" · ") + " · " : "주요 스킬 ";
      statusEl.textContent = prefix + matched.length + "개 표시 중 (전체 설치 " + data.totalCount + "개)";
    }

    return matched.length;
  }

  function renderAllDirectory(q) {
    if (!allBodyEl || !allSummaryEl) return;

    var testedMap = data.testedMap || {};
    var customSet = {};
    (data.customSkills || []).forEach(function (s) {
      customSet[s] = true;
    });

    var totalMatched = 0;
    var groupsHtml = [];

    data.categories.forEach(function (cat) {
      if (state.category !== "all" && state.category !== cat) return;
      var names = (data.allByCategory && data.allByCategory[cat]) || [];
      var filtered = names.filter(function (slug) {
        var tested = Boolean(testedMap[slug]);
        if (state.untestedOnly && tested) return false;
        if (!q) return true;
        var extra = (tested ? testedMap[slug].ep : "") + (customSet[slug] ? " 커스텀" : "");
        return (slug + " " + cat + " " + extra).toLowerCase().indexOf(q) !== -1;
      });

      if (!filtered.length) return;
      totalMatched += filtered.length;

      var chips = filtered
        .map(function (slug) {
          var tested = testedMap[slug];
          if (tested) {
            return (
              '<a class="dir-chip dir-chip-tested" href="' +
              escapeHtml(tested.href) +
              '" title="' +
              escapeHtml(tested.ep) +
              ' 비교 페이지로 이동">' +
              escapeHtml(slug) +
              ' <em>' +
              escapeHtml(tested.ep) +
              "</em></a>"
            );
          }
          if (customSet[slug]) {
            return (
              '<span class="dir-chip dir-chip-custom">' +
              escapeHtml(slug) +
              " <em>커스텀</em></span>"
            );
          }
          return '<span class="dir-chip">' + escapeHtml(slug) + "</span>";
        })
        .join("");

      groupsHtml.push(
        '<div class="dir-group">' +
          '<div class="dir-group-head"><strong>' +
          escapeHtml(cat) +
          "</strong><span>" +
          filtered.length +
          "개</span></div>" +
          '<div class="dir-chips">' +
          chips +
          "</div>" +
          "</div>"
      );
    });

    var isFiltered = state.category !== "all" || state.untestedOnly || Boolean(q);
    allSummaryEl.textContent = isFiltered
      ? "설치된 전체 " + data.totalCount + "개 스킬 이름 보기 (현재 조건 일치 " + totalMatched + "개)"
      : "설치된 전체 " + data.totalCount + "개 스킬 이름 보기";

    if (!groupsHtml.length) {
      allBodyEl.innerHTML =
        '<p class="dir-empty">현재 필터·검색 조건과 일치하는 설치 스킬이 없습니다.</p>';
    } else {
      allBodyEl.innerHTML = groupsHtml.join("");
    }
  }

  function syncControls() {
    var tabBtns = tabsEl.querySelectorAll(".installed-tab");
    tabBtns.forEach(function (btn) {
      var active = btn.getAttribute("data-cat") === state.category;
      btn.setAttribute("aria-pressed", String(active));
    });

    if (untestedBtn) {
      untestedBtn.setAttribute("aria-pressed", String(state.untestedOnly));
    }

    if (clearSearchBtn) {
      clearSearchBtn.hidden = !state.query;
    }
  }

  function render() {
    var q = normalize(state.query);
    syncControls();
    renderCurated(q);
    renderAllDirectory(q);
  }

  function resetAll() {
    state.category = "all";
    state.untestedOnly = false;
    state.query = "";
    if (searchInput) searchInput.value = "";
    render();
  }

  buildTabs();

  tabsEl.addEventListener("click", function (ev) {
    var btn = ev.target.closest(".installed-tab");
    if (!btn) return;
    state.category = btn.getAttribute("data-cat") || "all";
    render();
  });

  if (untestedBtn) {
    untestedBtn.addEventListener("click", function () {
      state.untestedOnly = !state.untestedOnly;
      render();
    });
  }

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      state.query = searchInput.value;
      render();
    });
  }

  if (clearSearchBtn) {
    clearSearchBtn.addEventListener("click", function () {
      state.query = "";
      if (searchInput) {
        searchInput.value = "";
        searchInput.focus();
      }
      render();
    });
  }

  if (emptyResetBtn) {
    emptyResetBtn.addEventListener("click", resetAll);
  }

  render();
})();
