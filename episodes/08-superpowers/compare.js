(function () {
  "use strict";

  const data = window.EP08_METRICS;
  if (!data) return;

  const filterButtons = Array.from(document.querySelectorAll(".filter-btn"));
  const searchInput = document.getElementById("case-search");
  const tbody = document.getElementById("cases-tbody");
  const countEl = document.getElementById("case-count");

  let activeFilter = "all";
  let query = "";

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function matchesFilter(c) {
    if (activeFilter === "diff") {
      return c.a_pass !== c.b_pass;
    }
    if (activeFilter === "both_fail") {
      return !c.a_pass && !c.b_pass;
    }
    if (activeFilter !== "all" && c.category !== activeFilter) {
      return false;
    }
    if (query) {
      const hay = (
        c.id +
        " " +
        c.category +
        " " +
        c.title +
        " " +
        c.a_note +
        " " +
        c.b_note
      ).toLowerCase();
      return hay.includes(query);
    }
    return true;
  }

  function renderCases() {
    const filtered = data.cases.filter(matchesFilter);
    countEl.textContent =
      "표시 중: " + filtered.length + " / " + data.cases.length + "건";

    if (filtered.length === 0) {
      tbody.innerHTML =
        '<tr><td colspan="6">조건에 맞는 테스트 케이스가 없습니다.</td></tr>';
      return;
    }

    tbody.innerHTML = filtered
      .map(function (c) {
        const isDiff = c.a_pass !== c.b_pass;
        const aBadge = c.a_pass
          ? '<span class="status-badge pass">PASS</span>'
          : '<span class="status-badge fail">FAIL</span>';
        const bBadge = c.b_pass
          ? '<span class="status-badge pass">PASS</span>'
          : '<span class="status-badge fail">FAIL</span>';

        const notes = [];
        if (!c.a_pass) {
          notes.push("<strong>A 실패:</strong> " + escapeHtml(c.a_note));
        }
        if (!c.b_pass) {
          notes.push("<strong>B 실패:</strong> " + escapeHtml(c.b_note));
        }
        const diagHtml =
          notes.length > 0
            ? notes.join("<br>")
            : "두 구현 모두 기대값 통과";

        return (
          '<tr class="' +
          (isDiff ? "diff-row" : "") +
          '">' +
          '<td class="id-cell">' +
          escapeHtml(c.id) +
          "</td>" +
          '<td><span class="cat-badge">' +
          escapeHtml(c.category) +
          "</span></td>" +
          "<td>" +
          escapeHtml(c.title) +
          "</td>" +
          "<td>" +
          aBadge +
          "</td>" +
          "<td>" +
          bBadge +
          "</td>" +
          '<td class="diag-text">' +
          diagHtml +
          "</td>" +
          "</tr>"
        );
      })
      .join("");
  }

  function renderBars(targetId, files) {
    const root = document.getElementById(targetId);
    if (!root) return;
    const maxLines = 850;
    root.innerHTML = files
      .map(function (f) {
        const pct = Math.max(4, Math.min(100, Math.round((f.lines / maxLines) * 100)));
        let cls = "bar-fill";
        if (f.path.startsWith("docs/")) cls += " doc";
        else if (f.path.includes("test_")) cls += " test";
        return (
          '<div class="bar-row">' +
          '<span class="bar-name" title="' +
          escapeHtml(f.path) +
          '">' +
          escapeHtml(f.path) +
          "</span>" +
          '<div class="bar-track"><div class="' +
          cls +
          '" style="width:' +
          pct +
          '%"></div></div>' +
          '<span class="bar-val">' +
          f.lines +
          "줄</span>" +
          "</div>"
        );
      })
      .join("");
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeFilter = btn.getAttribute("data-filter") || "all";
      filterButtons.forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === btn));
      });
      renderCases();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      query = searchInput.value.trim().toLowerCase();
      renderCases();
    });
  }

  renderBars("bars-a", data.a_no_skill.files_breakdown);
  renderBars("bars-b", data.b_superpowers.files_breakdown);
  renderCases();
})();
