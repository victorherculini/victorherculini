"""Hero: the name, built like a typeface drawing, over a 20 s film of the workflow.

Film chapters = the four workflow steps (Idea, Prompt, Build, Ship): an idea, a prompt, AI building
"ponto" (a made-up live bus map for São Carlos), then the launch, the first riders and the arrival
alerts going out.
"""
import math

from lib import Doc, W, fmt, smil, steps, fade, move, scale, rr, wrap
from styles import st
from theme import FILM as F

T = 20.0
END = 19.5          # elements vanish while the scene group is faded out
POSTER = 16.6       # static frame shown by renderers that do not animate


def vis(t0, t1):
    return 1 if t0 <= POSTER < t1 else 0


def grp(content, t0, t1=END, d=0.35, dy=0.0, dx=0.0, fo=0.25, extra=""):
    """Group that fades in at t0 (optionally sliding), visible until t1."""
    k = [(0, 0)]
    if t0 > 0:
        k.append((t0, 0))
    k += [(t0 + d, 1, "out"), (t1, 1)]
    if t1 < T:
        k.append((min(T, t1 + fo), 0, "io"))
    anim = fade(k, T)
    inner = content
    if dy or dx:
        mv = move([(0, (dx, dy)), (t0, (dx, dy)), (t0 + d + 0.1, (0, 0), "out")], T)
        static = "" if POSTER >= t0 else ' transform="translate(%s %s)"' % (fmt(dx), fmt(dy))
        inner = "<g%s>%s%s</g>" % (static, mv, content)
    return '<g opacity="%d"%s>%s%s</g>' % (vis(t0, t1), extra, anim, inner)


# ------------------------------------------------------------------ film pieces

def chrome_bar(doc):
    out = [rr(0.5, 0.5, W - 1, 443, 16, fill=F["bg"], stroke="url(#rim)")]
    out.append('<rect x="1" y="40" width="%d" height="1" fill="%s"/>' % (W - 2, F["line"]))
    # app glyph + project path
    out.append(rr(20, 13, 15, 15, 4, stroke=F["teal"], stroke_width=1.3))
    out.append('<path d="M24.5 17.6l2.6 2.9-2.6 2.9M28.6 23.4h2.6" stroke="%s" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>' % F["teal"])
    s, w1 = doc.text(st("code"), "victor", 44, 25, 12, F["fg3"])
    out.append(s)
    s, w2 = doc.text(st("code"), " / ", 44 + w1, 25, 12, F["fg3"])
    out.append(s)
    s, _ = doc.text(st("code"), "new-project", 44 + w1 + w2, 25, 12, F["fg2"])
    out.append(s)
    # status chip per chapter
    states = [("Draft", F["fg3"], "#141b25", F["fg2"], 0, 3.5),
              ("Prompting", F["teal"], "#10232a", F["teal"], 3.5, 7.5),
              ("Building", F["teal"], "#10232a", F["teal"], 7.5, 12.9),
              ("Live", F["orange"], F["orange_bg"], F["orange"], 12.9, END)]
    for label, dot, bg, tc, t0, t1 in states:
        tw = st("ui_s").width(label, 11.5)
        cw = tw + 30
        x0 = W - 20 - cw
        g = [rr(x0, 9.5, cw, 22, 11, fill=bg)]
        g.append('<circle cx="%s" cy="20.5" r="3" fill="%s">%s</circle>' % (
            fmt(x0 + 12), dot, fade([(0, 1), (0.6, .35), (1.2, 1)], 1.2) if label in ("Building", "Live") else ""))
        s, _ = doc.text(st("ui_s"), label, x0 + 21, 24.6, 11.5, tc)
        g.append(s)
        out.append(grp("".join(g), t0, t1, d=0.2, fo=0.2) if label != "Draft" else
                   '<g opacity="%d">%s%s</g>' % (vis(t0, t1), fade([(0, 1), (3.5, 1), (3.7, 0), (19.6, 0), (19.8, 1)], T), "".join(g)))
    return "".join(out)


IDEA = "nobody knows when the next bus comes."


def scene_idea(doc):
    txt = IDEA
    size, base = 23, 208
    hand = st("hand")
    runs, w = hand.glyph_runs(txt, size)
    x0 = W / 2 - w / 2
    s, _ = doc.text(hand, txt, x0, base, size, F["fg"])
    cid = doc.uid("ci")
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="%s" height="44" width="0">%s</rect></clipPath>' % (
        cid, fmt(x0 - 6), base - 30,
        smil("width", [(0, 0), (0.35, 0), (2.35, w + 12, "soft"), (END, w + 12), (END + 0.01, 0, "lin")], T)))
    # orange scribble under "when the next bus comes"
    i0 = txt.index("when")
    sx0 = x0 + runs[i0][2] - 2
    sx1 = x0 + w - hand.width(".", size) + 2
    y = base + 9
    d = "M%s %s C%s %s %s %s %s %s S%s %s %s %s" % (
        fmt(sx0), fmt(y), fmt(sx0 + 40), fmt(y - 3), fmt(sx0 + 80), fmt(y + 3), fmt((sx0 + sx1) / 2), fmt(y),
        fmt(sx1 - 30), fmt(y - 4), fmt(sx1), fmt(y - 1))
    scrib = '<path d="%s" stroke="%s" stroke-width="2.4" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">%s</path>' % (
        d, F["orange"], smil("stroke-dashoffset", [(0, 1), (2.35, 1), (2.85, 0, "out"), (END, 0), (END + 0.01, 1, "lin")], T))
    hint, _ = doc.text(st("ui_m"), "the idea", W / 2, base - 48, 12, F["fg3"], anchor="middle", track=0.2)
    body = '<g clip-path="url(#%s)">%s</g>%s%s' % (cid, s, scrib, hint)
    return grp(body, 0.05, 3.15, d=0.3, fo=0.35)


PROMPT = "Build a live bus tracker for São Carlos, with arrival alerts."


def scene_prompt(doc):
    ui = st("ui")
    size = 15.5
    runs, w = ui.glyph_runs(PROMPT, size)
    tx = -268
    typed0, typed1 = 4.05, 6.45
    n = len(runs)
    times = [typed0 + (typed1 - typed0) * i / n for i in range(n + 1)]
    widths = [0] + [runs[i + 1][2] if i + 1 < n else w for i in range(n)]
    cid = doc.uid("cp")
    step_keys = [(0, 0)] + [(times[i], widths[i] + (0 if i == 0 else 1)) for i in range(n + 1)] + [(END, 0)]
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="-14" height="28" width="0">%s</rect></clipPath>' % (
        cid, tx - 1, steps("width", step_keys, T)))
    caret_keys = [(0, tx)] + [(times[i], tx + widths[i] + 1) for i in range(n + 1)]
    caret = ('<rect y="-9.5" width="1.6" height="19" rx=".8" fill="%s" x="%s">%s%s</rect>' % (
        F["teal"], tx, steps("x", caret_keys, T),
        steps("opacity", [(0, 0), (3.7, 1), (typed1, 1), (typed1 + .45, 0), (typed1 + .9, 1), (typed1 + 1.35, 0), (END, 0)], T)))
    typed, _ = doc.text(ui, PROMPT, tx, 5.5, size, F["fg"])
    ph, _ = doc.text(ui, "Describe what you want to build", tx, 5.5, size, F["fg3"])
    spark = '<path d="M0 -8C.8 -2.6 2.6 -.8 8 0C2.6 .8 .8 2.6 0 8C-.8 2.6 -2.6 .8 -8 0C-2.6 -.8 -.8 -2.6 0 -8Z" transform="translate(-292 0)" fill="%s"/>' % F["teal"]
    box = rr(-320, -30, 640, 60, 16, fill=F["panel"], stroke=F["line2"])
    ring = '<rect x="-320.5" y="-30.5" width="641" height="61" rx="16.5" stroke="%s" stroke-opacity=".55" opacity="0">%s</rect>' % (
        F["teal"], fade([(0, 0), (3.9, 0), (4.2, 1), (6.9, 1), (7.3, 0)], T))
    # send button: arrow -> spinner -> check
    btn_fill = smil("fill", [(0, F["panel2"]), (6.5, F["panel2"]), (6.6, F["teal"], "lin"), (END, F["teal"]), (END + .01, F["panel2"], "lin")], T)
    btn = '<circle cx="288" cy="0" r="15" fill="%s" stroke="%s">%s</circle>' % (F["teal"] if POSTER > 6.6 else F["panel2"], F["line2"], btn_fill)
    pulse = '<g transform="translate(288 0)">%s<circle r="15" stroke="%s" stroke-width="1.5" opacity="0">%s%s</circle></g>' % (
        "", F["teal"], smil("r", [(0, 15), (6.55, 15), (7.05, 26, "out"), (T, 26)], T),
        fade([(0, 0), (6.55, 0), (6.6, .8, "lin"), (7.05, 0, "out")], T))
    arrow = '<g opacity="1">%s<path d="M288 6V-6M282.5 -1L288 -6.5 293.5 -1" stroke="%s" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</path></g>' % (
        steps("opacity", [(0, 1), (7.2, 0), (END, 1)], T), F["fg2"],
        smil("stroke", [(0, F["fg2"]), (6.5, F["fg2"]), (6.6, F["bg"], "lin"), (END, F["bg"]), (END + .01, F["fg2"], "lin")], T))
    spinner = ('<g opacity="%d">%s<g transform="translate(288 0)"><path d="M0 -7A7 7 0 0 1 7 0" stroke="%s" stroke-width="2" stroke-linecap="round">'
               '<animateTransform attributeName="transform" type="rotate" values="0;360" dur=".8s" repeatCount="indefinite"/></path>'
               '<circle r="7" stroke="%s" stroke-opacity=".3" stroke-width="2"/></g></g>') % (
        vis(7.2, 12.8), steps("opacity", [(0, 0), (7.2, 1), (12.8, 0)], T), F["bg"], F["bg"])
    check = '<g opacity="%d">%s<path d="M282.5 .5l3.7 3.7 7.3-7.6" stroke="%s" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0">%s</path></g>' % (
        vis(12.8, END), steps("opacity", [(0, 0), (12.8, 1), (END, 0)], T), F["bg"],
        smil("stroke-dashoffset", [(0, 1), (12.8, 1), (13.15, 0, "out"), (END, 0), (END + .01, 1, "lin")], T))
    phg = '<g opacity="0">%s%s</g>' % (steps("opacity", [(0, 0), (3.5, 1), (typed0, 0)], T), ph)
    content = box + ring + spark + phg + '<g clip-path="url(#%s)">%s</g>' % (cid, typed) + caret + btn + pulse + arrow + spinner + check
    # dock to the top of the scene after sending
    mv = move([(0, (0, 0)), (6.9, (0, 0)), (7.5, (0, -126), "io"), (END, (0, -126)), (END + .01, (0, 0), "lin")], T)
    sc = scale([(0, 1), (6.9, 1), (7.5, .78, "io"), (END, .78), (END + .01, 1, "lin")], T)
    st_mv = ' transform="translate(0 -126)"' if POSTER > 7.5 else ""
    st_sc = ' transform="scale(.78)"' if POSTER > 7.5 else ""
    inner = '<g transform="translate(%s 200)"><g%s>%s<g%s>%s%s</g></g></g>' % (fmt(W / 2), st_mv, mv, st_sc, sc, content)
    # cross-fade to the deploy banner at 12.9
    return grp(inner, 3.45, 12.95, d=0.35, dy=10, fo=0.3)


CODE = [
    [("export ", "kw"), ("default ", "kw"), ("function ", "kw"), ("Ponto", "ident"), ("() {", "punc")],
    [("  const ", "kw"), ("buses ", "ident"), ("= ", "punc"), ("useLiveBuses", "ident"), ("(", "punc"), ('"sao-carlos"', "s"), (")", "punc")],
    [("  return ", "kw"), ("(", "punc")],
    [("    <", "punc"), ("Map ", "tag"), ("city", "attr"), ("=", "punc"), ('"São Carlos"', "s"), (">", "punc")],
    [("      <", "punc"), ("Route ", "tag"), ("line", "attr"), ("=", "punc"), ('"1"', "s"), (" stops", "attr"), ("={", "punc"), ("stops", "ident"), ("} />", "punc")],
    [("      <", "punc"), ("Bus ", "tag"), ("data", "attr"), ("={", "punc"), ("buses", "ident"), ("} ", "punc"), ("follow", "attr"), (" />", "punc")],
    [("      <", "punc"), ("Alert ", "tag"), ("before", "attr"), ("=", "punc"), ('"2 min"', "s"), (" push", "attr"), (" />", "punc")],
    [("    </", "punc"), ("Map", "tag"), (">", "punc")],
    [("  )", "punc")],
    [("}", "punc")],
]


def scene_build(doc):
    out = []
    code = st("code")
    # ---- code panel
    panel = rr(20, 112, 380, 236, 12, fill=F["panel"], stroke=F["line"])
    tabs = []
    tx = 34
    for i, name in enumerate(["ponto.tsx", "eta.ts", "push.ts"]):
        s, tw = doc.text(code, name, tx, 130.5, 11, F["fg"] if i == 0 else F["fg3"])
        tabs.append(s)
        if i == 0:
            tabs.append(rr(tx - 2, 139, tw + 4, 1.6, .8, fill=F["teal"]))
        tx += tw + 22
    tabs.append('<rect x="21" y="140.5" width="378" height="1" fill="%s"/>' % F["line"])
    lines = []
    adv = code.width("M", 11.5)
    for i, toks in enumerate(CODE):
        y = 163 + i * 15.8
        t0 = 7.95 + i * 0.27
        num, _ = doc.text(code, str(i + 1), 46, y, 10.5, F["fg3"], anchor="end")
        col = 0
        segs = []
        for text, kind in toks:
            s, _ = doc.text(code, text, 60 + col * adv, y, 11.5, F[kind])
            segs.append(s)
            col += len(text)
        cid = doc.uid("cl")
        lw = col * adv + 4
        doc.defs_add('<clipPath id="%s"><rect x="58" y="%s" height="16" width="0">%s</rect></clipPath>' % (
            cid, fmt(y - 11.5), smil("width", [(0, 0), (t0, 0), (t0 + .24, lw, "soft"), (END, lw), (END + .01, 0, "lin")], T)))
        lines.append(grp(num, t0, 13.35, d=0.12, fo=0.25))
        lines.append('<g clip-path="url(#%s)">%s</g>' % (cid, "".join(segs)))
    # progress
    prog = []
    s, _ = doc.text(st("ui_m"), "Building", 34, 328, 11.5, F["fg2"])
    prog.append(grp(s, 7.9, 12.6, d=.2, fo=.15))
    s, _ = doc.text(st("ui_m"), "Ready to ship", 34, 328, 11.5, F["teal"])
    prog.append(grp(s, 12.6, 13.35, d=.2, fo=.25))
    pcts = [(7.95, "4%"), (8.6, "27%"), (9.4, "51%"), (10.2, "74%"), (11.2, "92%"), (12.4, "100%")]
    for j, (t0, p) in enumerate(pcts):
        t1 = pcts[j + 1][0] if j + 1 < len(pcts) else 13.35
        s, _ = doc.text(code, p, 386, 328, 11, F["fg"], anchor="end")
        prog.append('<g opacity="%d">%s%s</g>' % (vis(t0, t1), steps("opacity", [(0, 0), (t0, 1), (t1, 0)], T), s))
    prog.append(rr(34, 336, 352, 3, 1.5, fill=F["line"]))
    bar_keys = [(0, 0), (7.95, 0)] + [(t0, 352 * int(p[:-1]) / 100, "out") for t0, p in pcts[1:]] + [(END, 352), (END + .01, 0, "lin")]
    prog.append('<rect x="34" y="336" height="3" rx="1.5" width="%s" fill="%s">%s</rect>' % (352 if POSTER > 12.4 else 0, F["teal"], smil("width", bar_keys, T)))
    code_content = "".join(tabs) + "".join(lines) + "".join(prog)
    out.append(grp(panel, 7.45, END, d=.4, dy=10))
    out.append(grp(code_content, 7.6, 13.35, d=.3, fo=.3))

    # ---- preview (browser + the app)
    out.append(grp(browser(doc), 7.55, END, d=.4, dy=10))
    return "".join(out)


def browser(doc):
    o = []
    X, Y = 416, 112
    o.append(rr(X, Y, 410, 236, 12, fill=F["panel"], stroke=F["line"]))
    for i in range(3):
        o.append('<circle cx="%s" cy="124" r="3" fill="%s"/>' % (X + 14 + i * 10, F["line2"]))
    o.append(rr(X + 52, 116.5, 240, 15, 7.5, fill=F["bg2"], stroke=F["line"]))
    lock = '<path d="M%s 126.5h6v-4.4h-6zM%s 122.1v-1.6a2 2 0 0 1 4 0v1.6" stroke="%s" stroke-width="1.1" stroke-linejoin="round"/>' % (
        fmt(X + 62), fmt(X + 63), F["fg3"])
    o.append(lock)
    s, _ = doc.text(st("code"), "localhost:3000", X + 74, 127.6, 9.5, F["fg2"])
    o.append(grp(s, 7.55, 12.9, d=.2, fo=.2))
    pub = '<circle cx="%s" cy="124" r="2.6" fill="%s"/>' % (X + 77, F["teal"])
    s, _ = doc.text(st("ui_s"), "Published", X + 84, 127.4, 9.5, F["teal"])
    o.append(grp(pub + s, 12.95, END, d=.25))
    # page
    cid = doc.uid("pg")
    doc.defs_add('<clipPath id="%s"><path d="M%s %sH%sV%sa11 11 0 0 1 -11 11H%sa11 11 0 0 1 -11 -11Z"/></clipPath>' % (
        cid, X + 1, Y + 24, X + 409, Y + 224, X + 12))
    page = ['<rect x="%s" y="%s" width="408" height="212" fill="%s"/>' % (X + 1, Y + 24, F["card"])]
    page.append(app(doc, X, Y))
    # build scan beam
    beam_id = doc.uid("bm")
    doc.defs_add('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
                 '<stop offset="1" stop-color="%s" stop-opacity=".45"/></linearGradient>' % (beam_id, F["teal"], F["teal"]))
    beam = '<g opacity="0">%s<rect x="%s" y="-28" width="408" height="28" fill="url(#%s)"><animateTransform attributeName="transform" type="translate" values="0 %s;0 %s" keyTimes="0;1" dur="1.3s" repeatCount="indefinite"/></rect></g>' % (
        fade([(0, 0), (8.0, 0), (8.2, 1), (10.9, 1), (11.3, 0)], T), X + 1, beam_id, Y + 24, Y + 262)
    page.append(beam)
    o.append(grp('<g clip-path="url(#%s)">%s</g>' % (cid, "".join(page)), 7.95, END, d=.3))
    return "".join(o)


def wire(x, y, w, h, r, t0, t1):
    """Dashed teal wireframe shown before a block becomes solid."""
    s = '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" stroke="%s" stroke-width="1.1" stroke-dasharray="4 3" fill="%s" fill-opacity=".06"/>' % (
        fmt(x), fmt(y), fmt(w), fmt(h), fmt(r), F["teal"], F["teal"])
    return grp(s, t0, t1, d=.18, fo=.25)


# the app on screen: a bus leaves the depot and drives the route to the rider's stop
ROUTE = [(800, 182), (724, 182), (724, 228), (590, 228), (590, 268), (482, 268)]
STOPS = [(762, 182), (656, 228), (590, 250)]
BUS_GO, BUS_IN = 10.8, 17.4
ETA = [(10.45, "4 min"), (12.6, "3 min"), (14.6, "2 min"), (16.3, "1 min"), (BUS_IN, "Chegando")]


def bus_keys():
    seg = [math.dist(a, b) for a, b in zip(ROUTE, ROUTE[1:])]
    total, acc = sum(seg), 0.0
    keys = [(0, ROUTE[0]), (BUS_GO, ROUTE[0])]
    for p, n in zip(ROUTE[1:], seg):
        acc += n
        keys.append((BUS_GO + (BUS_IN - BUS_GO) * acc / total, p, "lin"))
    return keys + [(END, ROUTE[-1]), (END + .01, ROUTE[0], "lin")]


def at(keys, t):
    """Where a linear move() timeline is at time t."""
    prev = keys[0]
    for k in keys[1:]:
        if t < k[0]:
            f = (t - prev[0]) / (k[0] - prev[0])
            return tuple(a + (b - a) * f for a, b in zip(prev[1], k[1]))
        prev = k
    return prev[1]


def bus_glyph(cx, cy, body, glass):
    return (rr(cx - 3.4, cy - 4, 6.8, 7.6, 1.6, fill=body)
            + rr(cx - 2.4, cy - 3, 4.8, 2.5, .6, fill=glass)
            + '<path d="M%s %sh1.3M%s %sh1.3" stroke="%s" stroke-width="1" stroke-linecap="round"/>' % (
                fmt(cx - 2), fmt(cy + 1.7), fmt(cx + .7), fmt(cy + 1.7), glass))


def app(doc, X, Y):
    o = []
    ui, uib = st("ui"), st("ui_b")
    # header: logo and search
    o.append(wire(X + 9, Y + 29, 392, 17, 5, 8.05, 8.6))
    hd = ['<rect x="%s" y="%s" width="408" height="1" fill="%s"/>' % (X + 1, Y + 50, F["card_line"])]
    px, py = X + 16, Y + 37.5
    hd.append('<path d="M%s %sa4.4 4.4 0 0 1 4.4 4.4c0 3.1-4.4 7-4.4 7s-4.4-3.9-4.4-7a4.4 4.4 0 0 1 4.4-4.4z" fill="%s"/>'
              '<circle cx="%s" cy="%s" r="1.6" fill="%s"/>' % (fmt(px), fmt(py - 5.6), F["route"], fmt(px), fmt(py - 1.2), F["card"]))
    s, _ = doc.text(st("logo"), "ponto", X + 25, Y + 42, 13, F["ink"])
    hd.append(s)
    hd.append(rr(X + 272, Y + 29.5, 128, 15, 7.5, fill=F["map_land"]))
    hd.append('<circle cx="%s" cy="%s" r="2.6" stroke="%s" stroke-width="1.1"/><path d="M%s %sl2 2" stroke="%s" stroke-width="1.1" stroke-linecap="round"/>' % (
        fmt(X + 282), fmt(Y + 36.6), F["muted"], fmt(X + 283.9), fmt(Y + 38.5), F["muted"]))
    s, _ = doc.text(ui, "Para onde?", X + 290, Y + 40.2, 8.5, F["muted"])
    hd.append(s)
    o.append(grp("".join(hd), 8.45, END, d=.3))

    # map: blocks, parks, a lake, streets and the main avenue
    o.append(wire(X + 9, Y + 56, 392, 172, 9, 8.5, 9.1))
    mp = ['<rect x="%s" y="%s" width="408" height="185" fill="%s"/>' % (X + 1, Y + 51, F["map_land"])]
    mp.append(rr(597, 189, 52, 33, 5, fill=F["map_park"]))
    mp.append(rr(731, 235, 63, 27, 5, fill=F["map_park"]))
    mp.append('<path d="M706 304c16-12 66-15 92-4 17 7 14 24-5 30-29 9-71 6-89-5-10-7-8-14 2-21z" fill="%s"/>' % F["map_water"])
    mp.append('<path d="M%s 182H825M%s 228H825M%s 268H825M%s 312H690M482 163V348M590 163V348M656 163V348M724 163V292M800 163V292" '
              'stroke="%s" stroke-width="4"/>' % (X + 1, X + 1, X + 1, X + 1, F["map_road"]))
    mp.append('<path d="M436 348L706 163" stroke="%s" stroke-width="6.5"/>' % F["map_avenue"])
    o.append(grp("".join(mp), 8.95, END, d=.35))

    # the route draws itself, then the stops pop in (the last one is the rider's)
    d = "M" + "L".join("%s %s" % p for p in ROUTE)
    route = []
    for color, width in (("#ffffff", 8), (F["route"], 4)):
        route.append('<path d="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round" pathLength="1" '
                     'stroke-dasharray="1 1" stroke-dashoffset="0">%s</path>' % (
                         d, color, width, smil("stroke-dashoffset", [(0, 1), (9.4, 1), (10.35, 0, "soft"), (END, 0), (END + .01, 1, "lin")], T)))
    o.append(grp("".join(route), 9.3, END, d=.1))
    for i, (sx, sy) in enumerate(STOPS + [ROUTE[-1]]):
        t0 = 9.55 + i * .2
        home = i == len(STOPS)
        dot = '<circle r="%s" fill="#ffffff" stroke="%s" stroke-width="%s"/>' % (
            4.6 if home else 3.2, F["orange"] if home else F["route"], 2.2 if home else 1.6)
        pop = scale([(0, .01), (t0, .01), (t0 + .35, 1, "back"), (END, 1), (END + .01, .01, "lin")], T)
        o.append('<g transform="translate(%s %s)"><g>%s%s</g></g>' % (fmt(sx), fmt(sy), pop, dot))
    hx, hy = ROUTE[-1]
    o.append('<circle cx="%s" cy="%s" r="5" stroke="%s" stroke-width="1.6" opacity="0">%s%s</circle>' % (
        fmt(hx), fmt(hy), F["orange"],
        smil("r", [(0, 5), (BUS_IN, 5), (BUS_IN + 1.0, 17, "out"), (T, 17)], T),
        fade([(0, 0), (BUS_IN, 0), (BUS_IN + .05, .9, "lin"), (BUS_IN + 1.0, 0, "out")], T)))

    # the bus
    keys = bus_keys()
    bx, by = at(keys, POSTER)
    marker = ('<circle r="12" fill="%s" fill-opacity=".2">%s</circle>' % (F["route"], smil("r", [(0, 10), (.7, 14), (1.4, 10)], 1.4))
              + '<circle r="8.2" fill="%s" stroke="#ffffff" stroke-width="2"/>' % F["route"]
              + bus_glyph(0, 0, "#ffffff", F["route"]))
    o.append(grp('<g transform="translate(%s %s)">%s%s</g>' % (fmt(bx), fmt(by), move(keys, T), marker), 10.6, END, d=.25))

    # next-bus card
    cx, cy, cw, ch = X + 10, Y + 180, 214, 46
    o.append(wire(cx, cy, cw, ch, 9, 10.0, 10.55))
    c = [rr(cx, cy + 2, cw, ch, 9, fill=F["ink"], fill_opacity=.1), rr(cx, cy, cw, ch, 9, fill=F["card"], stroke=F["card_line"])]
    c.append(rr(cx + 10, cy + 11, 24, 24, 6, fill=F["route"]))
    s, _ = doc.text(uib, "1", cx + 22, cy + 27.6, 13, "#ffffff", anchor="middle")
    c.append(s)
    s, _ = doc.text(uib, "Centro – UFSCar", cx + 42, cy + 20.5, 10.5, F["ink"])
    c.append(s)
    s, _ = doc.text(ui, "Ponto Catedral", cx + 42, cy + 34, 9, F["muted"])
    c.append(s)
    s, _ = doc.text(ui, "Próximo ônibus", cx + cw - 10, cy + 17, 8, F["muted"], anchor="end")
    c.append(s)
    for j, (t0, v) in enumerate(ETA):
        t1 = ETA[j + 1][0] if j + 1 < len(ETA) else END
        s, _ = doc.text(uib, v, cx + cw - 10, cy + 35, 14, F["orange"] if t0 == BUS_IN else F["ink"], anchor="end")
        c.append('<g opacity="%d">%s%s</g>' % (vis(t0, t1), steps("opacity", [(0, 0), (t0, 1), (t1, 0)], T), s))
    o.append(grp("".join(c), 10.45, END, d=.3, dy=4))
    return "".join(o)


def toggle(x, y, t_on):
    track = smil("fill", [(0, F["line2"]), (t_on, F["line2"]), (t_on + .25, F["orange"], "io"), (END, F["orange"]), (END + .01, F["line2"], "lin")], T)
    knob = move([(0, (0, 0)), (t_on, (0, 0)), (t_on + .25, (12, 0), "io"), (END, (12, 0)), (END + .01, (0, 0), "lin")], T)
    on = POSTER > t_on
    return ('<rect x="%s" y="%s" width="26" height="14" rx="7" fill="%s">%s</rect>'
            '<g%s>%s<circle cx="%s" cy="%s" r="5" fill="#ffffff"/></g>') % (
        fmt(x), fmt(y), F["orange"] if on else F["line2"], track,
        ' transform="translate(12 0)"' if on else "", knob, fmt(x + 7), fmt(y + 7))


def scene_ship(doc):
    out = []
    ui, uim, uis = st("ui"), st("ui_m"), st("ui_s")
    # deploy banner (takes the prompt's place)
    msg = "Deployed. ponto is live."
    s, tw = doc.text(uim, msg, 0, 0, 13, F["fg"])
    bw = tw + 58
    bx = W / 2 - bw / 2
    ban = [rr(bx, 52, bw, 44, 22, fill=F["panel2"], stroke=F["line2"])]
    ban.append('<circle cx="%s" cy="74" r="10" fill="%s"/>' % (fmt(bx + 24), F["teal"]))
    ban.append('<path d="M%s 74.2l3 3 5.6-5.8" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' % (fmt(bx + 19.3), F["bg"]))
    s, _ = doc.text(uim, msg, bx + 42, 78.6, 13, F["fg"])
    ban.append(s)
    out.append(grp("".join(ban), 12.95, END, d=.35, dy=-6))

    # release panel (replaces the code)
    g = []
    s, _ = doc.text(uis, "Release", 36, 138, 12, F["fg"])
    g.append(s)
    s, _ = doc.text(st("code"), "v1.0", 384, 138, 11, F["fg3"], anchor="end")
    g.append(s)
    for j, (name, t_on) in enumerate([("Web", 14.0), ("iOS and Android", 14.4)]):
        y = 166 + j * 26
        s, _ = doc.text(ui, name, 36, y, 12, F["fg2"])
        g.append(s)
        g.append(toggle(358, y - 11, t_on))
    g.append('<rect x="36" y="206" width="350" height="1" fill="%s"/>' % F["line"])
    s, _ = doc.text(ui, "Riders today", 36, 228, 11.5, F["fg2"])
    g.append(s)
    counts = [(13.6, "0"), (15.0, "38"), (16.0, "112"), (17.0, "207")]
    for j, (t0, c) in enumerate(counts):
        t1 = counts[j + 1][0] if j + 1 < len(counts) else END
        s, cw = doc.text(st("count"), c, 36, 280, 40, F["fg"])
        g.append('<g opacity="%d">%s%s</g>' % (vis(t0, t1), steps("opacity", [(0, 0), (t0, 1), (t1, 0)], T), s))
        if j:
            s, _ = doc.text(st("ui_b"), "+%d" % (int(c) - int(counts[j - 1][1])), 36 + cw + 8, 262, 12, F["orange"])
            g.append('<g opacity="0">%s%s</g>' % (fade([(0, 0), (t0, 0), (t0 + .1, 1, "lin"), (t0 + .9, 0, "in")], T),
                                                  '<g>%s%s</g>' % (move([(0, (0, 0)), (t0, (0, 0)), (t0 + .9, (0, -14), "out")], T), s)))
    # sparkline
    pts = [(160, 304), (186, 300), (210, 302), (234, 290), (258, 293), (282, 276), (306, 280), (330, 258), (356, 250), (384, 230)]
    d = "M" + " L".join("%s %s" % p for p in pts)
    area_id = doc.uid("ar")
    doc.defs_add('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity=".28"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>' % (
        area_id, F["orange"], F["orange"]))
    area = '<path d="%s L384 312 L160 312Z" fill="url(#%s)"/>' % (d, area_id)
    cid = doc.uid("sp")
    doc.defs_add('<clipPath id="%s"><rect x="156" y="200" height="120" width="%s">%s</rect></clipPath>' % (
        cid, 232 if POSTER > 17.4 else 166, smil("width", [(0, 0), (14.6, 0), (17.4, 232, "soft"), (END, 232), (END + .01, 0, "lin")], T)))
    g.append('<g clip-path="url(#%s)">%s<path d="%s" stroke="%s" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></g>' % (
        cid, area, d, F["orange"]))
    g.append('<path d="M160 312H384" stroke="%s"/>' % F["line"])
    out.append(grp("".join(g), 13.55, END, d=.4, dy=8))

    # arrival alerts over the map
    alerts = [("Linha 1 em 2 min", "Ponto Catedral", 15.0), ("Linha 4 em 6 min", "Ponto USP", 16.0),
              ("Linha 2 em 1 min", "Ponto Rodoviária", 17.0)]
    for k, (title, stop, t0) in enumerate(alerts):
        tx, ty = 636, 168
        card = [rr(tx + 1, ty + 3, 180, 38, 10, fill=F["ink"], fill_opacity=.12)]
        card.append(rr(tx, ty, 180, 38, 10, fill=F["card"], stroke=F["card_line"]))
        card.append(rr(tx + 9, ty + 9, 20, 20, 6, fill=F["route"]))
        card.append(bus_glyph(tx + 19, ty + 19, "#ffffff", F["route"]))
        s, _ = doc.text(st("ui_b"), title, tx + 37, ty + 16, 10, F["ink"])
        card.append(s)
        s, _ = doc.text(ui, stop, tx + 37, ty + 29.5, 9.5, F["muted"])
        card.append(s)
        s, _ = doc.text(ui, "agora", tx + 170, ty + 16, 8.5, F["muted"], anchor="end")
        card.append(s)
        shifts = [(0, (24, 0)), (t0, (24, 0)), (t0 + .45, (0, 0), "out")]
        for later in alerts[k + 1:]:
            n = len([a for a in alerts[k + 1:] if a[2] <= later[2]])
            shifts.append((later[2], shifts[-1][1]))
            shifts.append((later[2] + .4, (0, 44 * n), "out"))
        shifts += [(END, shifts[-1][1]), (END + .01, (24, 0), "lin")]
        n_post = len([a for a in alerts[k + 1:] if a[2] <= POSTER])
        static = ' transform="translate(0 %d)"' % (44 * n_post) if POSTER >= t0 else ' transform="translate(24 0)"'
        body = "<g%s>%s%s</g>" % (static, move(shifts, T), "".join(card))
        out.append('<g opacity="%d">%s%s</g>' % (vis(t0, END), fade([(0, 0), (t0, 0), (t0 + .3, 1, "out"), (END, 1), (END + .01, 0, "lin")], T), body))
    return "".join(out)


CHAPTERS = [
    ("01", "Idea", "Start with a real problem.", 0.0, 3.5, "#c9d3de"),
    ("02", "Prompt", "Direct the AI with clarity.", 3.5, 7.5, F["teal"]),
    ("03", "Build", "AI does the heavy lifting.", 7.5, 13.0, F["teal"]),
    ("04", "Ship", "Launch, learn, iterate.", 13.0, 19.0, F["orange"]),
]


def chapter_bar(doc):
    o = ['<rect x="1" y="360" width="%d" height="1" fill="%s"/>' % (W - 2, F["line"])]
    sw, gap, x0 = 191, 14, 20
    for i, (num, name, desc, t0, t1, col) in enumerate(CHAPTERS):
        x = x0 + i * (sw + gap)
        o.append(rr(x, 377, sw, 3, 1.5, fill=F["line"]))
        wk = [(0, 0), (t0, 0), (t1, sw, "lin"), (19.25, sw), (19.6, 0, "lin")]
        ok = [(0, 1), (19.1, 1), (19.4, 0), (19.6, 0), (19.65, 1)]
        o.append('<rect x="%s" y="377" height="3" rx="1.5" width="%s" fill="%s">%s%s</rect>' % (
            x, sw if POSTER >= t1 else (0 if POSTER < t0 else sw * (POSTER - t0) / (t1 - t0)), col, smil("width", wk, T), fade(ok, T)))
        hi = [(0, .42), (t0, .42), (t0 + .3, 1, "out"), (19.1, 1), (19.5, .42)]
        s1, _ = doc.text(st("code"), num, x, 404, 11, F["fg3"])
        s1b, _ = doc.text(st("code"), num, x, 404, 11, col)
        s2, _ = doc.text(st("chap"), name, x + 24, 404.5, 15.5, F["fg"])
        s3, _ = doc.text(st("ui"), desc, x, 426, 12.5, F["fg2"])
        num_hi = '<g opacity="%d">%s%s</g>' % (vis(t0, 19.1), fade([(0, 0), (t0, 0), (t0 + .3, 1), (19.1, 1), (19.4, 0)], T), s1b)
        o.append('<g opacity="%s">%s%s%s%s</g>' % (1 if POSTER >= t0 else .42, smil("opacity", hi, T), s1, num_hi, s2))
        o.append(s3)
    return "".join(o)


def film(doc, oy):
    doc.defs_add(
        '<linearGradient id="rim" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="%s" stop-opacity=".7"/><stop offset=".3" stop-color="%s"/>'
        '<stop offset=".7" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity=".7"/></linearGradient>' % (
            F["teal"], F["line2"], F["line2"], F["orange"]),
        '<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r=".9" fill="%s"/></pattern>' % F["grid"],
        '<clipPath id="scene"><rect x="1" y="41" width="%d" height="319"/></clipPath>' % (W - 2),
    )
    scenes = scene_idea(doc) + scene_prompt(doc) + scene_build(doc) + scene_ship(doc)
    master = fade([(0, 1), (18.75, 1), (19.3, 0, "io"), (19.6, 0), (19.62, 1, "lin")], T)
    return (
        '<g transform="translate(0 %s)">' % fmt(oy)
        + chrome_bar(doc)
        + '<rect x="1" y="41" width="%d" height="319" fill="url(#dots)"/>' % (W - 2)
        + '<g clip-path="url(#scene)"><g>%s%s</g></g>' % (master, scenes)
        + chapter_bar(doc)
        + "</g>"
    )


# ------------------------------------------------------------------ header (theme-dependent)

LEAD = "I build software with AI, from idea to launch."


def build(theme):
    t = theme
    FY = 205            # the film starts 42 px below the statement's baseline
    H = FY + 444 + 2
    doc = Doc(W, H, "Victor Herculini. " + LEAD,
              "Animated film of the workflow: Idea, Prompt, Build, Ship.")
    o = []
    # live status
    o.append('<circle cx="6" cy="15" r="3.6" fill="%s"/>' % t["orange"])
    o.append('<circle cx="6" cy="15" r="3.6" stroke="%s" stroke-width="1.4">%s%s</circle>' % (
        t["orange"], smil("r", [(0, 3.6), (1.8, 11, "out"), (2.4, 11)], 2.4), fade([(0, .7), (1.8, 0, "out"), (2.4, 0)], 2.4)))
    s, _ = doc.text(st("ui_m"), "Shipping from São Carlos, Brazil", 19, 19.6, 14, t["fg2"])
    o.append(s)

    # the name, drawn like a type specimen: guides, outlines, then solid ink
    name = st("name")
    size = 91.4
    m = name.metrics(size)
    base = 44 + m["cap"]
    guides = []
    for y in (base - m["cap"], base - m["x"], base):
        guides.append('<path d="M0 %sH%d" stroke="%s" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0" opacity=".16">%s%s</path>' % (
            fmt(y), W, t["teal"],
            smil("stroke-dashoffset", [(0, 1), (0.05, 1), (0.85, 0, "out")], 1, once=True),
            smil("opacity", [(0, .9), (1.4, .9), (2.6, .16, "io")], 1, once=True)))
    o.append("".join(guides))
    glyphs, nw = doc.glyph_paths(name, "Victor Herculini", 0, base, size)
    shift = (W - nw) / 2
    sw = 1.25 / glyphs[0][3]
    ink = []
    k = 0
    for ch, d, gx, sc in glyphs:
        t0 = 0.2 + k * 0.055
        k += 1
        tr = 'transform="translate(%s %s) scale(%s)"' % (fmt(gx + shift), fmt(base), repr(round(sc, 6)))
        ink.append('<path %s d="%s" stroke="%s" stroke-width="%s" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0" opacity="0">%s%s</path>' % (
            tr, d, t["teal"], fmt(sw),
            smil("stroke-dashoffset", [(0, 1), (t0, 1), (t0 + 0.95, 0, "io")], 1, once=True),
            smil("opacity", [(0, 1), (t0 + 1.0, 1), (t0 + 1.5, 0, "io")], 1, once=True)))
        ink.append('<path %s d="%s" fill="%s">%s</path>' % (
            tr, d, t["fg"], smil("opacity", [(0, 0), (t0 + 0.55, 0), (t0 + 1.15, 1, "io")], 1, once=True)))
    o.append("".join(ink))

    # statement
    s, _ = doc.text(st("lead"), LEAD, 0, base + 52, 25, t["fg"])
    o.append('<g>%s%s</g>' % (smil("opacity", [(0, 0), (1.0, 0), (1.6, 1, "io")], 1, once=True), s))

    o.append(film(doc, FY))
    doc.add(*o)
    return doc
