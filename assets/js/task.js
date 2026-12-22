/* The complete disassembly as one task: five robot videos in the order of the disassembly, one of them large.

   Markup and data come from tools/build.py (task()). Without JavaScript the five videos stand side by side with the browser's controls.
   - A part that is done shows the last frame of its clip, a part that is still to come shows the first.
   - The clip plays while the row is in view and hands over to the next part at its end. The last part stays on its last frame.
   - Scrolling: the section is a pinned stage on a longer track. Scrolling on moves forward to the next part, scrolling back moves
     back. It never undoes what the clips have reached on their own. On a phone the row is swiped instead.
   - The agentic loop of Fig. 1 beside the row lights the module that the phase of the clip names. All other modules are pale.
   - Below: a bar on the time of the recording, pale while the robot waits and strong while it moves, with the stages as chapters and
     the key frames as their pictures. Two clocks: the recording, and the time in which the robot moves.
   window.STARSTask = { select(part), go(seconds of the clip), pause(true | false), state } */
(function () {
  "use strict";
  var root = document.querySelector("[data-task]");
  if (!root || !("IntersectionObserver" in window)) return;
  var STILL = matchMedia("(prefers-reduced-motion: reduce)").matches, NARROW = matchMedia("(max-width: 900px)"), NS = "http://www.w3.org/2000/svg";
  var CLIPS = JSON.parse(root.querySelector(".task__data").textContent);
  var ORDER = ["core", "approach1", "approach2", "approach3", "skill"];
  var MARK = { start: "Start", core: "Core", approach1: "1", approach2: "2", approach3: "3", skill: "Skill", finish: "Finish" };
  var SAYS = { start: "Start", core: "Core instance", approach1: "Approach instance, decision 1", approach2: "Approach instance, decision 2", approach3: "Approach instance, decision 3", skill: "Code-based skill", finish: "Finish" };
  var WORDS = { core: "orchestration and harness", approach1: "three decisions", approach2: "three decisions", approach3: "three decisions", skill: "no model calls" };     // the words inside Fig. 1
  function $(sel) { return root.querySelector(sel); }
  function el(tag, cls, parent) { var x = document.createElement(tag); if (cls) x.className = cls; if (parent) parent.appendChild(x); return x; }
  function write(x, text) { if (x.textContent !== text) x.textContent = text; }
  function clock(t) { t = Math.floor(t + 0.001); return Math.floor(t / 60) + ":" + ("0" + t % 60).slice(-2); }

  var tiles = Array.prototype.map.call(root.querySelectorAll(".tile"), function (li) { return { li: li, video: li.querySelector("video"), name: li.querySelector(".tile__name"), label: li.querySelector(".tile__label") }; });
  var row = $(".task__row"), stage = $(".task__stage"), chapters = $(".chapters"), frames = $(".frames"), head = $(".task__head"), toggle = $("[data-act=toggle]"), again = $("[data-act=again]");
  var s = { part: -1, phase: "", frame: -1, visible: false, paused: STILL, done: false }, want = null;

  /* ------------------------------------------------ the agentic loop of Fig. 1 */
  var loop = document.querySelector(".hero .draw").cloneNode(true), veils = {};
  loop.setAttribute("viewBox", "686 14 350 438"); loop.setAttribute("aria-hidden", "true"); loop.removeAttribute("role"); loop.removeAttribute("aria-label"); loop.removeAttribute("preserveAspectRatio");
  Array.prototype.forEach.call(loop.querySelectorAll(".movers, .shade"), function (x) { x.remove(); });
  var glows = Array.prototype.filter.call(loop.querySelectorAll("[data-m]"), function (x) {
    if (/^(core|approach|skill|d[123])$/.test(x.dataset.m)) return true;
    x.remove(); return false;
  });
  var PALE = { core: "M686 62H1036V150H686Z", next: "M850 150H1031V204H850Z", approach: "M738 204H1021V306H738Z", start: "M850 306H1031V357H850Z", skill: "M699 357H1021V437H699Z", result: "M698 150H820V204H738V357H698Z" };
  var marks = loop.querySelector(".marks");
  Object.keys(PALE).forEach(function (k) {
    var p = document.createElementNS(NS, "path");
    p.setAttribute("d", PALE[k]); p.setAttribute("class", "veil"); marks.parentNode.insertBefore(p, marks);
    veils[k] = p;
  });
  var edge = document.createElementNS(NS, "path");                  // hides the neighbours of the loop when the box is wider than it
  edge.setAttribute("d", "M0 0H1400V600H0ZM686 14h350v438h-350Z"); edge.setAttribute("fill", "#fff"); edge.setAttribute("fill-rule", "evenodd");
  loop.appendChild(edge);
  $(".task__loop").insertBefore(loop, $(".task__now"));
  function light(phase) {
    var lit = phase === "core" ? ["core", "next"].concat(s.part ? ["result"] : []) : phase === "skill" ? ["skill"] : phase === "approach3" ? ["approach", "start"] : ["approach"];
    Object.keys(veils).forEach(function (k) { veils[k].classList.toggle("is-lit", lit.indexOf(k) >= 0); });
    var on = phase === "core" || phase === "skill" ? [phase] : ["approach", "d" + phase.slice(-1)];
    glows.forEach(function (x) { x.style.opacity = on.indexOf(x.dataset.m) >= 0 ? 1 : 0; });
  }

  /* ------------------------------------------------ one part: its chapters and key frames */
  function span(c) { return c.segments[c.segments.length - 1].source[1] - c.segments[0].source[0]; }
  function build(c) {
    var t0 = c.segments[0].source[0], total = span(c);
    chapters.textContent = ""; frames.textContent = "";
    ORDER.forEach(function (phase) {
      var segs = c.segments.filter(function (g) { return g.phase === phase; }), len = segs.reduce(function (a, g) { return a + g.source[1] - g.source[0]; }, 0);
      var li = el("li", "", chapters), b = el("button", "chap", li);
      li.style.width = len / total * 100 + "%";
      b.type = "button"; b.dataset.phase = phase; b.setAttribute("aria-label", c.part + ", " + SAYS[phase]);
      var bar = el("span", "chap__bar", b);
      segs.forEach(function (g) { el("i", g.speed > 1 ? "is-waiting" : "", bar).style.width = (g.source[1] - g.source[0]) / len * 100 + "%"; });
      el("span", "chap__name", b).textContent = MARK[phase];
      b.addEventListener("click", function () { go(segs[0].clip[0]); });
    });
    c.stops.forEach(function (k, j) {
      var b = el("button", "frame", el("li", "", frames)), n = k.frame - 1;
      b.type = "button"; b.dataset.phase = k.stage; b.tabIndex = j ? -1 : 0;           // one tab stop, arrow keys inside it
      b.setAttribute("aria-label", c.part + ", key frame " + (j + 1) + " of " + c.stops.length + ", " + SAYS[k.stage]);
      b.style.backgroundPosition = n % 8 / 7 * 100 + "% " + Math.floor(n / 8) / 5 * 100 + "%";
      el("b", "", b).textContent = MARK[k.stage];
      b.addEventListener("click", function () { go(k.clip); });
    });
    frames.dataset.count = c.stops.length;
    write($(".task__total"), clock(total));
    write($(".task__motion-total"), clock(c.segments.reduce(function (a, g) { return a + (g.speed > 1 ? 0 : g.source[1] - g.source[0]); }, 0)));
  }
  frames.addEventListener("keydown", function (e) {
    var all = Array.prototype.slice.call(frames.querySelectorAll("button")), j = all.indexOf(document.activeElement);
    var k = { ArrowRight: j + 1, ArrowDown: j + 1, ArrowLeft: j - 1, ArrowUp: j - 1, Home: 0, End: all.length - 1 }[e.key];
    if (k === undefined || j < 0) return;
    e.preventDefault();
    if (all[k]) { all[j].tabIndex = -1; all[k].tabIndex = 0; all[k].focus(); }
  });

  /* ------------------------------------------------ one moment of the clip */
  function show(t) {
    var c = CLIPS[s.part], segs = c.segments, k = 0, n = 0, motion = 0;
    while (k + 1 < segs.length && t >= segs[k + 1].clip[0]) k++;
    var g = segs[k], src = Math.min(g.source[1], g.source[0] + (t - g.clip[0]) * g.speed);
    for (var i = 0; i < k; i++) if (segs[i].speed === 1) motion += segs[i].source[1] - segs[i].source[0];
    if (g.speed === 1) motion += src - g.source[0];
    src -= segs[0].source[0];
    write($(".task__elapsed"), clock(src)); write($(".task__motion"), clock(motion));
    head.style.left = src / span(c) * 100 + "%";
    var tile = tiles[s.part];
    write(tile.label, g.speed > 1 ? "waiting, " + g.speed + "\u00d7" : "real time");
    tile.label.classList.toggle("is-waiting", g.speed > 1);
    if (g.phase !== s.phase) {
      s.phase = g.phase;
      light(g.phase);
      write($(".task__module"), SAYS[g.phase]); write($(".task__words"), WORDS[g.phase]);
      Array.prototype.forEach.call(chapters.querySelectorAll("button"), function (b) { if (b.dataset.phase === g.phase) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
    }
    // a decision has one key frame, its end, marked during the whole decision. Otherwise the last key frame that was passed is marked.
    c.stops.forEach(function (x, j) { var a = /^approach/.test(g.phase); if (a ? x.stage === g.phase : t >= x.clip - 0.02) n = j; });
    if (n !== s.frame) {
      s.frame = n;
      Array.prototype.forEach.call(frames.querySelectorAll("button"), function (b, j) { if (j === n) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
      if (NARROW.matches) { var b = frames.children[n]; frames.scrollTo({ left: b.offsetLeft - (frames.clientWidth - b.offsetWidth) / 2, behavior: STILL ? "auto" : "smooth" }); }
    }
  }
  function now() { var v = tiles[s.part].video; return want === null ? v.currentTime : want; }
  function tick() { show(now()); if (!tiles[s.part].video.paused) requestAnimationFrame(tick); }

  /* ------------------------------------------------ playing */
  function sync() {
    tiles.forEach(function (x, i) {
      if (i === s.part && s.visible && !s.paused && !s.done) x.video.play().catch(function (e) { if (e.name === "NotAllowedError") pause(true); });
      else x.video.pause();
    });
    write(toggle, s.paused || s.done ? "Play" : "Pause");
  }
  function pause(p) { s.paused = p; sync(); }
  function go(t) {
    var v = tiles[s.part].video;
    s.done = false; want = t;
    function seek() { if (v === tiles[s.part].video && want !== null) v.currentTime = want + 0.01; }
    if (v.readyState) seek();
    else { v.addEventListener("loadedmetadata", seek, { once: true }); v.preload = "auto"; v.load(); }
    show(t); sync();
  }
  function select(i, quiet) {
    if (i === s.part) return;
    s.part = i; s.phase = ""; s.frame = -1; s.done = false; want = null;
    tiles.forEach(function (x, k) {
      x.li.classList.toggle("is-done", k < i); x.li.classList.toggle("is-now", k === i);
      if (k === i) x.name.setAttribute("aria-current", "true"); else x.name.removeAttribute("aria-current");
      if (k !== i) write(x.label, "");
    });
    var held = document.activeElement, list = chapters.contains(held) ? chapters : frames.contains(held) ? frames : null;
    build(CLIPS[i]);
    if (list) (list.querySelector('[data-phase="' + held.dataset.phase + '"][tabindex="0"], .chap[data-phase="' + held.dataset.phase + '"]') || list.querySelector("button")).focus({ preventScroll: true });
    if (tiles[i].video.readyState && tiles[i].video.currentTime > 0) go(0); else { show(0); sync(); }
    if (NARROW.matches && !quiet) row.scrollTo({ left: tiles[i].li.offsetLeft - row.offsetLeft - 20, behavior: STILL ? "auto" : "smooth" });
  }
  tiles.forEach(function (x, i) {
    x.video.controls = false; x.video.muted = true;
    x.video.addEventListener("play", tick);
    x.video.addEventListener("seeked", function () { if (i === s.part) { want = null; show(x.video.currentTime); } });
    x.video.addEventListener("ended", function () { if (i !== s.part) return; if (i + 1 < tiles.length) select(i + 1); else { s.done = true; sync(); } });
    x.li.addEventListener("click", function () { select(i); });
  });
  toggle.addEventListener("click", function () { if (s.done) { s.paused = false; s.part = -1; select(0); } else pause(!s.paused); });
  again.addEventListener("click", function () { s.paused = false; s.part = -1; select(0); });

  /* ------------------------------------------------ scrolling and swiping */
  var step = null, rest = 0;
  function scrolled() {
    if (NARROW.matches) return;
    var r = root.getBoundingClientRect(), way = r.height - stage.offsetHeight, k = Math.max(0, Math.min(4, Math.floor((stage.getBoundingClientRect().top - r.top) / Math.max(1, way) * 5)));
    if (step !== null && (k > step && k > s.part || k < step && k < s.part)) select(k);
    step = k;
  }
  addEventListener("scroll", scrolled, { passive: true });
  row.addEventListener("scroll", function () {
    if (!NARROW.matches) return;
    clearTimeout(rest);
    rest = setTimeout(function () {
      var best = 0, d = Infinity;
      tiles.forEach(function (x, i) { var q = Math.abs(x.li.getBoundingClientRect().left - 20); if (q < d) { d = q; best = i; } });
      if (row.scrollLeft + row.clientWidth >= row.scrollWidth - 4) best = Math.max(best, s.part);    // the end of the row holds more than one part
      select(best, true);
    }, 160);
  }, { passive: true });

  root.classList.add("is-running");
  select(0, true); scrolled();
  new IntersectionObserver(function (es) { s.visible = es[es.length - 1].isIntersecting; sync(); }, { threshold: 0.55 }).observe(row);
  window.STARSTask = { select: select, go: go, pause: pause, state: s, tiles: tiles };
})();
