/* Meta Pixel — OWLVVL
   بيتحمل بعد ما الصفحة تفضى (idle) زي GA، من غير أي عنصر
   يغطي الشاشة أو يزاحم زرار الواتساب. */
(function () {
  var META_PIXEL_ID = "1375843584603894";
  if (!/^\d{10,}$/.test(META_PIXEL_ID)) return;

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

  function idle() {
    if ("requestIdleCallback" in window) window.requestIdleCallback(start, { timeout: 3000 });
    else setTimeout(start, 1200);
  }
  if (document.readyState === "complete") idle();
  else window.addEventListener("load", idle);
})();
