"""What I do: two columns, Build (teal) flowing into Grow (orange)."""
from lib import Doc, W, fmt, smil, fade, wrap
from styles import st
from parts import heading

ICONS = {
    "web": '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M2.5 8.5h19M10 12l-2.2 2.2 2.2 2.2M14 12l2.2 2.2-2.2 2.2"/>',
    "mobile": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10.5 18.6h3"/>',
    "ai": '<path d="M11 4.5c.7 4.6 2.9 6.8 7.5 7.5-4.6.7-6.8 2.9-7.5 7.5-.7-4.6-2.9-6.8-7.5-7.5 4.6-.7 6.8-2.9 7.5-7.5z"/><path d="M19.5 2.5v4M17.5 4.5h4"/>',
    "store": '<path d="M4.5 8h15l-1.2 12.4a1.8 1.8 0 0 1-1.8 1.6H7.5a1.8 1.8 0 0 1-1.8-1.6z"/><path d="M8.8 10.5V7a3.2 3.2 0 0 1 6.4 0v3.5"/>',
    "ads": '<path d="M2.5 17.5l6-6 4 4 9-9"/><path d="M15 6.5h6.5V13"/>',
    "ventures": '<path d="M5 21.5v-18"/><path d="M5 4.5c2.6-1.6 5-1.6 7.2 0s4.6 1.6 7.3 0v8.6c-2.7 1.6-5.1 1.6-7.3 0s-4.6-1.6-7.2 0"/>',
}

COLUMNS = [
    ("Build", "teal", [
        ("web", "Web", "Sites, web apps and platforms, shipped fast with AI."),
        ("mobile", "Mobile", "Mobile apps crafted from the first idea to launch."),
        ("ai", "AI", "Agents, automations and workflows that do the work."),
    ]),
    ("Grow", "orange", [
        ("store", "E-commerce", "High-converting online stores, funnels and digital operations."),
        ("ads", "Paid traffic", "Data-driven ad campaigns, acquisition and scalable ROAS."),
        ("ventures", "Ventures", "Turning ideas into products with a founder’s mindset."),
    ]),
]

DESC = ("What I do. Build: web, mobile and AI. Grow: e-commerce, paid traffic and ventures. "
        + " ".join("%s: %s" % (n, d) for _, _, items in COLUMNS for _, n, d in items))


def build_focus(t):
    doc = Doc(W, 10, "What I do", DESC)
    o = []
    s, _ = heading(doc, t, "What I do")
    o.append(s)
    col_x = [0, 446]
    col_w = 400
    hy = 112
    head = st("head")
    widths = []
    for (name, color, _), x in zip(COLUMNS, col_x):
        s, w = doc.text(head, name, x, hy, 22, t[color])
        o.append(s)
        widths.append(w)

    # Build flows into Grow
    x0, x1, ly = widths[0] + 18, col_x[1] - 18, hy - 8
    doc.defs_add('<linearGradient id="flow" gradientUnits="userSpaceOnUse" x1="%s" y1="0" x2="%s" y2="0">'
                 '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (
                     fmt(x0), fmt(x1), t["teal"], t["orange"]))
    o.append('<path d="M%s %sH%s" stroke="url(#flow)" stroke-width="1.4" stroke-opacity=".55"/>' % (fmt(x0), fmt(ly), fmt(x1)))
    o.append('<path d="M%s %sl5 4.5-5 4.5" stroke="%s" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>' % (
        fmt(x1 - 5), fmt(ly - 4.5), t["orange"]))
    TP = 3.6
    pulse = '<circle cy="%s" r="3" cx="%s" fill="%s" opacity="0">%s%s%s</circle>' % (
        fmt(ly), fmt(x0), t["teal"],
        smil("cx", [(0, x0), (.3, x0), (2.5, x1 - 8, "io")], TP),
        smil("fill", [(0, t["teal"]), (.3, t["teal"]), (2.5, t["orange"], "io")], TP),
        fade([(0, 0), (.3, 0), (.7, 1, "out"), (2.2, 1), (2.6, 0, "out")], TP))
    o.append(pulse)

    # items
    title, body = st("ui_s"), st("body")
    low = 0
    for (name, color, items), x in zip(COLUMNS, col_x):
        for i, (icon, label, desc) in enumerate(items):
            top = 146 + i * 86
            o.append('<g transform="translate(%s %s)" stroke="%s" stroke-width="1.7" stroke-linecap="round" '
                     'stroke-linejoin="round">%s</g>' % (fmt(x), fmt(top - 2), t[color], ICONS[icon]))
            s, _ = doc.text(title, label, x + 38, top + 16, 17, t["fg"])
            o.append(s)
            y = top + 40
            for ln in wrap(body, desc, 14.5, col_w - 38):
                s, _ = doc.text(body, ln, x + 38, y, 14.5, t["fg2"])
                o.append(s)
                y += 21
            low = max(low, y - 21)
    doc.h = int(low + 14)
    doc.add(*o)
    return doc
