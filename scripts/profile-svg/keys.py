"""What I build, as a keyboard that writes prompts: every key pressed completes "Build …" in the prompt
beside the heading, and the space bar ends it with "Build anything.", which is then sent.

The keys are pressed one after another, as if someone were typing the list.
"""
import math
import random

from lib import Doc, W, fmt, fade, move, steps
from styles import st
from parts import heading, keycap

ROWS = [
    ["Websites", "Web Apps", "Mobile Apps", "SaaS"],
    ["Dashboards", "MVPs", "AI Agents", "Automations"],
    ["Chatbots", "APIs", "Internal Tools", "Integrations"],
]
SPACE = "Anything"
TK = 10.0          # loop length
KH, DEPTH, GAP, PAD = 44, 6, 9, 14
PROMPT = "Build "
CY = 41.5          # middle of the prompt, level with the heading's capitals


def press_times(n):
    order = list(range(n))
    random.Random(7).shuffle(order)
    rhythm = [.46, .58, .4, .62, .5, .44]
    t, out = .6, {}
    for j, i in enumerate(order):
        out[i] = t
        t += rhythm[j % len(rhythm)]
    return out, t + .3


def phrase(label):
    """How a key reads inside the prompt: lowercase, acronyms kept (Web Apps: web apps, AI Agents: AI agents)."""
    return " ".join(w if w[1:] != w[1:].lower() else w.lower() for w in label.split())


def prompt(doc, t, typed):
    """The prompt box. typed: [(time, text)] in order; each text replaces the last, a letter at a time."""
    ui = st("ui")
    size = 15
    lead = ui.width(PROMPT, size)
    pw = math.ceil(38 + lead + max(ui.width(s, size) for _, s in typed) + 58)
    px, ph = W - pw, 40
    tx = px + 38 + lead                       # where the typed part starts
    o = ['<rect x="%s" y="%s" width="%s" height="%s" rx="20" fill="%s" stroke="%s"/>' % (
        fmt(px + .5), fmt(CY - ph / 2), fmt(pw - 1), ph, t["deck"], t["deck_line"])]
    o.append('<path d="M0 -8C.8 -2.6 2.6 -.8 8 0C2.6 .8 .8 2.6 0 8C-.8 2.6 -2.6 .8 -8 0C-2.6 -.8 -.8 -2.6 0 -8Z" '
             'transform="translate(%s %s) scale(.8)" fill="%s"/>' % (fmt(px + 20), fmt(CY), t["teal"]))
    s, _ = doc.text(ui, PROMPT.strip(), px + 38, CY + 5.3, size, t["fg"])
    o.append(s)

    # each text shows from its key press to the next one, typed a letter at a time behind a clip
    width, texts = [(0, 0)], []
    for k, (t0, text) in enumerate(typed):
        last = k == len(typed) - 1
        t1 = TK if last else typed[k + 1][0]
        dt = .045 if last else min(.03, (t1 - t0 - .12) / len(text))
        width += [(t0 + .06 + dt * j, ui.width(text[:j + 1], size)) for j in range(len(text))]
        if not last:
            width.append((t1, 0))
        s, _ = doc.text(ui, text, tx, CY + 5.3, size, t["fg"])
        keys = [(0, 0), (t0, 1)] + ([] if last else [(t1, 0)])
        texts.append('<g opacity="%d">%s%s</g>' % (last, steps("opacity", keys, TK), s))
    cid = doc.uid("pr")
    full = width[-1][1]
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="%s" width="%s" height="30">%s</rect></clipPath>' % (
        cid, fmt(tx - 1), fmt(CY - 15), fmt(full + 2), steps("width", [(a, w + 2 if w else 0) for a, w in width], TK)))
    o.append('<g clip-path="url(#%s)">%s</g>' % (cid, "".join(texts)))
    o.append('<rect x="%s" y="%s" width="1.6" height="18" rx=".8" fill="%s">%s'
             '<animate attributeName="opacity" values="1;0" keyTimes="0;.5" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>' % (
                 fmt(tx + full + 1.5), fmt(CY - 9), t["teal"], steps("x", [(a, tx + w + 1.5) for a, w in width], TK)))

    # send button, lit once "anything." is in
    bx = px + pw - 21
    arrow = "M%s %sV%sM%s %sL%s %s %s %s" % (fmt(bx), fmt(CY + 5), fmt(CY - 5), fmt(bx - 4.5), fmt(CY - .5),
                                              fmt(bx), fmt(CY - 5.5), fmt(bx + 4.5), fmt(CY - .5))
    sent = typed[-1][0] + .06 + .045 * len(typed[-1][1]) + .25
    o.append('<circle cx="%s" cy="%s" r="12.5" stroke="%s"/>' % (fmt(bx), fmt(CY), t["deck_line"])
             + '<path d="%s" stroke="%s" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>' % (arrow, t["fg3"])
             + '<g opacity="1">%s<circle cx="%s" cy="%s" r="12.5" fill="%s"/>' % (
                 fade([(0, 0), (sent, 0), (sent + .2, 1, "out"), (TK - .5, 1), (TK - .1, 0)], TK), fmt(bx), fmt(CY), t["teal"])
             + '<path d="%s" stroke="%s" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></g>' % (arrow, t["page"]))
    return "".join(o)


def build_builds(t):
    items = [k for row in ROWS for k in row]
    doc = Doc(W, 10, "What I build",
              "A keyboard that types prompts: Build " + ", ".join(phrase(k) for k in items) + ", and anything.")
    o = []
    s, _ = heading(doc, t, "What I build")
    o.append(s)

    times, t_space = press_times(len(items))
    typed = sorted((times[i], phrase(k)) for i, k in enumerate(items)) + [(t_space, phrase(SPACE) + ".")]
    o.append(prompt(doc, t, typed))

    # underglow: a blurred teal copy of the key, lit while the key is down
    doc.defs_add('<filter id="bl" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>')

    y0 = 78
    rows_n = len(ROWS) + 1
    deck_h = PAD * 2 + rows_n * (KH + DEPTH) + (rows_n - 1) * GAP
    o.append('<rect x=".5" y="%s" width="%d" height="%s" rx="18" fill="%s" stroke="%s"/>' % (
        fmt(y0 + .5), W - 1, fmt(deck_h), t["deck"], t["deck_line"]))

    key = st("key")
    inner = W - PAD * 2
    glows, caps = [], []
    idx = 0
    for r, row in enumerate(ROWS + [[SPACE]]):
        ky = y0 + PAD + r * (KH + DEPTH + GAP)
        space = row == [SPACE]
        size = 16 if space else 15
        natural = [key.width(label, size) + 40 for label in row]
        extra = (inner - sum(natural) - GAP * (len(row) - 1)) / len(row)
        kx = PAD
        for label in row:
            kw = natural.pop(0) + extra
            tp = t_space if space else times[idx]
            glows.append('<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="%s" filter="url(#bl)" opacity="0">%s</rect>' % (
                fmt(kx - 3), fmt(ky + 2), fmt(kw + 6), fmt(KH + DEPTH + 2), t["teal"],
                fade([(0, 0), (tp, 0), (tp + .08, .9, "out"), (tp + (1.6 if space else 1.1), 0, "io")], TK)))
            base, face = keycap(doc, t, kx, ky, kw, KH, DEPTH)
            # the LED stays lit once its key has been pressed, until the loop starts over
            led = '<circle cx="%s" cy="%s" r="2.4" fill="%s" opacity="1">%s</circle>' % (
                fmt(kx + 12), fmt(ky + 12), t["teal"],
                fade([(0, .25), (tp, .25), (tp + .1, 1, "out"), (TK - .5, 1), (TK - .1, .25)], TK))
            s, _ = doc.text(key, label, kx + kw / 2, ky + KH / 2 + 5.4, size, t["key_txt"], anchor="middle")
            mv = move([(0, (0, 0)), (tp, (0, 0)), (tp + .06, (0, 3), "out"), (tp + .2, (0, 3)), (tp + .36, (0, 0), "io")], TK)
            caps.append(base + "<g>%s%s%s%s</g>" % (mv, face, led, s))
            kx += kw + GAP
            if not space:
                idx += 1
    o.append("".join(glows))
    o.append("".join(caps))
    doc.h = y0 + deck_h + 4
    doc.add(*o)
    return doc
