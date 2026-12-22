/* STARS* project page: the animated figures.

   Every figure is complete in index.html. Without JavaScript, with reduced motion and in print that complete state shows.
   1. Drawings (figure[data-draw]): plays the timeline that tools/figures.py wrote next to the SVG. segment(a, b) loops one
      part of it, which is how the scroll steps in main.js drive a pinned figure.
   2. Boards: the legend picks out one kind.

   Classic script, no modules and no fetch, so the page also works from file://. window.STARSFigures holds the players. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var MOTION = !matchMedia("(prefers-reduced-motion: reduce)").matches && "IntersectionObserver" in window;
  var players = window.STARSFigures = {};
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function clamp(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function ease(x) { return 0.5 - 0.5 * Math.cos(Math.PI * clamp(x)); }

  // Calls step(dt) on every frame while on() holds; wake() starts it again.
  function ticker(on, step) {
    var raf = 0, last = null;
    function frame(now) {
      raf = 0;
      if (!on()) { last = null; return; }
      var dt = last === null ? 0 : Math.min((now - last) / 1000, 0.1);   // a stalled tab never skips ahead
      last = now;
      step(dt);
      raf = requestAnimationFrame(frame);
    }
    return function wake() { if (!raf && on()) { last = null; raf = requestAnimationFrame(frame); } };
  }

  function whenVisible(el, threshold, fn) {
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }, { threshold: threshold }).observe(el);
  }

  // The Pause / Play and Replay buttons under a figure.
  function bar(root, s, actions) {
    var toggle = root.querySelector("[data-act=toggle]"), replay = root.querySelector("[data-act=replay]");
    root.querySelector(".fig-bar").hidden = false;
    toggle.addEventListener("click", actions.toggle);
    replay.addEventListener("click", actions.replay);
    return function () {
      toggle.textContent = s.paused || s.done ? "Play" : "Pause";
    };
  }

  /* ---------------------------------------------------------------- 1. drawings */

  function along(route, u) {
    var goal = clamp(u) * route.len, p = route.p;
    for (var i = 1; i < p.length; i++) {
      var l = route.l[i];
      if (goal <= l || i === p.length - 1) {
        var f = l ? Math.min(1, goal / l) : 0;
        return [p[i - 1][0] + f * (p[i][0] - p[i - 1][0]), p[i - 1][1] + f * (p[i][1] - p[i - 1][1])];
      }
      goal -= l;
    }
  }

  function drawing(root) {
    var data = JSON.parse(root.querySelector(".timeline").textContent), movers = root.querySelector(".movers");
    var parts = {};
    $$("[data-m]", root).forEach(function (el) { (parts[el.dataset.m] = parts[el.dataset.m] || { els: [], tr: [] }).els.push(el); });
    var free = data.tracks.filter(function (tr) {
      if (tr.m) { parts[tr.m].tr.push(tr); return false; }
      tr.el = document.createElementNS(NS, tr.k === "tok" ? "g" : "circle");
      if (tr.k === "tok") {
        tr.el.setAttribute("class", "token token--" + tr.c);
        tr.el.innerHTML = '<circle r="11" class="token__halo"/><circle r="6.5"/>';
        tr.l = [0]; tr.len = 0;
        for (var i = 1; i < tr.p.length; i++) { tr.l[i] = Math.hypot(tr.p[i][0] - tr.p[i - 1][0], tr.p[i][1] - tr.p[i - 1][1]); tr.len += tr.l[i]; }
      } else {
        tr.el.setAttribute("class", "ring"); tr.el.setAttribute("cx", tr.p[0]); tr.el.setAttribute("cy", tr.p[1]);
      }
      movers.appendChild(tr.el);
      return true;
    });

    function show(t) {
      Object.keys(parts).forEach(function (m) {
        var v = 0, off = 1, lift = 0;
        parts[m].tr.forEach(function (tr) {
          if (tr.k === "glow") v = Math.max(v, Math.min(ease((t - tr.a) / 0.25), ease((tr.b - t) / 0.35)));
          else if (tr.k === "draw") { off = 1 - ease((t - tr.a) / (tr.b - tr.a)); v = off < 1 ? ease((tr.e - t) / 0.4) : 0; }
          else lift = Math.min(ease((t - tr.a) / 0.25), ease((tr.b - t) / 0.25));
        });
        parts[m].els.forEach(function (el) {
          if (el.classList.contains("shackle")) { el.setAttribute("transform", lift ? "translate(0 " + (-2.6 * lift).toFixed(2) + ") rotate(" + (-24 * lift).toFixed(1) + " 3 8)" : ""); return; }
          el.style.opacity = v.toFixed(3);
          if (el.classList.contains("trace")) el.style.strokeDashoffset = off.toFixed(3);
        });
      });
      free.forEach(function (tr) {
        var u = (t - tr.a) / (tr.b - tr.a);
        if (u <= 0 || u >= 1) { tr.el.style.opacity = 0; return; }
        if (tr.k === "tok") {
          var q = along(tr, ease(u));
          tr.el.setAttribute("transform", "translate(" + q[0].toFixed(1) + " " + q[1].toFixed(1) + ")");
          tr.el.style.opacity = Math.min(1, u * 8, (1 - u) * 8).toFixed(3);
        } else {
          tr.el.setAttribute("r", (tr.r * (1 + 0.9 * (1 - (1 - u) * (1 - u)))).toFixed(1));
          tr.el.style.opacity = Math.pow(1 - u, 1.3).toFixed(3);
        }
      });
    }

    // On a narrow screen the drawing scrolls sideways: the view follows the active panel until the reader moves it.
    var box = root.querySelector(".fig__scroll"), follow = true, at = null;
    ["wheel", "touchmove", "keydown"].forEach(function (e) { box.addEventListener(e, function () { follow = false; }, { passive: true }); });
    function pan(t) {
      var x = 0;
      data.focus.forEach(function (f) { if (t >= f[0]) x = f[1]; });
      if (x === at || !follow || box.scrollWidth <= box.clientWidth) return;
      at = x;
      box.scrollTo({ left: x * box.scrollWidth, behavior: "smooth" });
    }

    var s = { t: 0, from: 0, stop: data.duration, rest: 0, visible: false, paused: false, done: false };
    var wake = ticker(function () { return s.visible && !s.paused && !s.done; }, function (dt) {
      if (s.rest > 0) { s.rest -= dt; if (s.rest > 0) return; s.t = s.from; }
      s.t += dt;
      if (s.t >= s.stop) {                          // hold the end of a pass for a moment, then play it again
        if (data.loop && s.from === 0 && s.stop === data.duration) s.t %= data.duration;
        else { s.t = s.stop - 0.001; s.rest = 1; }
      }
      show(s.t); label();
      if (!s.done) pan(s.t);
    });
    var label = bar(root, s, {
      toggle: function () { s.paused = !s.paused; label(); wake(); },
      replay: function () { s.t = s.from; s.rest = 0; s.paused = false; follow = true; at = null; label(); show(s.t); wake(); }
    });
    root.classList.add("is-animated");
    addEventListener("beforeprint", function () { show(-1); });
    whenVisible(root, 0.3, function (on) { s.visible = on; wake(); });
    show(0); label();
    function segment(a, b) { s.from = s.t = a; s.stop = b; s.rest = 0; if (!s.paused) show(a); wake(); }
    return { segment: segment, seek: function (t) { s.paused = true; s.done = false; s.t = t; show(t); label(); }, state: s, duration: data.duration };
  }

  /* -------------------------------------------------------- 2. boards */

  function boards(root) {
    var legend = root.querySelector(".chart-legend"), list = root.querySelector(".boards"), held = null;
    var marks = $$(".mark", list);
    function pick(key) {
      list.classList.toggle("is-picking", !!key);
      marks.forEach(function (m) { m.classList.toggle("is-picked", key === "unseen" ? m.hasAttribute("data-unseen") : m.dataset.kind === key); });
    }
    $$("li", legend).forEach(function (li) {
      var b = document.createElement("button"), key = li.dataset.series;
      b.type = "button"; b.setAttribute("aria-pressed", "false");
      while (li.firstChild) b.appendChild(li.firstChild);
      li.appendChild(b);
      b.addEventListener("click", function () {
        held = held === key ? null : key;
        $$("button", legend).forEach(function (o) { o.setAttribute("aria-pressed", String(o === b && held === key)); });
        pick(held);
      });
      b.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") pick(key); });
      b.addEventListener("pointerleave", function () { pick(held); });
    });
    $$(".board", list).forEach(function (li) {
      var tag = li.querySelector(".board__tag");
      $$(".mark", li).forEach(function (m) {
        m.addEventListener("pointerenter", function () { tag.textContent = m.dataset.label; m.classList.add("is-hover"); });
        m.addEventListener("pointerleave", function () { tag.textContent = ""; m.classList.remove("is-hover"); });
      });
    });
  }

  function guard(key, el, fn) {              // a figure whose script fails stays the complete still figure
    if (!el) return;
    try { players[key] = fn(el); } catch (err) { el.classList.remove("is-animated"); console.error("Figure " + key + ":", err); }
  }

  if (MOTION) {
    $$("figure[data-draw]").forEach(function (f) { guard(f.dataset.key, f, drawing); });
  }
  guard("boards", document.querySelector("[data-boards]"), boards);
})();
