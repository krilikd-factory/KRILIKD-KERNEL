/* KRILIKD FACTORY: theme, Liquid Glass, tab pill. Shared by the module WebUIs with krilikd_ui.css.
 * Original: KRILIKD-KERNEL docs/stack/krilikd_ui.js; modules ship byte-identical copies.
 * Load it in <head> before the stylesheets, without defer, so the first paint has the theme:
 *   <script src="krilikd_ui.js" data-key="localStorage key [older key]"></script>
 * Stored: dark, light, glass (glass over dark, as older versions stored it) or glass-light.
 * With nothing stored the page follows the system scheme. */
(function () {
  var d = document, root = d.documentElement;
  var keys = ((d.currentScript && d.currentScript.getAttribute("data-key")) || "krilikd.theme").split(" ");
  var system = window.matchMedia ? matchMedia("(prefers-color-scheme: light)") : null;
  var still = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : null;

  function stored() {
    for (var i = 0; i < keys.length; i++) {
      try { var v = localStorage.getItem(keys[i]); if (/^(dark|light|glass|glass-light)$/.test(v)) return v; } catch (e) {}
    }
    return null;
  }
  function current() {
    var light = root.getAttribute("data-theme") === "light";
    return root.hasAttribute("data-glass") ? (light ? "glass-light" : "glass") : light ? "light" : "dark";
  }
  function mark() {
    var light = root.getAttribute("data-theme") === "light", glass = root.hasAttribute("data-glass");
    var b = d.querySelectorAll("#theme-toggle [data-theme-choice]");
    for (var i = 0; i < b.length; i++) {
      var c = b[i].getAttribute("data-theme-choice");
      b[i].setAttribute("aria-checked", String(c === "glass" ? glass : (c === "light") === light));
    }
  }
  function apply(v) {
    var light = v === "light" || v === "glass-light", glass = v.indexOf("glass") === 0;
    root.setAttribute("data-theme", light ? "light" : "dark");
    if (glass) root.setAttribute("data-glass", ""); else root.removeAttribute("data-glass");
    // The system bars take the canvas colour: the same values as --canvas.
    var m = d.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", light ? (glass ? "#E6EBEC" : "#F1F2F4") : "#000000");
    mark();
  }
  // The look just chosen: a view transition applies it a few frames later, and a second tap must start from it.
  var next = null;
  function set(v, from) {
    try { localStorage.setItem(keys[0], v); } catch (e) {}
    if (v === (next || current())) return;
    if (!from || !d.startViewTransition || (still && still.matches)) { next = null; apply(v); return; }
    var r = from.getBoundingClientRect();
    root.style.setProperty("--tx", r.left + r.width / 2 + "px");
    root.style.setProperty("--ty", r.top + r.height / 2 + "px");
    next = v;
    var move = d.startViewTransition(function () { apply(v); if (next === v) next = null; });
    if (move.ready) move.ready.catch(function () {});   // a newer choice or a hidden page skips the circle
  }
  function choose(c, from) {
    var now = next || current(), light = /light$/.test(now), glass = now.indexOf("glass") === 0;
    if (c === "glass") glass = !glass; else light = c === "light";
    set(glass ? (light ? "glass-light" : "glass") : light ? "light" : "dark", from);
  }

  apply(stored() || (system && system.matches ? "light" : "dark"));
  if (system && system.addEventListener) system.addEventListener("change", function (e) { if (!stored()) apply(e.matches ? "light" : "dark"); });

  // The pill behind the active tab, and the side a page comes from.
  function dock() {
    var bar = d.querySelector(".tabbar");
    if (!bar) return;
    var ind = bar.querySelector(".tab-ind"), last = -1;
    if (!ind) { ind = d.createElement("span"); ind.className = "tab-ind"; ind.setAttribute("aria-hidden", "true"); bar.insertBefore(ind, bar.firstChild); }
    function place() {
      var b = bar.querySelectorAll("button"), i = 0;
      while (i < b.length && b[i].getAttribute("aria-current") !== "page") i++;
      if (i === b.length || i === last) return;
      if (last >= 0) {
        root.setAttribute("data-dir", i > last ? "1" : "-1");
        bar.style.setProperty("--ind-k", i % 2 ? "kui-pill" : "kui-pill2");
        bar.classList.add("ind-anim");
      }
      last = i;
      bar.style.setProperty("--ind-i", i);
      bar.style.setProperty("--ind-n", b.length);
    }
    new MutationObserver(place).observe(bar, { attributes: true, attributeFilter: ["aria-current"], subtree: true });
    place();
  }

  d.addEventListener("DOMContentLoaded", function () {
    apply(current());
    var t = d.getElementById("theme-toggle");
    if (t) t.addEventListener("click", function (e) {
      var b = e.target.closest("[data-theme-choice]");
      if (b) choose(b.getAttribute("data-theme-choice"), b);
    });
    dock();
  });
  // One header in every module: the name is sized by the longest name of the family, not by its own,
  // so the bars look alike beside each other. Only a slogan too long for the room gets smaller.
  function width(el, text) {
    var p = el.cloneNode(false);
    p.removeAttribute("id");
    p.style.cssText = "position:absolute;left:-9999px;top:0;width:auto;max-width:none;overflow:visible;visibility:hidden;font-size:100px";
    p.textContent = text;
    el.parentNode.appendChild(p);
    var w = p.getBoundingClientRect().width / 100;
    el.parentNode.removeChild(p);
    return w;
  }
  function fitBrand() {
    var n = d.querySelector(".kui-name"), s = d.querySelector(".kui-slogan"), a = d.querySelector(".header-actions");
    if (!n || !s || !a) return;
    var room = a.getBoundingClientRect().left - n.getBoundingClientRect().left - 10;
    if (room < 24) return;
    var size = Math.max(9, Math.min(18, Math.floor(room / width(n, "KRINTEGRITY") * 2) / 2));
    var sub = Math.min(Math.round(size * 1.12) / 2, Math.floor(room / (width(s, s.textContent) || 1) * 4) / 4);
    n.style.fontSize = size + "px";
    s.style.fontSize = Math.max(7, sub) + "px";
    // The line keeps the height of its full size, so a smaller slogan does not move the name.
    // Too long even at 7px (a narrow phone, a long language): two lines instead of one under the buttons.
    s.style.whiteSpace = width(s, s.textContent) * 7 > room + 6 ? "normal" : "";
    s.style.lineHeight = s.style.whiteSpace ? "" : Math.round(size * 1.12) / 2 * 1.25 + "px";
  }
  window.KriUI = { theme: current, setTheme: set, fitBrand: fitBrand };
})();
