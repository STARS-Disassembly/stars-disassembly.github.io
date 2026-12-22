#!/usr/bin/env python3
"""Build index.html from src/index.html, assets/data/site.json and assets/data/results.json (standard library only).

  python3 tools/build.py          write index.html and list what is still a placeholder
  python3 tools/build.py --check  exit 1 when index.html is out of date
"""
import json, math, re, sys
from html import escape
from pathlib import Path

import figures

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "assets/data/site.json").read_text("utf-8"))
BOARDS = json.loads((ROOT / "assets/data/boards.json").read_text("utf-8"))
RES = json.loads((ROOT / "assets/data/results.json").read_text("utf-8"))
VIDEOS = json.loads((ROOT / "assets/data/videos.json").read_text("utf-8"))["clips"]
PAPER = json.loads((ROOT / "assets/data/paper.json").read_text("utf-8"))
OPEN = []                                   # placeholders found while building
PI = '<span class="pi">&pi;<sub>0.5</sub></span>'

ABSTRACT = (ROOT / "src/abstract.txt").read_text("utf-8").strip()
SERIES = {  # name, fill; the palette of the paper's figures
    "direct": ("Direct Control", "var(--direct)"),
    "harness": (f"Harness with {PI}", "var(--harness)"),
    "online": ("Online STARS", "var(--online)"),
    "stars_star": ("STARS*", "var(--stars)"),
    "offline_plus": ("Offline+ STARS*", "url(#hatch)"),
}
KIND_COLOURS = [("CPU fan", "#E8452C"), ("RAM", "#FFD23C"), ("Connector", "#FF3EB5"), ("Graphics card", "#3A86FF"),
                ("CPU", "#00D5E0"), ("CPU socket lever", "#B26BFF")]
UNSEEN = ('<li data-series="unseen"><svg class="chart-legend__swatch chart-legend__swatch--halo" viewBox="0 0 15 12" aria-hidden="true">'
          '<rect x="1" y="1" width="13" height="10" fill="#8A8A8A" stroke="#fff" stroke-width="2.4"/></svg><span>Unseen part</span></li>')
SPRITE = """  <svg class="sprite" aria-hidden="true" focusable="false">
    <defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="#FFD23C"/><path d="M0 0V7" stroke="#14171C" stroke-width="1.6"/></pattern></defs>
  </svg>"""


# ---------------------------------------------------------------- links, figures

def link(key, text):
    href = SITE["links"][key]
    if href:
        return f'<a href="{escape(href)}" rel="noopener">{text}</a>'
    OPEN.append(f"links.{key}")
    return f'<span class="links__off">{text} not yet available</span>'


CONTROLS = """<div class="fig-bar" hidden><button type="button" data-act="toggle">Pause</button><button type="button" data-act="replay">Replay</button></div>"""

def algorithm():
    """Algorithm 1 from paper.json, with one count of lines over the four stages."""
    out, line = [], 1
    for p in next(s for s in PAPER["sections"] if s["id"] == "procedure")["parts"]:
        loop = f'For each {p["for_each"]}' if "for_each" in p else f'Repeat until {p["repeat_until"]}' if "repeat_until" in p else ""
        steps = "".join(f"<li>{escape(s)}</li>" for s in p["steps"])
        out.append(f'<li class="algo__stage"><h3>{p["title"]}</h3>' + (f'<p class="algo__loop">{loop}</p>' if loop else "")
                   + f'<ol start="{line}">{steps}</ol>')
        line += len(p["steps"])
        if "finally" in p:
            out[-1] += f'<ol start="{line}"><li>{escape(p["finally"])}</li></ol>'
            line += 1
        out[-1] += "</li>"
    return "".join(out)


def task_row():
    """The five robot videos in the order of the disassembly. assets/js/task.js makes one task of them."""
    return "".join(
        f'<li class="tile"><button type="button" class="tile__name">{c["part"]}</button><div class="tile__pic"><video muted playsinline controls preload="none" width="{c["width"]}" height="{c["height"]}" src="{c["file"]}" poster="{c["poster"]}" aria-label="Robot video, {c["part"]}"></video>'
        f'<img class="tile__end" src="{c["poster"].replace(".webp", "_end.webp")}" width="{c["width"]}" height="{c["height"]}" loading="lazy" alt=""><p class="tile__label" aria-hidden="true"></p></div></li>' for c in VIDEOS)


UNSEEN_BOARDS = [f"Board {b}" for b in "ABCDE"]


def pooled(group):
    """Successes and approaches over all five unseen boards."""
    return tuple(sum(v) for v in zip(*(map(int, row(b, group)["cells"][5].split("/")) for b in UNSEEN_BOARDS)))


def counts():
    """Every count that stands beside a rate in the text, from results.json."""
    of = lambda s, n: f"{s} of {n}"
    cell = lambda b, g: of(*row(b, g)["cells"][5].split("/"))
    s, h = pooled("stars_star"), pooled("harness")
    return {"unseen_stars": f"{100 * s[0] / s[1]:.1f}%", "unseen_harness": f"{100 * h[0] / h[1]:.1f}%", "n_unseen_stars": of(*s), "n_unseen_harness": of(*h),
            "n_source_stars": cell("Source board", "stars_star"), "n_source_harness": cell("Source board", "harness"), "n_ad_stars": cell("Boards A to D", "stars_star"), "n_ad_harness": cell("Boards A to D", "harness"),
            "n_e_stars": cell("Board E", "stars_star"), "n_e_direct": cell("Board E", "direct")}


def approach_marks():
    """One mark per approach of STARS* on the unseen boards: a column per board, a row per component kind, the successful ones filled."""
    head = "".join(f'<th scope="col">{b}</th>' for b in UNSEEN_BOARDS)
    out = [f'<table class="approaches"><thead><tr><td></td>{head}</tr></thead><tbody>']
    for i, kind in enumerate(RES["kinds"]):
        cells = []
        for b in UNSEEN_BOARDS:
            c = row(b, "stars_star")["cells"][i]
            if "/" not in c:
                cells.append(f'<td><span class="visually-hidden">none on this board</span></td>')
                continue
            s, n = map(int, c.split("/"))
            marks = "".join(f'<rect x="{k % 10 * 20 + 1}" y="{k // 10 * 20 + 1}" width="17" height="17"{"" if k < s else " class=" + chr(34) + "miss" + chr(34)}/>' for k in range(n))
            cells.append(f'<td><svg viewBox="0 0 200 {math.ceil(n / 10) * 20}" role="img" aria-label="{s} of {n}">{marks}</svg></td>')
        out.append(f'<tr><th scope="row">{kind}</th>{"".join(cells)}</tr>')
    foot = "".join("<td>{} of {}</td>".format(*row(b, "stars_star")["cells"][5].split("/")) for b in UNSEEN_BOARDS)
    return "".join(out) + f'</tbody><tfoot><tr><th scope="row">All parts</th>{foot}</tr></tfoot></table>'


# ---------------------------------------------------------------- charts (inline SVG)

def legend(items):
    return '<ul class="chart-legend">' + "".join(
        f'<li data-series="{k}"><svg class="chart-legend__swatch" viewBox="0 0 15 12" aria-hidden="true"><rect width="15" height="12" fill="{c}"/></svg><span>{name}</span></li>'
        for k, name, c in items) + "</ul>"


def series_legend(keys):
    return legend([(k, *SERIES[k]) for k in keys])


def text(x, y, s, cls="", anchor="middle"):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="{cls}">{s}</text>'


def bar(x, y0, y, w, key):
    return f'<rect class="bar" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{y0 - y:.1f}" fill="{SERIES[key][1]}"/>'


def err(x, lo, hi, cap=3.5):
    return f'<path class="err" d="M{x:.1f} {lo:.1f}V{hi:.1f}M{x - cap:.1f} {lo:.1f}h{2 * cap}M{x - cap:.1f} {hi:.1f}h{2 * cap}"/>'


def svg(w, h, body, label):
    return f'<svg class="svgchart" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">{"".join(body)}</svg>'


def axis(x0, x1, y, ticks, fmt=str):
    return [f'<path class="grid" d="M{x0} {y(t):.1f}H{x1}"/>' + text(x0 - 6, y(t) + 4, fmt(t), "tick", "end") for t in ticks]


def wilson(s, n, z=1.959964):
    p = s / n
    c, d = p + z * z / (2 * n), 1 + z * z / n
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * p, 100 * (c - h) / d, 100 * (c + h) / d


def row(board, group):
    b = next(b for b in RES["boards"] if b["name"] == board)
    return next(r for r in b["rows"] if r["group"] == group)


def chart_success():
    W, B = 900, 400
    y = lambda v: B - v * 3.6
    out, says = axis(48, W, y, (0, 25, 50, 75, 100)), []
    for i, b in enumerate(("Source board", "Board A", "Board B", "Board C", "Board D", "Board E")):
        cx = 48 + (W - 48) / 6 * (i + .5)
        for j, g in enumerate(("stars_star", "harness")):
            s, n = map(int, row(b, g)["cells"][5].split("/"))
            p, lo, hi = wilson(s, n)
            x = cx + (j - .5) * 56
            out += [bar(x - 25, B, y(p), 50, g), err(x, y(lo), y(hi), 6), text(x, y(hi) - 8, f"{p:.0f}", "val is-main" if g == "stars_star" else "val")]
            says.append(f"{b} {'STARS*' if g == 'stars_star' else 'Harness'} {s}/{n}")
        out.append(text(cx, B + 26, b))
    out.append(f'<path class="base" d="M48 {B}H{W}"/>')
    return svg(W, B + 36, out, "Approach success rate. " + ", ".join(says))


def chart_decisions():
    W, B = 900, 400
    y = lambda v: B - (math.log10(v) - math.log10(3)) / (math.log10(600) - math.log10(3)) * 380
    xs = [120 + i * 220 for i in range(4)]
    out, says = axis(48, W, y, (10, 100)), []
    for g in ("direct", "stars_star"):
        v = RES["distance_per_decision_mm"][g]
        pts = " ".join(f"{x:.1f},{y(m[0]):.1f}" for x, m in zip(xs, v))
        out += [f'<polyline points="{pts}" fill="none" stroke="#14171C" stroke-width="8" stroke-linejoin="round"/><polyline points="{pts}" fill="none" stroke="{SERIES[g][1]}" stroke-width="5.4" stroke-linejoin="round"/>']
        out += [err(x, y(m[1]), y(m[2]), 6) for x, m in zip(xs, v)]
        out += [f'<circle cx="{x}" cy="{y(m[0]):.1f}" r="9" fill="{SERIES[g][1]}" stroke="#14171C" stroke-width="1.4"/>' for x, m in zip(xs, v)]
        for i, (x, m) in enumerate(zip(xs, v)):
            label = f"{m[0]:.0f}" if m[0] >= 100 else f"{m[0]:.1f}"
            if g == "direct":
                out.append(text(x + 15, y(m[0]) - 14, label, "val", "start"))
            elif i:                         # as in the paper, the shared start is labelled once
                out.append(text(x - 15, y(m[0]) + 26, label, "val is-main", "end"))
        says.append(f"{SERIES[g][0]}, after each decision: " + ", ".join(f"{m[0]:.1f}" for m in v[1:]))
    out += [text(x, B + 26, s) for x, s in zip(xs, ("Start", "Decision 1", "Decision 2", "Decision 3"))]
    out.append(f'<path class="base" d="M48 {B}H{W}"/>')
    return svg(W, B + 36, out, "Mean distance to the start pose in mm. " + ". ".join(says))


def hbars(col, unit):
    """Horizontal bars of Time or Tokens on board E, as HTML so that they reflow."""
    rows = [(g, row("Board E", g)[col]) for g in SERIES]
    num = lambda r: float(r[:-1]) * (1000 if r[-1] == "M" else 1) if r[-1] in "kM" else float(r)
    top = max(num(r) for _, r in rows)
    return '<dl class="hbars">' + "".join(
        f'<div class="hbars__row hbars__row--{g}"><dt>{SERIES[g][0]}</dt><dd><i class="fill--{g}" style="width: {num(r) / top * 100:.2f}%"></i><b>{r}{unit}</b></dd></div>' for g, r in rows) + "</dl>"


def stages():
    out = []
    for g in ("online", "stars_star", "offline_plus"):
        r = row("Board E", g)
        s, n = map(int, r["cells"][5].split("/"))
        out.append(f'<li><div class="stages__bar fill--{g}" style="--v: {100 * s / n:.2f}"><b>{100 * s / n:.1f}<small>%</small></b></div>'
                   f'<h3>{SERIES[g][0]}</h3><p>{s} of {n} approaches<br>{RES["precision_mm"]["All parts"][g][0]:.1f} mm, {r["time"]} min, {r["tokens"]} tokens</p></li>')
    return f'<ol class="stages">{"".join(out)}</ol>'


def chart_precision():
    keys, W, B, out, says = ("direct", "online", "stars_star", "offline_plus"), 1320, 400, [], []
    y = lambda v: B - v * 7.4
    out += axis(40, W, y, (0, 10, 20, 30, 40, 50))
    for k, (kind, d) in enumerate(RES["precision_mm"].items()):
        cx = 40 + (W - 40) / 6 * (k + .5)
        for i, g in enumerate(keys):
            m, lo, hi = d[g]
            x = cx + (i - 1.5) * 45
            out += [bar(x - 20, B, y(m), 40, g), err(x, y(lo), y(hi), 5), text(x, y(hi) - 7, f"{m:.1f}", "val is-main" if g == "stars_star" else "val")]
        out.append(text(cx, B + 27, kind, "is-main" if kind == "All parts" else ""))
        says.append(f"{kind}: " + ", ".join(f"{SERIES[g][0]} {d[g][0]:.1f} mm" for g in keys))
    out.append(f'<path class="base" d="M40 {B}H{W}"/>')
    return svg(W, B + 38, out, "Mean distance to the start pose. " + ". ".join(says))


# ---------------------------------------------------------------- board photographs and table

def boards():
    out, colour = [], dict(KIND_COLOURS)
    for b in BOARDS:
        marks = []
        for i, m in enumerate(b["marks"]):
            label = m["kind"] + (", unseen" if m["unseen"] else "") + (", under the CPU fan" if m["under_fan"] else "")
            line = "".join(f'<path class="mark__{c}" pathLength="1" d="{m["d"]}"/>' for c in (("back", "dash") if m["under_fan"] else ("halo", "line") if m["unseen"] else ("line",)))
            if m["under_fan"]:
                line = line.replace(' pathLength="1"', "")
            marks.append(f'<g class="mark{" mark--under" if m["under_fan"] else ""}" data-kind="{m["kind"]}" data-label="{label}"{" data-unseen" if m["unseen"] else ""} style="--c: {colour[m["kind"]]}; --i: {i}">{line}</g>')
        says = ", ".join(m["kind"] + (" (unseen)" if m["unseen"] else "") for m in b["marks"])
        name = b["name"] + ("" if b["name"] == "Source board" else " <span>unseen</span>")
        out.append(f'<li class="board"><div class="board__pic"><img src="assets/img/{b["file"]}" width="960" height="720" loading="lazy" alt="{b["name"]}"><svg viewBox="0 0 960 720" role="img" aria-label="Marked: {says}">{"".join(marks)}</svg></div>'
                   f'<p>{name}<span class="board__tag"></span></p></li>')
    return "".join(out)


def table():
    head = "".join(f'<th scope="col">{c}</th>' for c in RES["kinds"] + ["All parts", "Time (min)", "Tokens"])
    out = [f'<table class="rt"><thead><tr><th scope="col" class="rt__method">Board, method</th>{head}</tr></thead><tbody>']
    out.append('<tr><th scope="rowgroup" class="rt__method rt__group">Success region (mm)</th>' + "<td></td>" * 8 + "</tr>")
    for r in RES["success_region_mm"]:
        out.append(f'<tr><th scope="row" class="rt__method"><var>{r[0]}</var></th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "<td></td>" * 3 + "</tr>")
    for b in RES["boards"]:
        parts = "".join(f"<td>{c}</td>" for c in b["parts"]) + "<td></td>" * 2 if b["parts"] else "<td></td>" * 8
        label = b["name"] + (", parts" if b["parts"] else "")
        out.append(f'<tr class="rt__first rt__parts"><th scope="rowgroup" class="rt__method rt__group">{label}</th>{parts}</tr>')
        for r in b["rows"]:
            cls = ' class="is-stars"' if r["group"] == "stars_star" else ""
            out.append(f'<tr{cls}><th scope="row" class="rt__method">{SERIES[r["group"]][0]}</th>' + "".join(f"<td>{c}</td>" for c in r["cells"] + [r["time"], r["tokens"]]) + "</tr>")
    return "\n".join(out) + "</tbody></table>"


# ---------------------------------------------------------------- page

def build():
    s = SITE
    short, subtitle = s["title"].split(": ", 1)
    if not s["arxiv_id"]:
        OPEN.append("arxiv_id")
    if s["organization"] == "ORGANIZATION-NAME":
        OPEN.append("organization")
        og = "  <!-- canonical and og:url appear once site.json names the organization -->"
    else:
        url = f"https://{s['organization'].lower()}.github.io/"
        og = f'  <link rel="canonical" href="{url}">\n  <meta property="og:url" content="{url}">'
    bibtex = (f"@misc{{liu2026stars,\n  title         = {{{{{s['title']}}}}},\n  author        = {{{' and '.join(a['name'] for a in s['authors'])}}},\n"
              f"  year          = {{2026}},\n  eprint        = {{{s['arxiv_id'] or 'ARXIV-ID'}}},\n  archivePrefix = {{arXiv}}\n}}")
    values = {
        **{k: escape(s[k]) for k in ("title", "short", "description", "venue", "affiliation")},
        "subtitle": escape(subtitle), "og_url": og, "sprite": SPRITE, "abstract": escape(ABSTRACT), "bibtex": escape(bibtex),
        "authors": "".join(f'<span class="author">{escape(a["name"])}{"<sup>*</sup>" if a.get("corresponding") else ""}</span>' for a in s["authors"]),
        "links": link("paper", "Paper") + link("code", "Code"),
        "action": f'<a class="button" href="{escape(SITE["links"]["paper"])}" rel="noopener">Read the paper</a>' if SITE["links"]["paper"] else '<a class="button" href="#system">See how it works</a>',
        "fig_overview": figures.overview(), "fig_system": figures.system(), "controls": CONTROLS,
        "task_row": task_row(), "task_data": json.dumps([{k: c[k] for k in ("part", "segments", "stops")} for c in VIDEOS], separators=(",", ":")),
        "approach_marks": approach_marks(), **counts(), "algorithm": algorithm(), 
        "boards": boards(), "boards_legend": legend([(k, k, c) for k, c in KIND_COLOURS]).replace("</ul>", UNSEEN + "</ul>"),
        "legend_success": series_legend(("stars_star", "harness")), "legend_decisions": series_legend(("direct", "stars_star")),
        "legend_precision": series_legend(("direct", "online", "stars_star", "offline_plus")),
        "chart_success": chart_success(), "chart_decisions": chart_decisions(), "chart_precision": chart_precision(), "table": table(),
        "bars_time": hbars("time", " min"), "bars_tokens": hbars("tokens", ""), "stages": stages(), "pi": PI,
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], (ROOT / "src/index.html").read_text("utf-8"))


html = build()
target = ROOT / "index.html"
if "--check" in sys.argv:
    sys.exit(0 if target.exists() and target.read_text("utf-8") == html else "index.html is out of date, run tools/build.py")
target.write_text(html, "utf-8")
print("index.html written")
print("Still placeholders:\n  " + "\n  ".join(dict.fromkeys(OPEN)) if OPEN else "No placeholders left")
