"""Pieces shared by the section SVGs: headings and keycaps."""
from lib import fmt, rr
from styles import st

HEAD_SIZE = 30
HEAD_BASE = 52   # baseline of a section heading; leaves room above for the gap between sections


def heading(doc, t, text, y=HEAD_BASE):
    s, w = doc.text(st("head"), text, 0, y, HEAD_SIZE, t["fg"])
    return s, w


def key_defs(doc, t):
    """Keycap gradients, added once per document."""
    if getattr(doc, "_keydefs", False):
        return
    doc._keydefs = True
    doc.defs_add(
        '<linearGradient id="kf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/></linearGradient>' % (t["key_top"], t["key_top2"]))


def keycap(doc, t, x, y, w, h, depth=6, r=9):
    """Returns (base, face): the key's side and shadow, and its top face (drawn above, so it can move)."""
    key_defs(doc, t)
    base = (rr(x + 1.5, y + depth + 2.5, w - 3, h, r, fill=t["shadow"], fill_opacity=t["shadow_op"] * .5)
            + rr(x, y + depth, w, h, r, fill=t["key_side"]))
    face = (rr(x, y, w, h, r, fill="url(#kf)", stroke=t["key_edge"])
            + '<path d="M%s %sH%s" stroke="#ffffff" stroke-opacity="%s" stroke-linecap="round"/>' % (
                fmt(x + r), fmt(y + 1), fmt(x + w - r), ".07" if t["name"] == "dark" else ".9"))
    return base, face
