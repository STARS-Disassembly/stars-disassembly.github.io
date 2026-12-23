/* STARS* project page: what scrolling drives. The page is complete without it.

   1. Contents bar: which section is being read.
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
      steps.forEach(function (li, i) { li.classList.toggle("is-current", i === at); });
      var player = (window.STARSFigures || {})[key], d = steps[at].dataset;
      look(d.view.split(" ").map(Number));
      if (player) { var seg = d.seg.split(" "); player.segment(+seg[0], +seg[1]); }
    };
  });

  /* ------------------------------------------------ rail */
  var links = $$(".rail__list a"), chapters = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
  var picked = -1;                                      // a clicked item stays marked until the reader scrolls, also where the page ends before its section
  function rail() {
    var at = picked;
    if (at < 0) chapters.forEach(function (c, i) { if (c.getBoundingClientRect().top < innerHeight / 2) at = i; });
    links.forEach(function (a, i) { if (i === at) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
  }
  links.forEach(function (a, i) { a.addEventListener("click", function () { picked = i; rail(); }); });
  ["wheel", "touchmove", "pointerdown", "keydown"].forEach(function (e) { addEventListener(e, function () { picked = -1; }, { passive: true }); });

  var queued = false;
  function update() { queued = false; rail(); stories.forEach(function (f) { f(); }); }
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
