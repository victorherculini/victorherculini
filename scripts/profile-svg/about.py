"""About: a short bio, Brazil with São Carlos marked, and four facts."""
import json
import math
import os

from lib import Doc, W, NODE_MODULES, fmt, smil, fade, wrap
from styles import st
from parts import heading

GEO = os.path.join(NODE_MODULES, "world-atlas", "countries-50m.json")
SAO_CARLOS = (-47.8908, -22.0175)

BIO = ("I'm Victor, a software developer and founder from São Carlos, Brazil. I work AI-native: "
       "I direct AI to design, code and ship web apps, mobile apps and automations, with whatever "
       "tools the problem needs. The other half of the job is growth: online stores, sales funnels "
       "and paid traffic on Meta and Google.")

FACTS = [("Based in", "São Carlos, SP, Brazil"),
         ("Studying", "Systems Analysis and Development at IFSP Araraquara"),
         ("Mindset", "AI-native. Outcome first."),
         ("Stack", "None. AI builds with whatever the problem needs.")]

NOTE = ["Brazil's tech capital,", "by federal law"]


# ------------------------------------------------------------------ map

def _rings():
    with open(GEO, encoding="utf-8") as f:
        d = json.load(f)
    (sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]
    arcs = []
    for arc in d["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    g = next(x for x in d["objects"]["countries"]["geometries"] if x.get("id") == "076")
    rings = []
    for poly in g["arcs"]:
        pts = []
        for a in poly[0]:   # outer ring
            seg = arcs[a] if a >= 0 else arcs[~a][::-1]
            pts.extend(seg if not pts else seg[1:])
        rings.append(pts)
    return rings


def _area(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2


def _simplify(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-9
    i_max, d_max = 0, -1
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / n
        if d > d_max:
            i_max, d_max = i, d
    if d_max <= tol:
        return [pts[0], pts[-1]]
    return _simplify(pts[:i_max + 1], tol)[:-1] + _simplify(pts[i_max:], tol)


def brazil(x0, y0, width):
    """Path data for Brazil fitted to `width`, the projection, and the height."""
    rings = _rings()
    main = max(rings, key=_area)
    lon0, lon1 = min(p[0] for p in main), max(p[0] for p in main)
    lat0, lat1 = min(p[1] for p in main), max(p[1] for p in main)
    c = math.cos(math.radians((lat0 + lat1) / 2))
    k = width / ((lon1 - lon0) * c)

    def proj(lon, lat):
        return x0 + (lon - lon0) * c * k, y0 + (lat1 - lat) * k

    parts = []
    for r in rings:
        # keep the mainland and coastal islands (Marajó etc.), drop the far Atlantic ones
        if r is not main and (min(p[0] for p in r) > lon1 + .3 or _area(r) * k * k < 6):
            continue
        pp = [proj(*p) for p in r]
        # a closed ring starts and ends on the same point: split it at the farthest point first
        far = max(range(len(pp)), key=lambda i: math.dist(pp[0], pp[i]))
        pts = _simplify(pp[:far + 1], .4)[:-1] + _simplify(pp[far:], .4)
        parts.append("M" + "L".join("%s %s" % (fmt(round(x, 1)), fmt(round(y, 1))) for x, y in pts) + "Z")
    return "".join(parts), proj, (lat1 - lat0) * k


# ------------------------------------------------------------------ section

def build_about(t):
    body, ui_m, hand = st("body"), st("ui_m"), st("hand")
    o = []
    doc = Doc(W, 10, "About Victor Herculini", BIO)
    s, _ = heading(doc, t, "About")
    o.append(s)

    # bio
    lines = wrap(body, BIO, 17, 468)
    y = 100
    for ln in lines:
        s, _ = doc.text(body, ln, 0, y, 17, t["fg2"])
        o.append(s)
        y += 28
    bio_bottom = y - 28

    # map, drawn on once
    mx, my, mw = 506, 14, 232
    d, proj, mh = brazil(mx, my, mw)
    o.append('<path d="%s" fill="%s" fill-opacity="0">%s</path>' % (
        d, t["fg"], smil("fill-opacity", [(0, 0), (1.4, 0), (2.4, .05, "io")], 1, once=True)))
    o.append('<path d="%s" stroke="%s" stroke-width="1.1" stroke-linejoin="round" pathLength="1" '
             'stroke-dasharray="1 1" stroke-dashoffset="0">%s</path>' % (
                 d, t["fg3"], smil("stroke-dashoffset", [(0, 1), (2.2, 0, "io")], 1, once=True)))
    cx, cy = proj(*SAO_CARLOS)
    dot = ('<circle cx="%s" cy="%s" r="4.5" fill="%s"/>'
           '<circle cx="%s" cy="%s" r="4.5" stroke="%s" stroke-width="1.4">%s%s</circle>') % (
        fmt(cx), fmt(cy), t["orange"], fmt(cx), fmt(cy), t["orange"],
        smil("r", [(0, 4.5), (1.8, 15, "out"), (2.4, 15)], 2.4), fade([(0, .7), (1.8, 0, "out"), (2.4, 0)], 2.4))
    o.append('<g opacity="1">%s%s</g>' % (smil("opacity", [(0, 0), (1.9, 0), (2.3, 1, "out")], 1, once=True), dot))

    # handwritten note in the Atlantic, with an arrow back to the dot
    nw = max(hand.width(ln, 13) for ln in NOTE)
    nx, ny = W - nw - 2, cy + 52
    note = []
    for i, ln in enumerate(NOTE):
        s, _ = doc.text(hand, ln, nx, ny + i * 19, 13, t["fg2"])
        note.append(s)
    cid = doc.uid("nt")
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="%s" height="48" width="%s">%s</rect></clipPath>' % (
        cid, fmt(nx - 2), fmt(ny - 15), fmt(nw + 6),
        smil("width", [(0, 0), (2.6, 0), (3.8, nw + 6, "soft")], 1, once=True)))
    # the arrow leaves the note upwards, swings out over the sea and comes back to the dot from the east
    ex, ey = cx + 9, cy + 1
    arrow = 'M%s %sC%s %s %s %s %s %s' % (
        fmt(nx + 20), fmt(ny - 16), fmt(nx + 34), fmt(cy + 14), fmt(cx + 34), fmt(cy - 2), fmt(ex), fmt(ey))
    head_ = 'M%s %sl5.4 -3.6M%s %sl5.2 3.8' % (fmt(ex), fmt(ey), fmt(ex), fmt(ey))
    o.append('<g clip-path="url(#%s)">%s</g>' % (cid, "".join(note)))
    o.append('<path d="%s" stroke="%s" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" '
             'pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0">%s</path>' % (
                 arrow, t["fg2"], smil("stroke-dashoffset", [(0, 1), (3.6, 1), (4.2, 0, "out")], 1, once=True)))
    o.append('<path d="%s" stroke="%s" stroke-width="1.2" stroke-linecap="round" opacity="1">%s</path>' % (
        head_, t["fg2"], smil("opacity", [(0, 0), (4.1, 0), (4.25, 1)], 1, once=True)))

    # facts
    top = max(bio_bottom, my + mh) + 40
    o.append('<rect x="0" y="%s" width="%d" height="1" fill="%s"/>' % (fmt(top), W, t["line"]))
    gap = 28
    cw = (W - gap * 3) / 4
    low = top
    for i, (label, value) in enumerate(FACTS):
        x = i * (cw + gap)
        s, _ = doc.text(ui_m, label, x, top + 30, 12.5, t["fg3"])
        o.append(s)
        yy = top + 54
        for ln in wrap(ui_m, value, 15, cw):
            s, _ = doc.text(ui_m, ln, x, yy, 15, t["fg"])
            o.append(s)
            yy += 22
        low = max(low, yy - 22)
    doc.h = math.ceil(low + 14)
    doc.add(*o)
    return doc
