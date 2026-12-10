"""Shared helpers: fonts -> SVG glyph outlines, SVG document builder, SMIL timelines.

Text is converted to vector outlines so the profile renders identically on every OS and
never depends on fonts being installed (SVGs shown through <img> cannot load web fonts).
"""
import io
import math
import os
from xml.sax.saxutils import escape

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
# fonts and map data come from npm packages (see package.json)
NODE_MODULES = os.environ.get("NODE_MODULES", os.path.join(HERE, "node_modules"))

FILES = {
    "mona": "@fontsource-variable/mona-sans/files/mona-sans-latin-standard-normal.woff2",
    "hubot": "@fontsource-variable/hubot-sans/files/hubot-sans-latin-standard-normal.woff2",
    "neon": "@fontsource/monaspace-neon/files/monaspace-neon-latin-{w}-normal.woff2",
    "radon": "@fontsource/monaspace-radon/files/monaspace-radon-latin-{w}-normal.woff2",
}

W = 846  # GitHub renders profile README images at 846 px wide (measured)


def fmt(v):
    """Compact number formatting for SVG attributes."""
    if isinstance(v, str):
        return v
    r = round(v, 2)
    if r == int(r):
        return str(int(r))
    return ("%.2f" % r).rstrip("0").rstrip(".")


_sfnt_cache = {}


def _sfnt(path):
    if path not in _sfnt_cache:
        f = TTFont(path)
        f.flavor = None
        b = io.BytesIO()
        f.save(b)
        _sfnt_cache[path] = b.getvalue()
    return _sfnt_cache[path]


class Style:
    """One font at one set of variation coordinates."""

    def __init__(self, family, wght=400, wdth=None):
        if family in ("neon", "radon"):
            path = os.path.join(NODE_MODULES, FILES[family].format(w=wght))
        else:
            path = os.path.join(NODE_MODULES, FILES[family])
        self.face = hb.Face(hb.Blob(_sfnt(path)))
        self.font = hb.Font(self.face)
        self.upm = self.face.upem
        if family in ("mona", "hubot"):
            var = {"wght": wght}
            if wdth is not None:
                var["wdth"] = wdth
            self.font.set_variations(var)
        self.key = "%s%s%s" % (family[0], wght, "" if wdth is None else "w%s" % wdth)
        self.short = self.key + "_"   # glyph ids: stable whatever order sections are built in
        self._paths = {}
        self.family = family

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": False})
        return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def path(self, gid):
        if gid not in self._paths:
            sp = SVGPathPen(None, ntos=lambda v: str(int(round(v))))
            self.font.draw_glyph_with_pen(gid, TransformPen(sp, (1, 0, 0, -1, 0, 0)))
            self._paths[gid] = sp.getCommands()
        return self._paths[gid]

    def width(self, text, size, track=0.0):
        g = self.shape(text)
        adv = sum(a for _, a, _, _ in g)
        return adv * size / self.upm + track * max(len(g) - 1, 0)

    def metrics(self, size):
        """cap height, x height, ascender, descender in px for this size."""
        ext = self.font.get_font_extents("ltr")
        f = size / self.upm

        def h(ch):
            gid = self.font.get_nominal_glyph(ord(ch))
            e = self.font.get_glyph_extents(gid)
            return e.y_bearing * f

        return {"cap": h("H"), "x": h("x"), "asc": ext.ascender * f, "desc": -ext.descender * f}

    def glyph_runs(self, text, size, track=0.0):
        """[(char_index, gid, x_px)] plus total width."""
        g = self.shape(text)
        f = size / self.upm
        out, x = [], 0.0
        for i, (gid, adv, xo, yo) in enumerate(g):
            out.append((i, gid, x + xo * f))
            x += adv * f + track
        return out, x - (track if g else 0)


class Doc:
    """A standalone SVG document with a per-file glyph atlas."""

    def __init__(self, w, h, title, desc=None):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.defs = []
        self.body = []
        self._glyph_ids = {}
        self._atlas = []
        self._uid = 0

    def uid(self, p="u"):
        self._uid += 1
        return "%s%d" % (p, self._uid)

    def add(self, *parts):
        self.body.extend(parts)

    def defs_add(self, *parts):
        self.defs.extend(parts)

    def glyph(self, style, gid):
        k = (style.short, gid)
        if k not in self._glyph_ids:
            d = style.path(gid)
            if not d:
                self._glyph_ids[k] = None
            else:
                gidn = "%s%d" % (style.short, gid)
                self._glyph_ids[k] = gidn
                self._atlas.append('<path id="%s" d="%s"/>' % (gidn, d))
        return self._glyph_ids[k]

    def text(self, style, s, x, y, size, fill=None, track=0.0, anchor="start",
             attrs="", per_glyph=None):
        """Render text as <use> glyph references. Returns (svg, width).

        per_glyph(i, char, gx) may return extra attributes for each glyph's <use>.
        """
        runs, width = style.glyph_runs(s, size, track)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        sc = size / style.upm
        parts = []
        for i, gid, gx in runs:
            gname = self.glyph(style, gid)
            if not gname:
                continue
            extra = per_glyph(i, s[i] if i < len(s) else "", gx) if per_glyph else ""
            parts.append('<use href="#%s" x="%s"%s/>' % (gname, fmt(gx / sc), extra or ""))
        fill_attr = ' fill="%s"' % fill if fill else ""
        svg = '<g transform="translate(%s %s) scale(%s)"%s%s>%s</g>' % (
            fmt(x), fmt(y), repr(round(sc, 6)), fill_attr, (" " + attrs) if attrs else "",
            "".join(parts))
        return svg, width

    def glyph_paths(self, style, s, x, y, size, track=0.0, anchor="start"):
        """Explicit per-glyph paths (for stroke animations). Returns [(char, d, tx, width_px)], total width."""
        runs, width = style.glyph_runs(s, size, track)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        out = []
        sc = size / style.upm
        for i, gid, gx in runs:
            d = style.path(gid)
            if d:
                out.append((s[i], d, x + gx, sc))
        return out, width

    def render(self):
        atlas = "".join(self._atlas)
        desc = "<desc>%s</desc>" % escape(self.desc) if self.desc else ""
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" '
            'role="img" aria-label="%s" fill="none">'
            "<title>%s</title>%s<defs>%s%s</defs>%s</svg>\n"
        ) % (fmt(self.w), fmt(self.h), fmt(self.w), fmt(self.h), escape(self.title, {'"': "&quot;"}),
             escape(self.title), desc, atlas, "".join(self.defs), "".join(self.body))


# ---------------------------------------------------------------- SMIL timelines

EASES = {
    "io": ".45 0 .25 1",      # smooth in-out
    "out": ".16 1 .3 1",      # expo-ish out
    "in": ".7 0 .84 0",
    "lin": "0 0 1 1",
    "soft": ".4 0 .6 1",
    "back": ".34 1.45 .64 1",  # slight overshoot
}


def smil(attr, keys, T, ease="io", tag="animate", ttype=None, once=False, begin=None, additive=None):
    """keys: list of (t_seconds, value) or (t, value, ease) — ease applies to the segment ENDING at t.

    Loops forever with period T unless once=True (then plays once and freezes).
    """
    keys = [k if len(k) == 3 else (k[0], k[1], ease) for k in keys]
    keys.sort(key=lambda k: k[0])
    if keys[0][0] > 0:
        keys.insert(0, (0, keys[0][1], ease))
    if not once and keys[-1][0] < T:
        keys.append((T, keys[-1][1], ease))
    dur = T if not once else keys[-1][0]
    if dur <= 0:
        dur = 0.001
    times = [min(1.0, max(0.0, k[0] / dur)) for k in keys]
    # strictly increasing keyTimes
    for i in range(1, len(times)):
        if times[i] <= times[i - 1]:
            times[i] = times[i - 1] + 1e-5
    times[-1] = 1.0
    if times[-1] <= times[-2] if len(times) > 1 else False:
        times[-2] = times[-1] - 1e-5
    vals = ";".join(fmt(k[1]) if not isinstance(k[1], str) else k[1] for k in keys)
    kt = ";".join(("%.5f" % t).rstrip("0").rstrip(".") if t not in (0, 1) else str(int(t)) for t in times)
    splines = ";".join(EASES.get(k[2], k[2]) for k in keys[1:])
    a = ['<%s attributeName="%s"' % (tag, attr)]
    if ttype:
        a.append(' type="%s"' % ttype)
    a.append(' values="%s" keyTimes="%s" dur="%ss"' % (vals, kt, fmt(dur)))
    if len(keys) > 1:
        a.append(' calcMode="spline" keySplines="%s"' % splines)
    if begin:
        a.append(' begin="%s"' % begin)
    if additive:
        a.append(' additive="%s"' % additive)
    a.append(' fill="freeze"/>' if once else ' repeatCount="indefinite"/>')
    return "".join(a)


def steps(attr, keys, T, tag="animate"):
    """Discrete (stepped) loop: keys = [(t, value)], value holds until the next key."""
    keys = sorted(keys, key=lambda k: k[0])
    if keys[0][0] > 0:
        keys.insert(0, (0, keys[0][1]))
    times = [k[0] / T for k in keys]
    for i in range(1, len(times)):
        if times[i] <= times[i - 1]:
            times[i] = times[i - 1] + 1e-5
    vals = ";".join(fmt(k[1]) for k in keys)
    kt = ";".join(("%.5f" % t).rstrip("0").rstrip(".") if t else "0" for t in times)
    return '<%s attributeName="%s" values="%s" keyTimes="%s" dur="%ss" calcMode="discrete" repeatCount="indefinite"/>' % (
        tag, attr, vals, kt, fmt(T))


def fade(keys, T, **kw):
    return smil("opacity", keys, T, **kw)


def move(keys, T, **kw):
    """keys values are (x, y) tuples."""
    keys2 = [(k[0], "%s %s" % (fmt(k[1][0]), fmt(k[1][1]))) + tuple(k[2:]) for k in keys]
    return smil("transform", keys2, T, tag="animateTransform", ttype="translate", **kw)


def scale(keys, T, **kw):
    keys2 = [(k[0], "%s %s" % (fmt(k[1][0]), fmt(k[1][1])) if isinstance(k[1], tuple) else fmt(k[1])) + tuple(k[2:]) for k in keys]
    return smil("transform", keys2, T, tag="animateTransform", ttype="scale", **kw)


def window(t0, t1, T, fade_in=0.35, fade_out=0.35, lo=0, hi=1, ease="io"):
    """Opacity keys: hidden, fade in at t0, visible until t1, fade out."""
    k = [(0, lo)]
    if t0 > 0:
        k.append((t0, lo))
    k.append((t0 + fade_in, hi, ease))
    k.append((t1, hi))
    k.append((min(T, t1 + fade_out), lo, ease))
    return fade(k, T)


def rr(x, y, w, h, r, **attrs):
    a = "".join(' %s="%s"' % (k.replace("_", "-"), fmt(v)) for k, v in attrs.items())
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s"%s/>' % (fmt(x), fmt(y), fmt(w), fmt(h), fmt(r), a)


def wrap(style, text, size, max_w, track=0.0):
    words = text.split(" ")
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if style.width(t, size, track) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def write(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc.render())
    return os.path.getsize(path)
