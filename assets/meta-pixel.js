/* Meta Pixel — OWLVVL (Dataset ID مركّب)
   التتبع ما بيبدأش إلا بعد موافقة الزائر: شريط موافقة صغير
   بيظهر بعد ما الصفحة تفضى، ومكتبة ميتا بتتحمل idle بعد
   الموافقة بس، فمش بتزاحم التحميل ولا بتبطّأ الموقع.
   الاختيار بيتحفظ في localStorage ومش بيظهر تاني. */
(function () {
  var META_PIXEL_ID = "1375843584603894";
  if (!/^\d{10,}$/.test(META_PIXEL_ID)) return;
  var KEY = "owl-pixel-consent";
  var choice = null;
  try { choice = localStorage.getItem(KEY); } catch (e) {}
  if (choice === "no") return;

  function start() {
    var n = (window.fbq = function () {
      n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
    });
    if (!window._fbq) window._fbq = n;
    n.push = n; n.loaded = true; n.version = "2.0"; n.queue = [];
    n("init", META_PIXEL_ID);
    n("track", "PageView");
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]");
      if (a && (a.getAttribute("href") || "").indexOf("wa.me/") > -1) n("track", "Lead");
    });
    function load() {
      var t = document.createElement("script");
      t.async = true;
      t.src = "https://connect.facebook.net/en_US/fbevents.js";
      document.head.appendChild(t);
    }
    if ("requestIdleCallback" in window) window.requestIdleCallback(load, { timeout: 4000 });
    else setTimeout(load, 1500);
  }

  if (choice === "yes") { start(); return; }

  function banner() {
    var ar = (document.documentElement.lang || "ar").indexOf("ar") === 0;
    var bar = document.createElement("div");
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-label", ar ? "موافقة على التتبع" : "Tracking consent");
    bar.style.cssText =
      "position:fixed;bottom:calc(14px + env(safe-area-inset-bottom,0px));inset-inline:14px;" +
      "max-width:430px;margin-inline:auto;z-index:90;display:flex;gap:10px;align-items:center;" +
      "background:rgba(10,9,16,.96);color:#f4f1ea;border:1px solid rgba(200,255,46,.35);" +
      "border-radius:16px;padding:12px 14px;font-size:.85rem;line-height:1.6;" +
      "box-shadow:0 18px 44px rgba(0,0,0,.5);font-family:inherit";
    var txt = document.createElement("span");
    txt.style.flex = "1";
    txt.textContent = ar
      ? "بنستخدم بيكسل ميتا لقياس زيارات الموقع وتحسين إعلاناتنا."
      : "We use the Meta Pixel to measure visits and improve our ads.";
    function btn(label, yes) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      b.style.cssText =
        "flex:none;cursor:pointer;font-family:inherit;font-weight:800;border-radius:999px;padding:8px 16px;" +
        (yes
          ? "background:#c8ff2e;color:#141a05;border:1px solid #c8ff2e"
          : "background:transparent;color:#cdc7de;border:1px solid rgba(255,255,255,.25)");
      b.addEventListener("click", function () {
        try { localStorage.setItem(KEY, yes ? "yes" : "no"); } catch (e) {}
        bar.remove();
        if (yes) start();
      });
      return b;
    }
    bar.appendChild(txt);
    bar.appendChild(btn(ar ? "موافق" : "Accept", true));
    bar.appendChild(btn(ar ? "لا شكراً" : "Decline", false));
    document.body.appendChild(bar);
  }

  function idle() {
    if ("requestIdleCallback" in window) window.requestIdleCallback(banner, { timeout: 3000 });
    else setTimeout(banner, 1200);
  }
  if (document.readyState === "complete") idle();
  else window.addEventListener("load", idle);
})();
