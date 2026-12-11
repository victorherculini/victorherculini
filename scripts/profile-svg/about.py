"""About: three facts, and a dotted globe that spins, stops on Brazil and pins São Carlos.

The globe is an orthographic projection turning about the vertical axis. Every meridian is one group of
dots drawn at the limb; scaling the group horizontally by sin(longitude - facing longitude) puts each dot
where the turn takes it, so one animated transform per meridian moves the whole world. The dots are
round line caps with a non-scaling stroke, so they stay round while their meridian is squeezed.
"""
import functools
import json
import math
import os
from bisect import bisect

from lib import Doc, W, NODE_MODULES, fmt, smil, fade, wrap
from styles import st
from parts import heading

ATLAS = os.path.join(NODE_MODULES, "world-atlas")
SAO_CARLOS = (-47.8908, -22.0175)

FACTS = [("Based in", "São Carlos, SP, Brazil"),
         ("Studying", "Systems Analysis and Development at IFSP Araraquara"),
         ("Mindset", "AI-native. Outcome first.")]

NOTE = ["Brazil's tech capital,", "by federal law"]     # Lei 12.504/2011

R = 160                       # globe radius
CX, CY = W - R - 10, 22 + R   # globe centre
STEP = 3.6                    # degrees between dots, along and across meridians
FACE = -50.0                  # longitude facing the viewer while the globe rests on Brazil
SPEED = 40.0                  # degrees per second at full spin
EASE = 1.8                    # seconds to slow down, and to speed up again
HOLD = 5.5                    # seconds resting on Brazil
LAND = 2.5                    # the first stop, seconds after the image loads
LOOP = 360 / SPEED + EASE + HOLD
DT = 0.3                      # sampling step of the spin
BACK = .16                    # opacity of the dots on the far side


# ------------------------------------------------------------------ map data

def _rings(name, obj, pick=None):
    with open(os.path.join(ATLAS, name), encoding="utf-8") as f:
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
    rings = []
    for g in d["objects"][obj]["geometries"]:
        if pick and g.get("id") != pick:
            continue
        for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            for ring in poly:
                pts = []
                for a in ring:
                    seg = arcs[a] if a >= 0 else arcs[~a][::-1]
                    pts.extend(seg if not pts else seg[1:])
                rings.append(_unwrap(pts))
    return rings


def _unwrap(ring):
    """The rings are spherical: some cross the antimeridian (Fiji, Chukotka) and one goes round the
    South Pole (Antarctica). Make longitudes continuous, and close a ring that goes all the way round
    along the pole it encircles, so a flat inside test works."""
    out = [ring[0]]
    for x, y in ring[1:]:
        out.append((x + 360 * round((out[-1][0] - x) / 360), y))
    if abs(out[-1][0] - out[0][0]) > 180:
        pole = -90 if sum(y for _, y in out) < 0 else 90
        out += [(out[-1][0], pole), (out[0][0], pole)]
    return out + [out[0]]


def _crossings(rings, lat):
    """Longitudes where the parallel `lat` crosses the rings, sorted (inside = odd count to the left)."""
    xs = []
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
            if (y1 <= lat < y2) or (y2 <= lat < y1):
                xs.append(x1 + (lat - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return xs


def _inside(xs, lon):
    """Unwrapped rings can reach past ±180, so test the longitude one turn either side too."""
    return any(bisect(xs, lon + turn) % 2 for turn in (-360, 0, 360))


@functools.lru_cache(None)
def meridians():
    """[(longitude, land latitudes, Brazil latitudes)] on an even grid, thinned towards the poles."""
    land = _rings("land-110m.json", "land")
    brazil = _rings("countries-110m.json", "countries", "076")
    lats = [-90 + STEP / 2 + j * STEP for j in range(round(180 / STEP))]
    rows = [(lat, _crossings(land, lat), _crossings(brazil, lat)) for lat in lats]
    out = []
    for k in range(round(360 / STEP)):
        lon = -180 + STEP / 2 + k * STEP
        on_land, in_brazil = [], []
        for lat, lx, bx in rows:
            if k % max(1, round(1 / math.cos(math.radians(lat)))) or not _inside(lx, lon):
                continue
            (in_brazil if _inside(bx, lon) else on_land).append(lat)
        if on_land or in_brazil:
            out.append((lon, on_land, in_brazil))
    return out


# ------------------------------------------------------------------ the spin

def facing(t):
    """Longitude facing the viewer at loop time t. The globe turns eastward, so it decreases."""
    a = SPEED * EASE / 2              # degrees turned while slowing down (or speeding up)
    rest = LAND + HOLD
    if t < LAND - EASE:
        return FACE + a + SPEED * (LAND - EASE - t)
    if t < LAND:
        return FACE + SPEED * (LAND - t) ** 2 / (2 * EASE)
    if t < rest:
        return FACE
    if t < rest + EASE:
        return FACE - SPEED * (t - rest) ** 2 / (2 * EASE)
    return FACE - a - SPEED * (t - rest - EASE)


def num(v):
    """Two decimals, no leading zero."""
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return s.replace("0.", ".", 1) if s.startswith(("0.", "-0.")) else s


def squeeze(v):
    """Horizontal scale of a meridian; never exactly 0, so the transform stays invertible."""
    if round(v, 2) == 0:
        v = .01 if v >= 0 else -.01
    return num(v) + " 1"


def light(z):
    """Opacity from the depth of a meridian: full in front, faint behind, a short blend at the limb."""
    f = min(1, max(0, (z + .1) / .2))
    return num(BACK + (1 - BACK) * f * f * (3 - 2 * f))


def globe(t):
    n = round(LOOP / DT)
    turn = [facing(i * LOOP / n) for i in range(n + 1)]
    dur = fmt(LOOP)
    groups = []
    for lon, on_land, in_brazil in meridians():
        rad = [math.radians(lon - f) for f in turn]
        rest = math.radians(lon - FACE)
        paths = ""
        for lats, color in ((on_land, t["dot"]), (in_brazil, t["teal"])):
            if lats:
                d = "".join("M%s %sh.01" % (fmt(round(R * math.cos(math.radians(a)), 1)), fmt(round(-R * math.sin(math.radians(a)), 1)))
                            for a in lats)
                paths += '<path stroke="%s" d="%s"/>' % (color, d)
        groups.append(
            '<g transform="scale(%s)" opacity="%s">'
            '<animateTransform attributeName="transform" type="scale" values="%s" dur="%ss" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="%s" dur="%ss" repeatCount="indefinite"/>%s</g>' % (
                squeeze(math.sin(rest)), light(math.cos(rest)),
                ";".join(squeeze(math.sin(r)) for r in rad), dur,
                ";".join(light(math.cos(r)) for r in rad), dur, paths))
    return "".join(groups)


# ------------------------------------------------------------------ section

def build_about(t):
    ui_m, lead, hand = st("ui_m"), st("lead"), st("hand")
    doc = Doc(W, 10, "About Victor Herculini",
              "Based in São Carlos, SP, Brazil. Studying Systems Analysis and Development at IFSP Araraquara. "
              "Mindset: AI-native, outcome first.")
    o = []
    s, _ = heading(doc, t, "About")
    o.append(s)

    # facts
    y = 106
    for label, value in FACTS:
        s, _ = doc.text(ui_m, label, 0, y, 13, t["fg3"])
        o.append(s)
        y += 27
        for ln in wrap(lead, value, 20, 360):
            s, _ = doc.text(lead, ln, 0, y, 20, t["fg"])
            o.append(s)
            y += 26
        y += 24

    # globe: glow, sea, dots, shading towards the limb, rim
    doc.defs_add(
        # a non-scaling stroke keeps its screen size when the image is shown smaller (on a phone),
        # so its width is a share of the image's own width instead: .39vw is 3.3 px at 846 px
        '<style>.gl path{stroke-width:.39vw;stroke-linecap:round;vector-effect:non-scaling-stroke}</style>',
        '<radialGradient id="sea" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>' % (
            t["sea"], t["sea2"]),
        '<radialGradient id="limb"><stop offset=".66" stop-color="%s" stop-opacity="0"/><stop offset="1" stop-color="%s" stop-opacity=".6"/></radialGradient>' % (
            t["page"], t["page"]),
        '<filter id="halo" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>')
    o.append('<g transform="translate(%s %s)">' % (fmt(CX), fmt(CY))
             + '<circle r="%s" stroke="%s" stroke-width="3" opacity=".3" filter="url(#halo)"/>' % (R, t["teal"])
             + '<circle r="%s" fill="url(#sea)"/>' % R
             + '<g class="gl">%s</g>' % globe(t)
             + '<circle r="%s" fill="url(#limb)"/>' % R
             + '<circle r="%s" stroke="%s"/>' % (fmt(R + .5), t["line"])
             + "</g>")

    # São Carlos, pinned while the globe rests on Brazil
    lon, lat = SAO_CARLOS
    px = CX + R * math.cos(math.radians(lat)) * math.sin(math.radians(lon - FACE))
    py = CY - R * math.sin(math.radians(lat))
    rest = LAND + HOLD
    shown = [(0, 0), (LAND - .05, 0), (LAND + .25, 1, "out"), (rest - .35, 1), (rest - .05, 0, "io")]
    ripples = "".join(
        '<circle cx="%s" cy="%s" r="6" stroke="%s" stroke-width="1.4" opacity="0">%s%s</circle>' % (
            fmt(px), fmt(py), t["orange"],
            smil("r", [(0, 6), (t0, 6), (t0 + 1.3, 24, "out"), (LOOP, 24)], LOOP),
            fade([(0, 0), (t0, 0), (t0 + .05, .8, "lin"), (t0 + 1.3, 0, "out")], LOOP))
        for t0 in (LAND + .3, LAND + 1.8, LAND + 3.3))
    drop = smil("transform", [(0, "0 -16"), (LAND - .05, "0 -16"), (LAND + .35, "0 0", "back"), (LOOP, "0 0")],
                LOOP, tag="animateTransform", ttype="translate")
    o.append(ripples + '<g opacity="1">%s<g>%s<circle cx="%s" cy="%s" r="5.5" fill="%s" stroke="%s" stroke-width="2.5"/></g></g>' % (
        fade(shown, LOOP), drop, fmt(px), fmt(py), t["orange"], t["page"]))

    # the handwritten note below the globe's left side, with an arrow to the pin
    nw = max(hand.width(ln, 14) for ln in NOTE)
    nx, ny = CX - R - nw + 51, CY + R - 36
    note = []
    for i, ln in enumerate(NOTE):
        s, _ = doc.text(hand, ln, nx, ny + i * 20, 14, t["fg2"])
        note.append(s)
    cid = doc.uid("nt")
    doc.defs_add('<clipPath id="%s"><rect x="%s" y="%s" height="48" width="%s">%s</rect></clipPath>' % (
        cid, fmt(nx - 2), fmt(ny - 16), fmt(nw + 6),
        smil("width", [(0, 0), (LAND + .5, 0), (LAND + 1.6, nw + 6, "soft"), (LOOP, nw + 6)], LOOP)))
    ax, ay = nx + nw + 6, ny - 12
    ex, ey = px - 8, py + 6            # the arrow stops just short of the pin
    c2 = (ex - 26, ey + 24)
    arrow = "M%s %sC%s %s %s %s %s %s" % (
        fmt(ax), fmt(ay), fmt(ax + 34), fmt(ay - 4), fmt(c2[0]), fmt(c2[1]), fmt(ex), fmt(ey))
    ang = math.atan2(ey - c2[1], ex - c2[0])       # heading of the curve where it ends
    head = "".join("M%s %sl%s %s" % (fmt(ex), fmt(ey), fmt(-7 * math.cos(ang + a)), fmt(-7 * math.sin(ang + a)))
                   for a in (.5, -.5))
    o.append('<g opacity="1">%s<g clip-path="url(#%s)">%s</g>'
             '<path d="%s" stroke="%s" stroke-width="1.3" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0">%s</path>'
             '<path d="%s" stroke="%s" stroke-width="1.3" stroke-linecap="round" opacity="1">%s</path></g>' % (
                 fade([(0, 0), (LAND + .4, 0), (LAND + .5, 1, "lin"), (rest - .35, 1), (rest - .05, 0, "io")], LOOP),
                 cid, "".join(note),
                 arrow, t["fg2"], smil("stroke-dashoffset", [(0, 1), (LAND + 1.3, 1), (LAND + 1.9, 0, "out"), (LOOP, 0)], LOOP),
                 head, t["fg2"], smil("opacity", [(0, 0), (LAND + 1.85, 0), (LAND + 1.95, 1, "lin"), (LOOP, 1)], LOOP)))

    doc.h = math.ceil(max(CY + R + 10, ny + 26, y - 50 + 8))
    doc.add(*o)
    return doc
