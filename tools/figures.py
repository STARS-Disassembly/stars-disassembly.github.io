"""The two animated drawings, as inline SVG plus the timeline that assets/js/figures.js plays over them (standard library only).

Coordinates are those of the paper's drawings. The drawing is always complete: the timeline only adds marks on top
(a glow around a box, a token that travels along an arrow, a ring, a line drawn along a path) and opens and closes the lock.
"""
import json
from math import cos, sin, radians

NAVY, BLUE, GREEN, ORANGE, INK, GREY = "#274377", "#3961AD", "#326359", "#D06925", "#1E1E1E", "#767676"
B1, B2, G1, G2, G3, O1, K1, K0 = "#D9E2F2", "#9BB2DE", "#D8EBE7", "#99CBC1", "#6CB4A6", "#FBE7DA", "#ECECEC", "#F7F7F7"
BROWN, SOFT, TEAL = "#894920", "#3F3F3F", "#499082"
CLAUDE = "M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z"
ASTRA = "M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z"


class Drawing:
    def __init__(self):
        self.out, self.marks, self.tracks = [], [], []

    # ------------------------------------------------------------ drawing
    def box(self, x0, y0, x1, y1, fill="#fff", stroke=GREY, r=6, sw=2, glow=None, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if glow:
            self.marks.append(f'<rect class="glow" data-m="{glow}" x="{x0 - 2}" y="{y0 - 2}" width="{x1 - x0 + 4}" height="{y1 - y0 + 4}" rx="{r + 2}"/>')

    def head(self, x0, y0, x1, y1, fill, stroke, r=9):
        """The filled title band of a panel whose frame is drawn over it."""
        self.out.append(f'<path d="M{x0} {y1}V{y0 + r}a{r} {r} 0 0 1 {r}-{r}H{x1 - r}a{r} {r} 0 0 1 {r} {r}V{y1}Z" fill="{fill}"/>')

    def t(self, x, y, s, size=18, fill=INK, bold=False, anchor="middle", italic=False, extra=""):
        cls = " ".join(c for c, on in (("b", bold), ("i", italic)) if on)
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>{s}</text>')

    def arrow(self, pts, colour=INK, w=5, head=12):
        """A polyline with a filled head at its last point. Returns the points, the route of a token."""
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        L = max(abs(x1 - x0), abs(y1 - y0)); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        bx, by = x1 - ux * head, y1 - uy * head; k = head * .62
        line = pts[:-1] + [(bx + ux, by + uy)]
        self.out.append(f'<path d="M{"L".join(f"{x:g} {y:g}" for x, y in line)}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linejoin="round"/>'
                        f'<path d="M{x1:g} {y1:g}L{bx - uy * k:g} {by + ux * k:g}L{bx + uy * k:g} {by - ux * k:g}Z" fill="{colour}"/>')
        return pts

    def img(self, x0, y0, x1, y1, name, r=5, stroke=GREY, glow=None, sw=1.6):
        self.out.append(f'<svg x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"><image href="assets/img/fig/{name}.webp" width="100%" height="100%" preserveAspectRatio="xMidYMid slice"/></svg>')
        self.box(x0, y0, x1, y1, "none", stroke, r, sw, glow)

    def mark(self, x, y, size, kind, fill=INK):
        self.out.append(f'<path transform="translate({x - size / 2:g} {y - size / 2:g}) scale({size / 24:g})" d="{ASTRA if kind == "astra" else CLAUDE}" fill="{fill if kind == "astra" else "#D97757"}"/>')

    def pill(self, x0, y0, x1, y1, stroke=BLUE):
        self.box(x0, y0, x1, y1, "#fff", stroke, (y1 - y0) / 2, 1.6)
        self.mark(x0 + 15, (y0 + y1) / 2, 14, "astra")
        self.t(x0 + 27, (y0 + y1) / 2 + 5.4, "Astra", 16, bold=True, anchor="start")

    def disc(self, x, y, r, glow):
        self.out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{BLUE}" stroke-width="2"/>')
        self.mark(x, y - 11, 19, "astra")
        self.t(x, y + 17, "Astra", 16, bold=True)
        self.marks.append(f'<circle class="glow" data-m="{glow}" cx="{x}" cy="{y}" r="{r + 2}"/>')

    def num(self, x, y, n, r=10, glow=None):
        self.out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{BLUE}" stroke-width="2.4"/>')
        self.t(x, y + r * .5, n, r * 1.55, bold=True)
        if glow:
            self.marks.append(f'<g class="glow glow--num" data-m="{glow}"><circle cx="{x}" cy="{y}" r="{r}"/><text x="{x}" y="{y + r * .5}" font-size="{r * 1.55}" text-anchor="middle" class="b">{n}</text></g>')

    def lock(self, x, y, s=1.0, name="lock"):
        self.out.append(f'<g transform="translate({x} {y}) scale({s})"><path data-m="{name}" class="shackle" d="M3 8V5a4 4 0 0 1 8 0v3" fill="none" stroke="#fff" stroke-width="2.2"/><rect x="0" y="7.4" width="14" height="10" rx="1.6" fill="#fff"/></g>')

    def line(self, name, pts, w=6):
        """A mark that is drawn along pts, then fades."""
        self.marks.append(f'<path class="trace" data-m="{name}" pathLength="1" d="M{"L".join(f"{x:g} {y:g}" for x, y in pts)}" stroke-width="{w}"/>')

    # ------------------------------------------------------------ timeline (seconds)
    def glow(self, name, t0, t1):
        self.tracks.append(dict(k="glow", m=name, a=round(t0, 2), b=round(t1, 2)))

    def tok(self, pts, t0, t1, c=0):
        self.tracks.append(dict(k="tok", p=[[round(x, 1), round(y, 1)] for x, y in pts], a=round(t0, 2), b=round(t1, 2), c=c))

    def draw(self, name, t0, t1, end):
        self.tracks.append(dict(k="draw", m=name, a=round(t0, 2), b=round(t1, 2), e=round(end, 2)))

    def ring(self, x, y, t, r=12):
        self.tracks.append(dict(k="ring", p=[x, y], a=round(t, 2), b=round(t + .8, 2), r=r))

    def open(self, name, t0, t1):
        self.tracks.append(dict(k="lock", m=name, a=round(t0, 2), b=round(t1, 2)))

    def render(self, key, view, label, duration, loop, focus, steps=()):
        """focus: [time, left edge as a fraction of the width], what a narrow screen keeps in view from that time on."""
        timeline = json.dumps(dict(duration=duration, loop=loop, focus=focus, steps=steps, tracks=self.tracks), separators=(",", ":"))
        x, y, w, h = view
        return (f'<svg class="draw" viewBox="{x} {y} {w} {h}" role="img" aria-label="{label}">{"".join(self.out)}'
                f'<g class="marks" aria-hidden="true">{"".join(self.marks)}<g class="movers"></g></g></svg>'
                f'<script type="application/json" class="timeline" data-for="{key}">{timeline}</script>')


def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cy + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def overview():
    d = Drawing()
    # panel titles
    d.box(97, 18, 427, 57, K1, GREY, 9); d.t(262, 45, "Robotic Disassembly System", 22.5, bold=True)
    d.box(760, 18, 961, 57, B1, BLUE, 9); d.t(860.5, 45, "Agentic Loop", 23.5, bold=True)
    d.box(1087, 18, 1356, 57, G2, GREEN, 9); d.t(1221.5, 45, "CALIPER, Self-Improved", 21.5, bold=True)
    # robot
    d.box(22, 66, 502, 447, "none", GREY, 11, 2, dash="10 6")
    d.img(34, 78, 289, 435, "robot", 6)
    d.img(301, 78, 491, 170, "view_side", 5, glow="views0"); d.img(301, 178, 491, 270, "view_wrist", 5, glow="views1"); d.img(301, 278, 491, 369, "view_crop", 5, glow="views2")
    d.box(382, 186, 479, 233, "none", "#fff", 3, 2.4)
    for y, s, w in ((142, "Side view (RGB)", 131), (242, "Wrist view (RGB)", 142), (342, "Wrist crop", 91)):
        d.out.append(f'<rect x="306" y="{y}" width="{w}" height="22" rx="3.5" fill="#333" fill-opacity=".88"/>'); d.t(315, y + 16.5, s, 16.5, "#fff", anchor="start")
    d.box(301, 377, 491, 435, "#F5F5F5", "#6E6E6E", 6, 2, "state")
    d.out.append(f'<g fill="none" stroke="{SOFT}" stroke-width="5" stroke-linecap="round"><path d="M326 412L335 394L352 399"/><path d="M352 401V408M345 416V409H359V416" stroke-width="3" stroke="{INK}"/><path d="M316 424H337" stroke="{INK}"/></g>'
                 f'<g fill="#fff" stroke="{INK}" stroke-width="2.4"><circle cx="326" cy="413" r="4.4"/><circle cx="335" cy="393" r="4.4"/><circle cx="352" cy="399" r="3.8"/></g>')
    d.t(375, 402, "Robot state", 18.5, bold=True, anchor="start"); d.t(375, 425, "EEF pose", 18, anchor="start")
    path = [(110, 189), (132, 232), (156, 265), (160, 296)]
    d.out.append(f'<path d="M{"L".join(f"{x} {y}" for x, y in path)}" fill="none" stroke="{BLUE}" stroke-width="4.6" stroke-dasharray="13 6"/><circle cx="110" cy="189" r="4.6" fill="{BLUE}"/>')
    d.box(176, 285, 260, 307, "#4A4A4A", "#4A4A4A", 3, 1, "tag"); d.t(218, 302, "Start pose", 16.5, "#fff")
    for i in (1, 2, 3):
        d.num(*path[i], i, 11, f"p{i}")
    # STARS*
    d.t(598, 156, "Decisions, skills", 19.5, NAVY, True); d.t(598, 371, "Views, robot state", 19.5, BLUE, True); d.t(598, 268, "STARS*", 36, bold=True)
    up, down = arc(598, 255, 75, -22, -158), arc(598, 255, 75, 158, 22)
    for pts, c, tip in ((up, NAVY, "M527 226L524 187L558 203Z"), (down, BLUE, "M669 284L672 323L636 309Z")):
        d.out.append(f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts[:-4])}" fill="none" stroke="{c}" stroke-width="11"/><path d="{tip}" fill="{c}"/>')
    # agentic loop
    d.head(690, 66, 1032, 147, B2, BLUE); d.box(690, 66, 1032, 447, "none", BLUE, 9, 3)
    d.marks.append('<rect class="glow" data-m="core" x="688" y="64" width="346" height="84" rx="10"/>')
    d.out.append(f'<path d="M690 147H1032" stroke="{BLUE}" stroke-width="2"/>')
    d.pill(750, 78, 829, 104); d.t(837, 98, "Core instance", 21, bold=True, anchor="start"); d.t(861, 131, "orchestration and harness", 18.5, NAVY)
    nxt = d.arrow([(874, 154), (874, 201)], NAVY, 7, 20); d.t(891, 185, "next part", 19, NAVY, True, "start")
    for o in (10, 5):
        d.box(742 + o, 208 + o, 1007 + o, 292 + o, B1, BLUE, 6)
    d.box(742, 208, 1007, 292, B1, BLUE, 6, 2, "approach")
    d.pill(748, 219, 827, 245); d.t(834, 239, "Approach instance", 18.2, bold=True, anchor="start"); d.t(829, 275, "three decisions", 17.5, NAVY)
    for i, x in enumerate((913, 938, 963)):
        d.num(x, 268, i + 1, 10.5, f"d{i + 1}")
    st = d.arrow([(874, 309), (874, 354)], NAVY, 7, 20); d.t(891, 338, "start pose", 19, NAVY, True, "start")
    d.box(703, 360, 1017, 433, O1, ORANGE, 6, 2, "skill")
    d.pill(742, 370, 821, 396); d.t(829, 389, "Code-based skill", 20, bold=True, anchor="start"); d.t(861, 421, "no model calls", 18.5, BROWN)
    res = d.arrow([(720, 353), (720, 155)], BLUE, 7, 22); d.t(737, 185, "result", 19, BLUE, True, "start")
    # CALIPER
    use = d.arrow([(1078, 284), (1040, 284)], GREEN, 6, 18)
    d.box(1085, 66, 1358, 447, "none", GREEN, 11, 2, dash="10 6")
    d.pill(1098, 76, 1177, 101, TEAL); d.t(1185, 95, "RSI loop", 19.5, bold=True, anchor="start")
    bars = [("Exploration", 1125, 107, "#fff", INK), ("Practice", 1130, 135, G1, INK), ("Measured pose error", 1136, 163, G2, INK), ("Revision", 1142, 191, G3, "#fff")]
    for i, (s, x, y, f, c) in enumerate(bars):
        d.box(x, y, x + 172, y + 27, f, TEAL, 3, 1.8, f"r{i}"); d.t(x + 10, y + 19, s, 16, c, anchor="start")
    back = d.arrow([(1134, 204), (1098, 204), (1098, 148), (1122, 148)], GREEN, 5, 14)
    d.box(1320, 75, 1347, 256, "#fff", GREY, 4, 1.8, "audit"); d.mark(1333.5, 90, 20, "claude")
    d.t(0, 0, "Claude Fable audits", 16.5, anchor="start", extra=' transform="translate(1328.5 106) rotate(90)"')
    ok = d.arrow([(1168, 224), (1168, 253)], GREEN, 6, 16); d.t(1183, 248, "once confirmed", 16.8, GREEN, True, "start")
    d.box(1097, 261, 1347, 436, GREEN, GREEN, 5, 1, "caliper"); d.t(1222, 294, "CALIPER", 24.5, "#fff", True)
    d.lock(1137, 302); d.t(1158, 319, "fixed for testing", 18, "#fff", True, "start")
    for i, (x, a, b) in enumerate(((1107, "Notes", "in words"), (1226, "Routines", "in code"))):
        d.box(x, 335, x + 108, 422, G1, G1, 4, 1, f"lib{i}"); d.t(x + 54, 374, a, 20.5, bold=True); d.t(x + 54, 402, b, 18, SOFT)

    # The timeline. First the RSI loop turns and the library is fixed, then one part travels the agentic loop.
    d.open("lock", 0.2, 6.6)
    d.glow("r0", .3, 1.1)
    t = 1.0
    for turn in range(2):
        for i in (1, 2, 3):
            x, y = bars[i][1] + 150, bars[i][2]
            d.tok([(x - 4, y - 14), (x, y + 13)], t - .05, t + .35, 1); d.glow(f"r{i}", t + .15, t + .75); t += .55
        d.glow("audit", t - .1, t + .7)
        if turn == 0:
            d.tok(back, t + .1, t + 1.0, 1); t += 1.0
    d.tok(ok, t + .5, t + 1.1, 1)                                     # t = 5.3
    d.glow("caliper", 6.3, 7.6); d.glow("lib0", 6.8, 7.5); d.glow("lib1", 7.0, 7.7)
    d.glow("core", 7.4, 8.4); d.tok(nxt, 8.1, 8.8); d.glow("approach", 8.7, 13.6)
    d.tok(use, 8.5, 9.2, 1)
    t = 9.3
    for i in (1, 2, 3):                                               # one decision: out to the robot, the move, the views back
        d.glow(f"d{i}", t, t + 1.35); d.tok(up, t + .05, t + .55)
        d.tok(path[i - 1:i + 1], t + .4, t + .95); d.ring(*path[i], t + .9); d.glow(f"p{i}", t + .8, t + 1.5)
        d.tok(down, t + .85, t + 1.4, 2)
        for v in ("views0", "views1", "views2", "state"):
            d.glow(v, t + .7, t + 1.3)
        t += 1.45
    d.glow("tag", 13.1, 14.2); d.tok(st, 13.6, 14.3); d.glow("skill", 14.2, 15.8); d.tok(up, 14.5, 15.3)
    d.tok(res, 15.6, 16.7, 2); d.glow("core", 16.6, 17.6)
    return d.render("overview", (12, 9, 1356, 448), "Overview of STARS*. Robotic disassembly system: side view, wrist view, wrist crop and robot state, with the three decisions to the start pose. "
                    "Agentic loop: the core instance passes the next part to an approach instance with three decisions, then a code-based skill without model calls, and the result returns to the core. "
                    "CALIPER, self-improved: exploration, practice, measured pose error and revision, audited by Claude Fable, once confirmed fixed for testing as notes in words and routines in code.", 20.5, True, [[0, .72], [7.4, .48], [9.3, 0], [13.6, .48]])


def system():
    d = Drawing()
    # the chain
    d.box(6, 5, 1373, 138, "#fff", GREY, 10)
    d.box(19, 17, 178, 126, K0, GREY, 6, 2, "c_demo"); d.img(62, 25, 135, 74, "demo_cpu_fan", 3); d.t(98.5, 95, "Demonstrations", 18, bold=True); d.t(98.5, 116, "one per kind", 17, SOFT)
    a_sk = d.arrow([(184, 34), (266, 34)], INK, 4.5, 14); d.t(222, 78, "start pose", 17, NAVY); a_pr = d.arrow([(184, 94), (258, 94)], NAVY, 4.5, 14)
    d.box(273, 17, 496, 53, O1, ORANGE, 5, 2, "c_skill"); d.t(384.5, 41, "Code-based skills", 19.5, bold=True)
    a_long = d.arrow([(502, 34), (1164, 34)], INK, 4.5, 14)
    d.box(266, 59, 932, 131, K0, GREY, 7)
    d.box(273, 64, 477, 126, B1, BLUE, 5, 2, "c_prac"); d.t(375, 90, "Practice", 19.5, bold=True); d.t(375, 113, "online, no decision limit", 17, SOFT)
    a_si = d.arrow([(483, 94), (519, 94)], NAVY, 4.5, 14)
    d.box(527, 64, 723, 126, B2, BLUE, 5, 2, "c_self"); d.mark(541, 83, 16, "astra"); d.t(636, 90, "Self-improvement", 17.8, bold=True); d.t(625, 113, "limit of three decisions", 17, SOFT)
    d.mark(763, 82, 20, "claude"); d.t(781, 90, "Claude Fable", 19, bold=True, anchor="start"); d.t(828, 113, "audits after each round", 17, SOFT)
    a_ca = d.arrow([(938, 94), (965, 94)], GREEN, 4.5, 14)
    d.box(971, 64, 1130, 126, GREEN, GREEN, 5, 2, "c_cal"); d.lock(992, 74, .95, "lock0"); d.t(1061, 90, "CALIPER", 19.5, "#fff", True); d.t(1050.5, 113, "fixed for testing", 17, G1)
    a_ag = d.arrow([(1136, 94), (1164, 94)], GREEN, 4.5, 14)
    d.box(1171, 17, 1360, 126, B1, BLUE, 6, 2, "c_board"); d.img(1230, 25, 1301, 74, "board_small", 3); d.t(1265.5, 95, "Agentic disassembly", 17.6, bold=True); d.t(1265.5, 116, "core, approach, skill", 17, SOFT)
    # the four modules
    for x0, x1, fill, stroke, s in ((7, 337, K1, GREY, "Demonstrations to skills"), (352, 671, B1, BLUE, "Practice on one source board"),
                                    (709, 1028, B2, BLUE, "Self-improvement, audited"), (1042, 1373, B1, BLUE, "Agentic disassembly of a board")):
        d.head(x0, 154, x1, 188, fill, stroke, 7); d.box(x0, 154, x1, 592, "none", stroke, 7, 2.4); d.t((x0 + x1) / 2, 177.5, s, 19, bold=True)
    # 1
    for i, k in enumerate(("cpu_fan", "ram", "connector", "graphic_card", "cpu")):
        d.img(17.5 + 62.6 * i, 197, 76 + 62.6 * i, 236, f"demo_{k}", 3, glow=f"th{i}")
    d.t(172, 255, "one demonstration per kind of part", 17, SOFT); a1 = d.arrow([(171, 264), (171, 291)], INK, 4.5, 14)
    d.box(18, 297, 326, 332, B1, BLUE, 5, 2, "sel"); d.t(172, 320.5, "Selects key points as waypoints", 17.4)
    d.disc(172, 370, 31, "as1"); a2 = d.arrow([(261, 338), (261, 402)], NAVY, 4.5, 16)
    d.box(199, 409, 326, 463, K1, GREY, 5, 2, "test"); d.t(262.5, 431, "Tests from", 17.4); d.t(262.5, 452, "the start pose", 17.4)
    a3 = d.arrow([(191, 435), (151, 435)], NAVY, 4.5, 16); d.box(18, 409, 145, 463, B1, BLUE, 5, 2, "rev"); d.t(81.5, 431, "Revises", 17.4); d.t(81.5, 452, "the waypoints", 17.4)
    a4 = d.arrow([(81, 402), (81, 338)], NAVY, 4.5, 16); a5 = d.arrow([(261, 468), (261, 494)], INK, 4.5, 14)
    d.box(18, 501, 326, 583, O1, ORANGE, 5, 2, "skl"); d.t(25, 519, "start pose", 16, NAVY, True, "start")
    way = [(37, 533), (99, 533), (133, 518), (183, 513), (233, 518), (268, 533), (304, 533)]
    d.arrow(way, INK, 3.4, 13)
    d.out.append(f'<circle cx="37" cy="533" r="9" fill="#fff" stroke="{BLUE}" stroke-width="2.4"/><circle cx="37" cy="533" r="4.6" fill="{BLUE}"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="5.4" fill="{ORANGE}" stroke="{BROWN}" stroke-width="1"/>' for x, y in way[1:-1]))
    for x, s in ((104, "removal"), (183, "transport"), (265, "release")):
        d.t(x, 554, s, 16, SOFT)
    d.t(172, 575, '<tspan class="b">Code-based skill</tspan>, no model calls', 17)
    # 2
    d.t(511, 210, "online, on the robot", 17, SOFT); d.img(363, 218, 471, 291, "board_front", 4, glow="brd")
    for y, s in ((239, "explores without a task"), (264, "attempts approaches"), (283, "to the start pose")):
        d.t(481, y, s, 16.6, NAVY, anchor="start")
    for i, k in enumerate(("view_side", "view_wrist", "view_crop")):
        d.img(363 + 100.3 * i, 297, 458.5 + 100.3 * i, 343, k, 3, glow=f"v{i}")
    d.t(511, 362, "assesses its own final views", 17, NAVY)
    d.out.append(f'<g stroke="#6589CC" stroke-width="1.6" stroke-linejoin="round"><path d="M381 463L410 435H496M410 435V383" fill="none" stroke-dasharray="3 3"/><path d="M381 411L410 383H496L467 411Z" fill="#E4EAF6"/><path d="M381 411H467V463H381Z" fill="{B1}" fill-opacity=".75"/><path d="M467 411L496 383V435L467 463Z" fill="#C3CADB"/></g>'
                 f'<path d="M381 463H467L496 435V383" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/><circle cx="381" cy="463" r="8.5" fill="#fff" stroke="{BLUE}" stroke-width="2.4"/><circle cx="381" cy="463" r="4.4" fill="{BLUE}"/><circle cx="496" cy="383" r="5" fill="{NAVY}"/>')
    for i, (p, q, x, y, s) in enumerate((((381, 463), (467, 463), 425, 481, "x"), ((467, 463), (496, 435), 494, 462, "y"), ((496, 435), (496, 383), 512, 415, "z"))):
        d.t(x, y, f"&Delta;{s}", 17, NAVY, italic=True); d.line(f"dl{i}", [p, q])
    d.t(440, 507, "measured pose error", 17, SOFT); d.t(440, 526, "along x, y and z", 17, SOFT)
    b1 = d.arrow([(610, 372), (610, 408)], INK, 4.5, 14); b2 = d.arrow([(532, 445), (573, 445)], INK, 4.5, 14); d.disc(611, 446, 31, "as2")
    b3 = d.arrow([(610, 483), (610, 530)], INK, 4.5, 14); d.t(598, 513, "rewrites", 17, NAVY, anchor="end", italic=True)
    d.box(363, 536, 659, 583, G1, TEAL, 5, 2, "ini2"); d.t(511, 555.5, "Initial CALIPER", 18.6, bold=True); d.t(511, 576, "notes and routines, no decision limit", 16, SOFT)
    # audit
    d.box(677, 154, 704, 592, "#fff", GREY, 5, 2, "aud"); d.mark(690.5, 171, 20, "claude")
    d.t(0, 0, '<tspan class="b">Claude Fable</tspan> audits after each round', 17, anchor="middle", extra=' transform="translate(685.5 387) rotate(90)"')
    # 3
    d.box(720, 197, 1017, 233, G1, TEAL, 5, 2, "ini3"); d.t(868.5, 221.5, "Initial CALIPER", 19, bold=True)
    c1 = d.arrow([(775, 238), (775, 264)], INK, 4.5, 14); d.t(791, 257, "limit of three decisions", 17, SOFT, anchor="start")
    d.box(720, 271, 832, 394, B1, BLUE, 5, 2, "off"); d.box(901, 271, 1017, 394, K1, GREY, 5, 2, "onl")
    for i, s in enumerate(("Offline", "revises and", "verifies itself,", "keeps what is", "no worse")):
        d.t(776, 299 + 20.6 * i, s, 18 if i == 0 else 16, bold=i == 0)
    for i, s in enumerate(("Online", "practices", "under the limit")):
        d.t(959, 319 + 20.6 * i, s, 18 if i == 0 else 15.8, bold=i == 0)
    c2 = d.arrow([(838, 288), (894, 288)], NAVY, 4.5, 15); d.disc(866.5, 333, 29, "as3"); c3 = d.arrow([(894, 376), (838, 376)], BLUE, 4.5, 15)
    c4 = d.arrow([(775, 400), (775, 447)], INK, 4.5, 14); d.t(791, 430, "until the offline result is good", 16.6, SOFT, anchor="start")
    d.box(720, 454, 1017, 489, "#fff", GREY, 5, 2, "chk"); d.mark(752, 471, 20, "claude"); d.t(771, 477.5, "Final check by Claude Fable", 17.2, anchor="start")
    c5 = d.arrow([(775, 495), (775, 530)], INK, 4.5, 14); d.t(791, 518, "once confirmed", 17, SOFT, anchor="start")
    d.box(720, 536, 1017, 583, GREEN, GREEN, 5, 2, "cal"); d.lock(811, 540, .92, "lock1"); d.t(876, 556, "CALIPER", 19, "#fff", True); d.t(868.5, 577, "fixed for testing", 17, G1)
    # 4
    d.box(1054, 196, 1362, 250, B2, BLUE, 5, 2, "core"); d.pill(1105, 200, 1184, 224); d.t(1191, 219, "Core instance", 18.6, bold=True, anchor="start"); d.t(1208, 243, "orchestration and harness", 17, NAVY)
    e1 = d.arrow([(1222, 256), (1222, 282)], NAVY, 6, 16); d.t(1238, 276, "next part", 17.6, NAVY, True, "start")
    d.box(1095, 295, 1362, 410, B1, BLUE, 5); d.box(1089, 289, 1356, 404, B1, BLUE, 5, 2, "app")
    d.pill(1099, 294, 1178, 318); d.t(1185, 313, "Approach instance", 18, bold=True, anchor="start")
    d.t(1222.5, 333.5, "fresh, no memory of practice", 16.6, NAVY); d.t(1222.5, 352, 'reads <tspan class="b">CALIPER</tspan>, three decisions', 16.6, NAVY)
    for i, x in enumerate((1108, 1186, 1264)):
        d.img(x, 357, x + 73, 398, f"dec_{i + 1}", 3, glow=f"im{i}"); d.num(x + 13, 369, i + 1, 9.5, f"n{i}")
    e2 = d.arrow([(1222, 416), (1222, 443)], NAVY, 6, 16); d.t(1238, 436, "start pose", 17.6, NAVY, True, "start")
    d.box(1054, 449, 1362, 497, O1, ORANGE, 5, 2, "sk4"); d.pill(1094, 452, 1173, 476); d.t(1180, 470.5, "Code-based skill", 18.6, bold=True, anchor="start"); d.t(1208, 491, "removes and sorts the part", 16.6, BROWN)
    e3 = d.arrow([(1072, 443), (1072, 257)], BLUE, 6, 18); d.t(1087, 275, "result", 17.6, BLUE, True, "start")
    e4 = d.arrow([(1207, 502), (1207, 530)], INK, 4.5, 14); d.t(1222, 522, "after the last part", 17, SOFT, anchor="start")
    d.box(1054, 536, 1362, 583, B2, BLUE, 5, 2, "end"); d.t(1208, 555.5, "Parts removed and sorted", 18.6, bold=True); d.t(1208, 576, "in the prescribed order", 17, SOFT)

    # The timeline, one module after another.
    d.glow("c_demo", 0, 1.6)
    for i in range(5):
        d.glow(f"th{i}", .1 + .22 * i, .8 + .22 * i)
    d.tok(a1, 1.4, 1.9); d.glow("sel", 1.8, 2.5); d.glow("as1", 1.8, 5.2)
    d.tok(a2, 2.3, 2.9); d.glow("test", 2.8, 3.4); d.tok(a3, 3.2, 3.7); d.glow("rev", 3.6, 4.2); d.tok(a4, 4.0, 4.6); d.glow("sel", 4.5, 5.0); d.tok(a2, 4.8, 5.4); d.glow("test", 5.3, 5.9)
    d.tok(a5, 5.7, 6.2); d.glow("skl", 6.1, 8.0); d.tok(way, 6.2, 7.7)
    for (x, y), t in zip(way[1:-1], (6.62, 6.86, 7.02, 7.18, 7.42)):
        d.ring(x, y, t, 7)
    d.tok(a_sk, 6.0, 6.6); d.glow("c_skill", 6.4, 8.0); d.tok(a_long, 7.0, 8.4)
    T = 8.4
    d.tok(a_pr, T, T + .6); d.glow("c_prac", T + .5, T + 6.2); d.glow("brd", T + .5, T + 1.8)
    for i in range(3):
        d.glow(f"v{i}", T + 1.6 + .2 * i, T + 2.6 + .2 * i)
        d.draw(f"dl{i}", T + 2.4 + .45 * i, T + 2.85 + .45 * i, T + 4.4)
    d.ring(381, 463, T + 2.2, 10); d.ring(496, 383, T + 3.7, 8)
    d.tok(b1, T + 2.6, T + 3.2); d.tok(b2, T + 3.9, T + 4.4); d.glow("as2", T + 4.2, T + 5.2); d.tok(b3, T + 4.9, T + 5.5, 1); d.glow("ini2", T + 5.4, T + 6.6); d.glow("aud", T + 5.6, T + 6.6)
    T = 15.2
    d.open("lock0", T - .2, T + 8.1); d.open("lock1", T - .2, T + 7.9)
    d.tok(a_si, T - .2, T + .3); d.glow("c_self", T + .2, T + 7.0); d.glow("ini3", T, T + .8); d.tok(c1, T + .6, T + 1.1, 1); d.glow("as3", T + 1.0, T + 5.0)
    for k in range(2):
        u = T + 1.0 + 2.1 * k
        d.glow("off", u, u + .8); d.tok(c2, u + .6, u + 1.1, 1); d.glow("onl", u + 1.0, u + 1.7); d.tok(c3, u + 1.5, u + 2.1, 1); d.glow("aud", u + 1.5, u + 2.2)
    d.glow("off", T + 5.2, T + 5.9); d.tok(c4, T + 5.7, T + 6.3, 1); d.glow("chk", T + 6.2, T + 7.1); d.tok(c5, T + 6.9, T + 7.5, 1); d.glow("cal", T + 7.4, T + 8.8)
    d.tok(a_ca, T + 7.2, T + 7.7, 1); d.glow("c_cal", T + 7.6, T + 9.0)
    T = 24.2
    d.tok(a_ag, T - .2, T + .3, 1); d.glow("c_board", T + .2, T + 9.6)
    for k, (go, dt) in enumerate(((T + .2, .62), (T + 5.0, .42))):          # two parts, the second one faster
        d.glow("core", go, go + .8); d.tok(e1, go + .6, go + 1.1); t = go + 1.1; d.glow("app", t, t + 3 * dt + .4)
        for i in range(3):
            d.glow(f"n{i}", t + dt * i, t + dt * i + dt + .25); d.glow(f"im{i}", t + dt * i, t + dt * i + dt + .25)
        t += 3 * dt + .1; d.tok(e2, t, t + .5); d.glow("sk4", t + .4, t + 1.2)
        if k == 0:
            d.tok(e3, t + 1.0, t + 1.9, 2)
        else:
            d.tok(e4, t + 1.1, t + 1.6); d.glow("end", t + 1.5, t + 2.8); last = t + 3.0
    return d.render("system", (3, 2, 1373, 593), "How STARS* is built and used, from demonstrations to code-based skills, practice on one source board, audited self-improvement, and the agentic disassembly of a board.",
                    round(last, 1), False, [[0, 0], [8.4, .245], [15.1, .505], [24.1, .75]], [[0, 8.4], [8.4, 15.2], [15.0, 24.2], [24.0, round(last, 1)]])
