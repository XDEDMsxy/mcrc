/* MCRC 2027 跨年倒计时：目标时间固定为北京时间 2027-01-01 00:00（UTC+8）。 */
(function () {
  "use strict";

  var TARGET_UTC = Date.UTC(2026, 11, 31, 16, 0, 0);
  var HIDE_AFTER_UTC = TARGET_UTC + 24 * 60 * 60 * 1000;
  var MODE_KEY = "mcrc-2027-countdown-mode";
  var LEGACY_DISMISS_KEY = "mcrc-2027-countdown-dismissed";

  function storageGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }

  function storageSet(key, value) {
    try { window.localStorage.setItem(key, value); } catch (e) { /* 隐私模式下忽略 */ }
  }

  if (Date.now() >= HIDE_AFTER_UTC) return;

  function getMode() {
    var mode = storageGet(MODE_KEY);
    if (mode === "header" || mode === "float") return mode;
    if (storageGet(LEGACY_DISMISS_KEY) === "1") return "header";
    return "float";
  }

  function setMode(mode) {
    storageSet(MODE_KEY, mode);
    if (mode === "header") storageSet(LEGACY_DISMISS_KEY, "1");
  }

  function pad(num) {
    return String(num).padStart(2, "0");
  }

  function getParts() {
    var ms = Math.max(0, TARGET_UTC - Date.now());
    var totalSeconds = Math.floor(ms / 1000);
    return {
      days: Math.floor(totalSeconds / 86400),
      hours: Math.floor((totalSeconds % 86400) / 3600),
      minutes: Math.floor((totalSeconds % 3600) / 60),
      seconds: totalSeconds % 60
    };
  }

  function isNewYear() {
    return Date.now() >= TARGET_UTC;
  }

  function injectStyle() {
    var style = document.createElement("style");
    style.setAttribute("data-mcrc-newyear-style", "");
    style.textContent = [
      ".mcrc-nyc{position:fixed;right:18px;bottom:18px;z-index:90;width:286px;max-width:calc(100vw - 24px);font-family:\"Microsoft YaHei\",system-ui,-apple-system,sans-serif;}",
      ".mcrc-nyc *,.mcrc-nyc-mini{box-sizing:border-box;}",
      ".mcrc-nyc__card{position:relative;overflow:hidden;border-radius:18px;padding:16px 16px 14px;color:#fff;background:linear-gradient(135deg,#0a3c78 0%,#1667c4 58%,#2f80ed 100%);box-shadow:0 14px 38px rgba(10,60,120,.32);border:1px solid rgba(255,255,255,.18);}",
      ".mcrc-nyc__card::before{content:\"\";position:absolute;width:150px;height:150px;right:-58px;top:-72px;border-radius:50%;background:radial-gradient(circle,rgba(255,214,102,.34),rgba(255,214,102,0) 68%);pointer-events:none;}",
      ".mcrc-nyc__close{position:absolute;z-index:3;right:8px;top:7px;width:26px;height:26px;border:0;border-radius:50%;background:rgba(255,255,255,.12);color:rgba(255,255,255,.86);font-size:18px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .2s,color .2s;}",
      ".mcrc-nyc__close:hover{background:rgba(255,255,255,.24);color:#fff;}",
      ".mcrc-nyc__title{position:relative;display:flex;align-items:center;gap:7px;font-size:13px;font-weight:700;letter-spacing:.4px;color:#eaf2ff;margin-bottom:12px;padding-right:24px;}",
      ".mcrc-nyc__spark{color:#ffd666;font-size:15px;line-height:1;animation:mcrcNycTwinkle 1.8s ease-in-out infinite;}",
      ".mcrc-nyc__grid{position:relative;display:grid;grid-template-columns:repeat(4,1fr);gap:7px;}",
      ".mcrc-nyc__unit{min-width:0;text-align:center;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:8px 3px 7px;}",
      ".mcrc-nyc__unit strong{display:block;font-size:21px;line-height:1.1;font-weight:800;font-variant-numeric:tabular-nums;color:#fff;}",
      ".mcrc-nyc__unit span{display:block;margin-top:4px;font-size:11px;color:rgba(234,242,255,.78);}",
      ".mcrc-nyc__sub{position:relative;margin-top:10px;text-align:center;font-size:11.5px;color:rgba(234,242,255,.82);}",
      ".mcrc-nyc__greeting{position:relative;text-align:center;padding:8px 4px 10px;}",
      ".mcrc-nyc__year{font-size:34px;line-height:1;font-weight:900;letter-spacing:1px;background:linear-gradient(90deg,#fff,#ffe39a,#fff);-webkit-background-clip:text;background-clip:text;color:transparent;}",
      ".mcrc-nyc__wish{margin-top:9px;font-size:15px;font-weight:700;color:#fff;}",
      ".mcrc-nyc-mini{display:inline-flex;align-items:center;gap:4px;flex:none;height:38px;padding:0 12px;border:1px solid #d9e7f7;border-radius:19px;background:linear-gradient(135deg,#fff8e6,#eef6ff);color:#48627d;font-size:12.5px;line-height:1;white-space:nowrap;cursor:pointer;box-shadow:0 2px 8px rgba(22,103,196,.08);transition:border-color .2s,box-shadow .2s,transform .2s;}",
      ".mcrc-nyc-mini:hover{border-color:var(--brand,#1667c4);box-shadow:0 4px 12px rgba(22,103,196,.16);transform:translateY(-1px);}",
      ".mcrc-nyc-mini__year{font-weight:800;color:#0e4f9c;margin-right:3px;}",
      ".mcrc-nyc-mini b{color:#0e4f9c;font-weight:800;font-variant-numeric:tabular-nums;}",
      ".mcrc-nyc-mini i{font-style:normal;color:#7b91a8;margin-right:2px;}",
      ".mcrc-nyc-mini .mcrc-nyc-mini__clock{letter-spacing:.2px;}",
      ".mcrc-nyc-mini__wish{font-weight:700;color:#0e4f9c;}",
      "@keyframes mcrcNycTwinkle{0%,100%{opacity:.55;transform:scale(.92);}50%{opacity:1;transform:scale(1.08);}}",
      "@media (max-width:900px){.mcrc-nyc-mini{order:3;margin:0 0 2px;align-self:flex-start;}.header-search{order:4!important;}}",
      "@media (max-width:640px){.mcrc-nyc{right:10px;bottom:10px;width:258px;}.mcrc-nyc__card{padding:13px 12px 11px;border-radius:16px;}.mcrc-nyc__title{font-size:12px;margin-bottom:9px;}.mcrc-nyc__grid{gap:5px;}.mcrc-nyc__unit{padding:7px 2px 6px;border-radius:10px;}.mcrc-nyc__unit strong{font-size:18px;}.mcrc-nyc__unit span{font-size:10px;}.mcrc-nyc__sub{font-size:10.5px;margin-top:8px;}.mcrc-nyc-mini{height:34px;padding:0 10px;font-size:11.5px;border-radius:17px;}}",
      "@media (prefers-reduced-motion:reduce){.mcrc-nyc__spark{animation:none;}.mcrc-nyc-mini{transition:none;}}",
      "@media print{.mcrc-nyc,.mcrc-nyc-mini{display:none!important;}}"
    ].join("\n");
    document.head.appendChild(style);
  }

  var activeTimer = null;

  function stopTimer() {
    if (activeTimer !== null) {
      window.clearInterval(activeTimer);
      activeTimer = null;
    }
  }

  function startTimer(render) {
    stopTimer();
    render();
    activeTimer = window.setInterval(render, 1000);
  }

  function removeFloat() {
    var old = document.querySelector(".mcrc-nyc");
    if (old) old.remove();
  }

  function removeHeader() {
    var old = document.querySelector(".mcrc-nyc-mini");
    if (old) old.remove();
  }

  function mountFloat() {
    removeHeader();
    removeFloat();

    var root = document.createElement("div");
    root.className = "mcrc-nyc";
    root.innerHTML =
      '<div class="mcrc-nyc__card">' +
        '<button class="mcrc-nyc__close" type="button" aria-label="收起为页头倒计时" title="收起为页头倒计时">×</button>' +
        '<div class="mcrc-nyc__body"></div>' +
      "</div>";
    document.body.appendChild(root);

    var body = root.querySelector(".mcrc-nyc__body");
    root.querySelector(".mcrc-nyc__close").addEventListener("click", function () {
      setMode("header");
      mountHeader();
    });

    function render() {
      if (isNewYear()) {
        body.innerHTML =
          '<div class="mcrc-nyc__greeting">' +
            '<div class="mcrc-nyc__year">2027</div>' +
            '<div class="mcrc-nyc__wish">新年快乐，万事顺遂</div>' +
          "</div>";
        stopTimer();
        return;
      }

      var p = getParts();
      body.innerHTML =
        '<div class="mcrc-nyc__title"><span class="mcrc-nyc__spark" aria-hidden="true">✦</span>2027 跨年倒计时</div>' +
        '<div class="mcrc-nyc__grid">' +
          '<div class="mcrc-nyc__unit"><strong data-unit="days"></strong><span>天</span></div>' +
          '<div class="mcrc-nyc__unit"><strong data-unit="hours"></strong><span>时</span></div>' +
          '<div class="mcrc-nyc__unit"><strong data-unit="minutes"></strong><span>分</span></div>' +
          '<div class="mcrc-nyc__unit"><strong data-unit="seconds"></strong><span>秒</span></div>' +
        "</div>" +
        '<div class="mcrc-nyc__sub">距 2027 年元旦还有</div>';
      body.querySelector('[data-unit="days"]').textContent = String(p.days);
      body.querySelector('[data-unit="hours"]').textContent = pad(p.hours);
      body.querySelector('[data-unit="minutes"]').textContent = pad(p.minutes);
      body.querySelector('[data-unit="seconds"]').textContent = pad(p.seconds);
    }

    startTimer(render);
  }

  function mountHeader() {
    removeFloat();
    removeHeader();

    var headerInner = document.querySelector(".header-inner");
    var search = document.querySelector(".header-search");
    if (!headerInner || !search) {
      mountFloat();
      return;
    }

    var pill = document.createElement("button");
    pill.type = "button";
    pill.className = "mcrc-nyc-mini";
    pill.setAttribute("aria-label", "2027 跨年倒计时，点击展开悬浮卡片");
    pill.title = "点击展开倒计时卡片";
    headerInner.insertBefore(pill, search);

    pill.addEventListener("click", function () {
      setMode("float");
      mountFloat();
    });

    function render() {
      if (isNewYear()) {
        pill.innerHTML =
          '<span class="mcrc-nyc-mini__year">2027</span>' +
          '<span class="mcrc-nyc-mini__wish">新年快乐</span>';
        stopTimer();
        return;
      }

      var p = getParts();
      pill.innerHTML =
        '<span class="mcrc-nyc-mini__year">2027</span>' +
        '<b data-unit="days"></b><i>天</i>' +
        '<span class="mcrc-nyc-mini__clock">' +
          '<b data-unit="hours"></b>:<b data-unit="minutes"></b>:<b data-unit="seconds"></b>' +
        "</span>";
      pill.querySelector('[data-unit="days"]').textContent = String(p.days);
      pill.querySelector('[data-unit="hours"]').textContent = pad(p.hours);
      pill.querySelector('[data-unit="minutes"]').textContent = pad(p.minutes);
      pill.querySelector('[data-unit="seconds"]').textContent = pad(p.seconds);
    }

    startTimer(render);
  }

  injectStyle();

  function boot() {
    // 跨年专题页使用页面内的大屏倒计时，不再叠加悬浮/页头小组件。
    if (document.body && document.body.dataset.page === "newyear") return;
    if (getMode() === "header") mountHeader();
    else mountFloat();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
