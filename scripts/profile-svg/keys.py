"""What I build and operate, as a keyboard: teal keys build, orange keys grow, Anything is the space bar.

The keys are pressed one after another, as if someone were typing the list.
"""
import random

from lib import Doc, W, fmt, smil, fade, move
from styles import st
from parts import heading, keycap

ROWS = [
    [("Websites", "b"), ("Web Apps", "b"), ("Mobile Apps", "b"), ("SaaS", "b"), ("E-Commerce Stores", "g"), ("Landing Pages", "g")],
    [("Sales Funnels", "g"), ("Dashboards", "b"), ("MVPs", "b"), ("AI Agents", "b"), ("Automations", "b"), ("Paid Traffic", "g")],
    [("Meta & Google Ads", "g"), ("Chatbots", "b"), ("APIs", "b"), ("CRO & Tracking", "g"), ("Internal Tools", "b"), ("Integrations", "b")],
]
SPACE = "Anything"
TK = 12.0          # loop length
KH, DEPTH, GAP, PAD = 44, 6, 9, 14


def press_times(n):
    order = list(range(n))
    random.Random(7).shuffle(order)
    rhythm = [.46, .58, .4, .62, .5, .44]
    t, out = .6, {}
    for j, i in enumerate(order):
        out[i] = t
        t += rhythm[j % len(rhythm)]
    return out, t + .3


def build_builds(t):
    items = [k for row in ROWS for k in row]
    doc = Doc(W, 10, "What I build and operate",
              "A keyboard of what I build and operate: " + ", ".join(k for k, _ in items) + ", and anything.")
    o = []
    s, _ = heading(doc, t, "What I build and operate")
    o.append(s)

    # legend
    ui = st("ui_m")
    lx = W
    for label, color in [("Grow", "orange"), ("Build", "teal")]:
        w = ui.width(label, 13.5)
        lx -= w
        s, _ = doc.text(ui, label, lx, 46, 13.5, t["fg2"])
        o.append(s)
        o.append('<circle cx="%s" cy="41.5" r="4" fill="%s"/>' % (fmt(lx - 10), t[color]))
        lx -= 32

    # underglow: a blurred copy of the key in its category colour, lit while the key is down
    doc.defs_add('<filter id="bl" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>')

    y0 = 78
    rows_n = len(ROWS) + 1
    deck_h = PAD * 2 + rows_n * (KH + DEPTH) + (rows_n - 1) * GAP
    o.append('<rect x=".5" y="%s" width="%d" height="%s" rx="18" fill="%s" stroke="%s"/>' % (
        fmt(y0 + .5), W - 1, fmt(deck_h), t["deck"], t["deck_line"]))

    key = st("key")
    inner = W - PAD * 2
    times, t_space = press_times(len(items))
    glows, caps = [], []
    idx = 0
    for r, row in enumerate(ROWS + [[(SPACE, "both")]]):
        ky = y0 + PAD + r * (KH + DEPTH + GAP)
        size = 15 if row[0][1] == "both" else 13.5
        natural = [key.width(label, size) + 40 for label, _ in row]
        extra = (inner - sum(natural) - GAP * (len(row) - 1)) / len(row)
        kx = PAD
        for label, cat in row:
            kw = natural.pop(0) + extra
            tp = t_space if cat == "both" else times[idx]
            dur_glow = 1.6 if cat == "both" else 1.1
            halves = ([("teal", kx - 3, kw / 2 + 12), ("orange", kx + kw / 2 - 9, kw / 2 + 12)] if cat == "both"
                      else [("teal" if cat == "b" else "orange", kx - 3, kw + 6)])
            for color, gx, gw in halves:
                glows.append('<rect x="%s" y="%s" width="%s" height="%s" rx="12" fill="%s" filter="url(#bl)" opacity="0">%s</rect>' % (
                    fmt(gx), fmt(ky + 2), fmt(gw), fmt(KH + DEPTH + 2), t[color],
                    fade([(0, 0), (tp, 0), (tp + .08, .9, "out"), (tp + dur_glow, 0, "io")], TK)))
            base, face = keycap(doc, t, kx, ky, kw, KH, DEPTH)
            # LEDs mark the category
            leds = ([("teal", 0), ("orange", 8)] if cat == "both" else [("teal" if cat == "b" else "orange", 0)])
            led = "".join('<circle cx="%s" cy="%s" r="2.4" fill="%s"/>' % (fmt(kx + 12 + dx), fmt(ky + 12), t[c]) for c, dx in leds)
            s, _ = doc.text(key, label, kx + kw / 2, ky + KH / 2 + 4.9, size, t["key_txt"], anchor="middle")
            mv = move([(0, (0, 0)), (tp, (0, 0)), (tp + .06, (0, 3), "out"), (tp + .2, (0, 3)), (tp + .36, (0, 0), "io")], TK)
            caps.append(base + "<g>%s%s%s%s</g>" % (mv, face, led, s))
            kx += kw + GAP
            if cat != "both":
                idx += 1
    o.append("".join(glows))
    o.append("".join(caps))
    doc.h = y0 + deck_h + 4
    doc.add(*o)
    return doc
