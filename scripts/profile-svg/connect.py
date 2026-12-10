"""Get in touch: a heading, then one keycap per link (each its own SVG, so each can be a link)."""
from lib import Doc, W, fmt
from styles import st
from parts import heading, keycap

LINKS = {
    "linkedin": ("LinkedIn", "in/victor-herculini",
                 '<path d="M7 10v7.5M7 6.6v.1M11 17.5V10M11 13.2c0-2 1.3-3.4 3.2-3.4 1.9 0 3 1.4 3 3.5v4.2"/>'),
    "email": ("Email", "vrherculini@gmail.com",
              '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="M3.6 7.2l8.4 6 8.4-6"/>'),
    "instagram": ("Instagram", "@victorherculini",
                  '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.1 6.9v.1"/>'),
}
BW, BH, DEPTH = 268, 56, 6


def build_connect(t):
    doc = Doc(W, 100, "Get in touch", "Have something to build or sell? Let's talk.")
    s, _ = heading(doc, t, "Get in touch")
    s2, _ = doc.text(st("body"), "Have something to build or sell? Let’s talk.", 0, 86, 17, t["fg2"])
    doc.add(s, s2)
    return doc


def _button(t, which):
    label, handle, icon = LINKS[which]
    doc = Doc(BW + 2, BH + DEPTH + 5, "%s: %s" % (label, handle))
    x, y = 1, 1
    base, face = keycap(doc, t, x, y, BW, BH, DEPTH, r=11)
    o = [base, face]
    o.append('<rect x="%s" y="%s" width="34" height="34" rx="9" fill="%s"/>' % (fmt(x + 12), fmt(y + 11), t["line2"]))
    o.append('<g transform="translate(%s %s) scale(.85)" stroke="%s" stroke-width="1.9" stroke-linecap="round" '
             'stroke-linejoin="round">%s</g>' % (fmt(x + 18.8), fmt(y + 17.8), t["fg"], icon))
    s, _ = doc.text(st("ui_s"), label, x + 58, y + 25, 15, t["fg"])
    o.append(s)
    s, _ = doc.text(st("ui"), handle, x + 58, y + 43, 12.5, t["fg2"])
    o.append(s)
    doc.add(*o)
    return doc


def build_connect_linkedin(t):
    return _button(t, "linkedin")


def build_connect_email(t):
    return _button(t, "email")


def build_connect_instagram(t):
    return _button(t, "instagram")
