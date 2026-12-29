/* MCRC 团队成立天数：成立日期 2026-08-10，按浏览器本地日期计算整日差。 */
(function () {
  "use strict";

  var FOUNDING_YEAR = 2026;
  var FOUNDING_MONTH = 8;
  var FOUNDING_DAY = 10;
  var DAY_MS = 24 * 60 * 60 * 1000;

  function getDayNumber() {
    var now = new Date();
    var todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    var foundingUtc = Date.UTC(FOUNDING_YEAR, FOUNDING_MONTH - 1, FOUNDING_DAY);
    var elapsedDays = Math.max(0, Math.floor((todayUtc - foundingUtc) / DAY_MS));
    return elapsedDays + 1; // 2026-08-10 当天计为第 1 天
  }

  function injectStyle() {
    var style = document.createElement("style");
    style.setAttribute("data-team-days-style", "");
    style.textContent = [
      ".header-team-days{display:inline-flex;align-items:center;gap:7px;flex:none;height:38px;padding:0 13px;border:1px solid var(--line,#e3e8ef);border-radius:19px;background:var(--card-bg,#fff);color:var(--text-2,#666);font-size:13px;line-height:1;white-space:nowrap;font-variant-numeric:tabular-nums;box-shadow:0 2px 8px rgba(22,103,196,.06);}",
      ".header-team-days__dot{width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.14);flex:none;}",
      ".header-team-days strong{color:var(--brand,#1667c4);font-weight:700;}",
      "@media (max-width:900px){.header-team-days{order:2;margin-left:auto;height:36px;padding:0 11px;font-size:12px;}.header-changelog{margin-left:0;}}",
      "@media (max-width:480px){.logo-en{display:none;}.logo-cn{font-size:15px;}.header-inner{gap:8px;}.header-team-days{height:32px;padding:0 9px;font-size:11.5px;gap:5px;}.header-team-days__dot{display:none;}.header-changelog{height:32px;padding:0 10px;font-size:12px;}.header-team-days__prefix{display:none;}}"
    ].join("\n");
    document.head.appendChild(style);
  }

  function mount() {
    var header = document.querySelector(".header-inner");
    if (!header || header.querySelector("[data-team-days]")) return;

    var anchor = header.querySelector(".header-changelog") || header.querySelector(".header-search");
    var badge = document.createElement("span");
    badge.className = "header-team-days";
    badge.setAttribute("data-team-days", "");
    var dayNumber = getDayNumber();
    badge.title = "团队自 2026 年 8 月 10 日成立，成立当天计为第 1 天";
    badge.setAttribute("aria-label", "团队成立第 " + dayNumber + " 天");
    badge.innerHTML =
      '<span class="header-team-days__dot" aria-hidden="true"></span>' +
      '<span><span class="header-team-days__prefix">成立第</span> <strong></strong> 天</span>';
    badge.querySelector("strong").textContent = String(dayNumber);

    if (anchor && anchor.parentNode === header) {
      header.insertBefore(badge, anchor);
    } else {
      header.appendChild(badge);
    }
  }

  injectStyle();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
