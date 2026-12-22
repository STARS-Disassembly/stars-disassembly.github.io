/* STARS* project page: what scrolling drives. The page is complete without it.

   0. Opening: the camera of Fig. 1 pulls back from the robot to the whole figure, forwards and in reverse.
   1. Progress rail: how far each chapter has been read, and which one is current.
   2. Scroll steps (.scrolly): the step nearest the middle of the screen drives the pinned figure. For a drawing it moves the
      camera (the viewBox) to the module of the step and loops its part of the timeline.
   3. On a phone nothing is pinned: every step of a drawing gets its module as a still picture above its text.
   4. Copy button. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var STILL = matchMedia("(prefers-reduced-motion: reduce)").matches, NARROW = matchMedia("(max-width: 900px)");
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  /* ------------------------------------------------ camera of a drawing */
  function camera(svg) {
    var full = svg.getAttribute("viewBox").split(" ").map(Number), now = full.slice(), raf = 0;
    var shade = document.createElementNS(NS, "path");
    shade.setAttribute("class", "shade"); shade.setAttribute("fill-rule", "evenodd");
    svg.appendChild(shade);
    function put(v) {
      now = v;
      svg.setAttribute("viewBox", v.join(" "));
      shade.setAttribute("d", "M-3000 -3000H5000V4000H-3000ZM" + v[0] + " " + v[1] + "h" + v[2] + "v" + v[3] + "h" + -v[2] + "Z");
    }
    return function (view) {
      var from = now, t0 = null;
      cancelAnimationFrame(raf);
      if (STILL) { put(view); return; }
      raf = requestAnimationFrame(function step(t) {
        if (t0 === null) t0 = t;
        var u = Math.min(1, (t - t0) / 650), e = 1 - Math.pow(1 - u, 3);
        put(from.map(function (a, i) { return +(a + (view[i] - a) * e).toFixed(2); }));
        if (u < 1) raf = requestAnimationFrame(step);
      });
    };
  }

  var stories = $$(".scrolly").map(function (box) {
    var key = box.dataset.scrolly, steps = $$(".step", box), svg = box.querySelector(".pin .draw"), look = camera(svg), at = -1;
    steps.forEach(function (li) {                       // 3. the still picture of a step
      var pic = svg.cloneNode(true);
      $$(".marks, .shade", pic).forEach(function (el) { el.remove(); });
      pic.setAttribute("viewBox", li.dataset.view); pic.setAttribute("aria-hidden", "true"); pic.removeAttribute("aria-label"); pic.removeAttribute("role");
      pic.setAttribute("class", "draw step__pic");
      li.insertBefore(pic, li.firstChild);
    });
    return function () {
      if (NARROW.matches) return;
      var r = box.getBoundingClientRect();
      if (at >= 0 && (r.bottom < 0 || r.top > innerHeight)) return;
      var best = 0, dist = Infinity;
      steps.forEach(function (li, i) {
        var q = li.getBoundingClientRect(), d = Math.abs((q.top + q.bottom) / 2 - innerHeight / 2);
        if (d < dist) { dist = d; best = i; }
      });
      if (best === at) return;
      at = best;
      var player = (window.STARSFigures || {})[key], d = steps[at].dataset;
      look(d.view.split(" ").map(Number));
      if (player) { var seg = d.seg.split(" "); player.segment(+seg[0], +seg[1]); }
    };
  });

  /* ------------------------------------------------ opening: close on the robot, scrolling pulls back to all of Fig. 1 */
  var hero = document.querySelector(".hero"), heroSvg = hero.querySelector(".draw"), CLOSE = [14, 10, 494, 446], FULL = heroSvg.getAttribute("viewBox").split(" ").map(Number), whole = null;
  function smooth(a, b, x) { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }
  function opening() {
    var p = NARROW.matches ? 0 : STILL ? 1 : Math.max(0, -hero.getBoundingClientRect().top + 52) / Math.max(1, hero.offsetHeight - innerHeight + 52);
    if (p > 1.4) return;
    var u = smooth(0.24, 0.86, p), w = CLOSE[2] * Math.pow(FULL[2] / CLOSE[2], u), k = (w - CLOSE[2]) / (FULL[2] - CLOSE[2]);     // an even zoom
    heroSvg.setAttribute("viewBox", CLOSE.map(function (a, i) { return +(a + (FULL[i] - a) * k).toFixed(2); }).join(" "));
    heroSvg.setAttribute("preserveAspectRatio", "xMaxYMid meet");
    hero.style.setProperty("--text", (1 - smooth(0.06, 0.3, p)).toFixed(3));
    hero.style.setProperty("--cap", smooth(0.75, 0.95, p).toFixed(3));
    var player = (window.STARSFigures || {}).hero;
    if (player && whole !== (u > 0.5)) { whole = u > 0.5; if (whole) player.segment(0, player.duration); else player.segment(9.3, 13.7); }
  }

  /* ------------------------------------------------ rail */
  var links = $$(".rail__list a"), chapters = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
  function rail() {
    var line = innerHeight * 0.5;
    chapters.forEach(function (c, i) {
      var r = c.getBoundingClientRect(), p = Math.max(0, Math.min(1, (line - r.top) / r.height));
      links[i].style.setProperty("--p", p.toFixed(4));
      if (p > 0 && p < 1) links[i].setAttribute("aria-current", "true"); else links[i].removeAttribute("aria-current");
    });
  }

  var queued = false;
  function update() { queued = false; opening(); rail(); stories.forEach(function (f) { f(); }); }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  addEventListener("scroll", queue, { passive: true });
  addEventListener("resize", queue);
  update();

  /* ------------------------------------------------ contents on a phone */
  var bar = document.querySelector(".rail"), toggle = bar.querySelector(".rail__toggle");
  function open(on, back) { bar.classList.toggle("is-open", on); toggle.setAttribute("aria-expanded", String(on)); toggle.textContent = on ? "Close" : "Contents"; if (back) toggle.focus(); }
  toggle.addEventListener("click", function () { open(!bar.classList.contains("is-open")); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && bar.classList.contains("is-open")) open(false, true); });
  addEventListener("click", function (e) { if (bar.classList.contains("is-open") && !e.target.closest(".rail__toggle")) open(false); });

  /* ------------------------------------------------ copy */
  $$("[data-copy]").forEach(function (btn) {
    var target = document.getElementById(btn.dataset.copy), name = btn.textContent;
    btn.addEventListener("click", function () {
      function flash(text) { btn.textContent = text; setTimeout(function () { btn.textContent = name; }, 1800); }
      function select() { getSelection().selectAllChildren(target); flash("Selected, press Ctrl+C"); }
      if (!navigator.clipboard) { select(); return; }
      navigator.clipboard.writeText(target.textContent.trim()).then(function () { flash("Copied"); }, select);
    });
  });
})();
