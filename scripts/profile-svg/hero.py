"""Hero: the name, built like a typeface drawing, over a 20 s film of the workflow.

Film chapters = the four workflow steps (Idea, Prompt, Build, Ship):
an idea, a prompt, AI building a coffee store with Pix checkout, then deploy, ads and orders.
"""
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


def scene_idea(doc):
    txt = "small coffee roasters can't sell online."
    size, base = 23, 208
    hand = st("hand")
    runs, w = hand.glyph_runs(txt, size)
    x0 = W / 2 - w / 2
    s, _ = doc.text(hand, txt, x0, base, size, F["fg"])
    cid = doc.uid("ci")
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="%s" height="44" width="0">%s</rect></clipPath>' % (
        cid, fmt(x0 - 6), base - 30,
        smil("width", [(0, 0), (0.35, 0), (2.35, w + 12, "soft"), (END, w + 12), (END + 0.01, 0, "lin")], T)))
    # orange scribble under "sell online"
    i0 = txt.index("sell")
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


PROMPT = "Build an online store for a coffee roaster, with Pix checkout."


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
    [("export ", "kw"), ("default ", "kw"), ("function ", "kw"), ("Store", "ident"), ("() {", "punc")],
    [("  const ", "kw"), ("coffees ", "ident"), ("= ", "punc"), ("useProducts", "ident"), ("(", "punc"), ('"coffee"', "s"), (")", "punc")],
    [("  return ", "kw"), ("(", "punc")],
    [("    <", "punc"), ("Shop ", "tag"), ("brand", "attr"), ("=", "punc"), ('"torra"', "s"), (">", "punc")],
    [("      <", "punc"), ("Hero ", "tag"), ("title", "attr"), ("=", "punc"), ('"Café especial"', "s"), (" />", "punc")],
    [("      <", "punc"), ("Grid ", "tag"), ("items", "attr"), ("={", "punc"), ("coffees", "ident"), ("} />", "punc")],
    [("      <", "punc"), ("Checkout ", "tag"), ("pay", "attr"), ("={", "punc"), ('["pix", "card"]', "s"), ("} />", "punc")],
    [("    </", "punc"), ("Shop", "tag"), (">", "punc")],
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
    for i, name in enumerate(["store.tsx", "checkout.ts", "pix.ts"]):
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

    # ---- preview (browser + coffee store)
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
    page = ['<rect x="%s" y="%s" width="408" height="212" fill="%s"/>' % (X + 1, Y + 24, F["cream"])]
    page.append(store(doc, X, Y))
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


def bag(cx, top, label, accent):
    """Small coffee bag illustration (34 x 40)."""
    x = cx - 15
    return (
        '<path d="M%s %sh30l2 36a3 3 0 0 1 -3 3h-28a3 3 0 0 1 -3 -3z" fill="%s"/>' % (fmt(x), fmt(top + 3), F["kraft"])
        + '<path d="M%s %sh30v-4l-2.5 1.6-2.5-1.6-2.5 1.6-2.5-1.6-2.5 1.6-2.5-1.6-2.5 1.6-2.5-1.6-2.5 1.6-2.5-1.6-2.5 1.6-2.5-1.6z" fill="%s"/>' % (
            fmt(x), fmt(top + 4), F["kraft2"])
        + rr(x + 6, top + 14, 18, 16, 2.5, fill=label)
        + '<ellipse cx="%s" cy="%s" rx="3.6" ry="5" fill="%s" transform="rotate(25 %s %s)"/>' % (
            fmt(cx), fmt(top + 22), accent, fmt(cx), fmt(top + 22))
        + '<path d="M%s %sq1.4 2.6 0 6" stroke="%s" stroke-width=".9" transform="rotate(25 %s %s)"/>' % (
            fmt(cx), fmt(top + 19), label, fmt(cx), fmt(top + 22))
    )


def store(doc, X, Y):
    o = []
    ui, uis, uib = st("ui"), st("ui_s"), st("ui_b")
    # nav
    o.append(wire(X + 9, Y + 29, 392, 18, 5, 8.05, 8.6))
    nav = []
    s, _ = doc.text(st("logo"), "torra", X + 14, Y + 42.5, 13.5, F["espresso"])
    nav.append(s)
    links = ["Cafés", "Assinatura", "Contato"]
    nx = X + 378 - sum(ui.width(n, 9) for n in links) - 12 * (len(links) - 1)
    for name in links:
        s, w = doc.text(ui, name, nx, Y + 41.5, 9, F["espresso2"])
        nav.append(s)
        nx += w + 12
    nav.append('<path d="M%s %sh2l1.6 6.4h6.3l1.3-4.6h-8.6" stroke="%s" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round"/>' % (
        fmt(X + 388), fmt(Y + 33.8), F["espresso"]))
    o.append(grp("".join(nav), 8.45, END, d=.3))
    # banner
    o.append(wire(X + 9, Y + 52, 392, 76, 9, 8.5, 9.1))
    gid = doc.uid("es")
    doc.defs_add('<linearGradient id="%s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (
        gid, F["espresso2"], F["espresso"]))
    ban = [rr(X + 9, Y + 52, 392, 76, 9, fill="url(#%s)" % gid)]
    s, _ = doc.text(uib, "Café especial,", X + 24, Y + 78, 15.5, F["cream"])
    ban.append(s)
    s, _ = doc.text(uib, "direto do produtor.", X + 24, Y + 96, 15.5, F["cream"])
    ban.append(s)
    bw = uib.width("Comprar", 8.5) + 22
    ban.append(rr(X + 24, Y + 104, bw, 16, 8, fill=F["orange"]))
    s, _ = doc.text(uib, "Comprar", X + 24 + bw / 2, Y + 115, 8.5, "#ffffff", anchor="middle")
    ban.append(s)
    for (bx, by, rot, c) in [(330, 80, 30, F["kraft"]), (356, 98, -20, F["orange"]), (318, 107, 70, F["kraft2"]), (372, 70, 50, F["kraft2"])]:
        ban.append('<g transform="translate(%s %s) rotate(%s)"><ellipse rx="8" ry="11" fill="%s"/><path d="M0 -8q3 8 0 16" stroke="%s" stroke-width="1.3"/></g>' % (
            X + bx, Y + by, rot, c, F["espresso"]))
    o.append(grp("".join(ban), 8.95, END, d=.35))
    # products
    items = [("Bourbon Amarelo", "R$ 49,90", F["teal"]), ("Catuaí Vermelho", "R$ 54,90", F["orange"]), ("Mundo Novo", "R$ 62,00", F["cream"])]
    for i, (name, price, lab) in enumerate(items):
        cx = X + 9 + i * 134
        t0 = 9.35 + i * .22
        o.append(wire(cx, Y + 135, 124, 94, 9, t0, t0 + .55))
        c = [rr(cx, Y + 135, 124, 94, 9, fill=F["card"], stroke=F["card_line"])]
        c.append(bag(cx + 62, Y + 141, lab, F["espresso"] if lab != F["cream"] else F["kraft2"]))
        s, _ = doc.text(uis, name, cx + 10, Y + 199, 9.5, F["espresso"])
        c.append(s)
        s, _ = doc.text(uib, price, cx + 10, Y + 214, 9.5, F["orange"])
        c.append(s)
        c.append('<circle cx="%s" cy="%s" r="8" fill="%s"/><path d="M%s %sh6M%s %sv6" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/>' % (
            cx + 108, Y + 210, F["espresso"], cx + 105, Y + 210, cx + 108, Y + 207))
        o.append(grp("".join(c), t0 + .45, END, d=.3, dy=4))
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
    s, tw = doc.text(uim, "Deployed. Your store is live.", 0, 0, 13, F["fg"])
    bw = tw + 58
    bx = W / 2 - bw / 2
    ban = [rr(bx, 52, bw, 44, 22, fill=F["panel2"], stroke=F["line2"])]
    ban.append('<circle cx="%s" cy="74" r="10" fill="%s"/>' % (fmt(bx + 24), F["teal"]))
    ban.append('<path d="M%s 74.2l3 3 5.6-5.8" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' % (fmt(bx + 19.3), F["bg"]))
    s, _ = doc.text(uim, "Deployed. Your store is live.", bx + 42, 78.6, 13, F["fg"])
    ban.append(s)
    out.append(grp("".join(ban), 12.95, END, d=.35, dy=-6))

    # growth panel (replaces the code)
    g = []
    s, _ = doc.text(uis, "Campaigns", 36, 138, 12, F["fg"])
    g.append(s)
    s, _ = doc.text(ui, "turned on", 384, 138, 11, F["fg3"], anchor="end")
    g.append(s)
    for j, (name, t_on) in enumerate([("Meta Ads", 14.0), ("Google Ads", 14.4)]):
        y = 166 + j * 26
        s, _ = doc.text(ui, name, 36, y, 12, F["fg2"])
        g.append(s)
        g.append(toggle(358, y - 11, t_on))
    g.append('<rect x="36" y="206" width="350" height="1" fill="%s"/>' % F["line"])
    s, _ = doc.text(ui, "Orders today", 36, 228, 11.5, F["fg2"])
    g.append(s)
    counts = [(13.6, "0"), (15.0, "1"), (16.0, "2"), (17.0, "3")]
    for j, (t0, c) in enumerate(counts):
        t1 = counts[j + 1][0] if j + 1 < len(counts) else END
        s, _ = doc.text(st("count"), c, 36, 280, 40, F["fg"])
        g.append('<g opacity="%d">%s%s</g>' % (vis(t0, t1), steps("opacity", [(0, 0), (t0, 1), (t1, 0)], T), s))
        if j:
            s, _ = doc.text(st("ui_b"), "+1", 64, 262, 12, F["orange"])
            g.append('<g opacity="0">%s%s</g>' % (fade([(0, 0), (t0, 0), (t0 + .1, 1, "lin"), (t0 + .9, 0, "in")], T),
                                                  '<g>%s%s</g>' % (move([(0, (0, 0)), (t0, (0, 0)), (t0 + .9, (0, -14), "out")], T), s)))
    # sparkline
    pts = [(118, 300), (150, 296), (178, 298), (206, 284), (236, 288), (262, 268), (292, 272), (318, 250), (346, 244), (384, 226)]
    d = "M" + " L".join("%s %s" % p for p in pts)
    area_id = doc.uid("ar")
    doc.defs_add('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity=".28"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>' % (
        area_id, F["orange"], F["orange"]))
    area = '<path d="%s L384 312 L118 312Z" fill="url(#%s)"/>' % (d, area_id)
    cid = doc.uid("sp")
    doc.defs_add('<clipPath id="%s"><rect x="114" y="200" height="120" width="%s">%s</rect></clipPath>' % (
        cid, 274 if POSTER > 17.4 else 200, smil("width", [(0, 0), (14.6, 0), (17.4, 274, "soft"), (END, 274), (END + .01, 0, "lin")], T)))
    g.append('<g clip-path="url(#%s)">%s<path d="%s" stroke="%s" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></g>' % (
        cid, area, d, F["orange"]))
    g.append('<path d="M118 312H384" stroke="%s"/>' % F["line"])
    out.append(grp("".join(g), 13.55, END, d=.4, dy=8))

    # order toasts over the store
    orders = [("R$ 49,90", 15.0), ("R$ 104,80", 16.0), ("R$ 62,00", 17.0)]
    for k, (amount, t0) in enumerate(orders):
        tx, ty = 636, 146
        card = [rr(tx + 1, ty + 3, 180, 38, 10, fill="#2a1b12", fill_opacity=.12)]
        card.append(rr(tx, ty, 180, 38, 10, fill="#ffffff", stroke="#eadfd2"))
        card.append('<circle cx="%s" cy="%s" r="9" fill="%s" fill-opacity=".14"/><circle cx="%s" cy="%s" r="3.6" fill="%s"/>' % (
            tx + 19, ty + 19, F["orange"], tx + 19, ty + 19, F["orange"]))
        s, _ = doc.text(st("ui_b"), "New order", tx + 35, ty + 16, 10, F["espresso"])
        card.append(s)
        s, _ = doc.text(ui, "%s via Pix" % amount, tx + 35, ty + 29.5, 9.5, F["muted"])
        card.append(s)
        s, _ = doc.text(ui, "now", tx + 168, ty + 16, 8.5, F["muted"], anchor="end")
        card.append(s)
        shifts = [(0, (24, 0)), (t0, (24, 0)), (t0 + .45, (0, 0), "out")]
        for later in orders[k + 1:]:
            n = len([o for o in orders[k + 1:] if o[1] <= later[1]])
            shifts.append((later[1], shifts[-1][1]))
            shifts.append((later[1] + .4, (0, 44 * n), "out"))
        shifts += [(END, shifts[-1][1]), (END + .01, (24, 0), "lin")]
        n_post = len([o for o in orders[k + 1:] if o[1] <= POSTER])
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

ROLES = "Software developer for web and mobile, AI developer and operator, e-commerce and paid traffic, founder."


def build(theme):
    t = theme
    FY = 236
    H = FY + 444 + 2
    doc = Doc(W, H, "Victor Herculini. I build software with AI, then I make it sell.",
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

    # statement + roles
    s, _ = doc.text(st("lead"), "I build software with AI, then I make it sell.", 0, base + 52, 25, t["fg"])
    o.append('<g>%s%s</g>' % (smil("opacity", [(0, 0), (1.0, 0), (1.6, 1, "io")], 1, once=True), s))
    s, _ = doc.text(st("ui"), ROLES, 0, base + 83, 15, t["fg2"])
    o.append('<g>%s%s</g>' % (smil("opacity", [(0, 0), (1.2, 0), (1.8, 1, "io")], 1, once=True), s))

    o.append(film(doc, FY))
    doc.add(*o)
    return doc
