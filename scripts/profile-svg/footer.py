"""Footer: a thread from teal to orange (from what gets built to what goes live), the motto and the signature."""
from lib import Doc, W, fmt, smil, fade
from styles import st


def build_footer(t):
    doc = Doc(W, 104, "Always learning. Always shipping.",
              "Victor Rodrigues Herculini, São Carlos, Brazil, 2026")
    doc.defs_add(
        '<linearGradient id="thread" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/></linearGradient>' % (t["teal"], t["orange"]),
        '<linearGradient id="spark" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
        '<stop offset=".8" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>' % (
            t["fg"], t["fg"], t["fg"]))
    o = ['<rect x="0" y="14" width="%d" height="1.5" fill="url(#thread)" opacity=".6"/>' % W]
    # a short light travels the thread, from built to live
    TP = 7.0
    o.append('<rect y="13.5" width="120" height="2.5" fill="url(#spark)" x="-120" opacity="0">%s%s</rect>' % (
        smil("x", [(0, -120), (.5, -120), (3.4, W, "io")], TP),
        fade([(0, 0), (.5, 0), (.9, .9), (3.0, .9), (3.4, 0)], TP)))
    s, _ = doc.text(st("head"), "Always learning. Always shipping.", 0, 62, 22, t["fg"])
    o.append(s)
    s, _ = doc.text(st("ui"), "Victor Rodrigues Herculini, São Carlos, Brazil, 2026", 0, 90, 13.5, t["fg3"])
    o.append(s)
    doc.add(*o)
    return doc
