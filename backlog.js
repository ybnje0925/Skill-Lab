(function () {
  "use strict";

  const tabs = Array.from(document.querySelectorAll(".backlog-tab"));
  const cards = Array.from(document.querySelectorAll(".backlog-card"));
  const statusEl = document.getElementById("backlog-count");

  if (!tabs.length || !cards.length) return;

  function applyFilter(category) {
    let visible = 0;
    cards.forEach(function (card) {
      const cat = card.getAttribute("data-category");
      const show = category === "all" || cat === category;
      card.hidden = !show;
      if (show) visible += 1;
    });

    tabs.forEach(function (tab) {
      const active = tab.getAttribute("data-filter") === category;
      tab.setAttribute("aria-pressed", String(active));
    });

    if (statusEl) {
      statusEl.textContent =
        category === "all"
          ? "전체 " + visible + "개 후보 표시 중"
          : category + " · " + visible + "개 표시 중";
    }
  }

  tabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      const target = tab.getAttribute("data-filter") || "all";
      applyFilter(target);
    });
  });

  applyFilter("all");
})();
