"""Type styles. GitHub's own families: Hubot Sans (display), Mona Sans (text), Monaspace (code, handwriting)."""
from lib import Style

_DEF = {
    "name": ("hubot", 800, 125),    # the name
    "head": ("hubot", 700, 112),    # section headings
    "chap": ("hubot", 700, 100),
    "logo": ("hubot", 800, 112),
    "count": ("mona", 800, 110),   # Hubot's zero has an inner bar that reads as a theta
    "key": ("mona", 600, 100),
    "lead": ("mona", 500, 100),
    "ui": ("mona", 400, 100),
    "ui_m": ("mona", 500, 100),
    "ui_s": ("mona", 600, 100),
    "ui_b": ("mona", 700, 100),
    "body": ("mona", 400, 100),
    "code": ("neon", 400, None),
    "code_b": ("neon", 600, None),
    "hand": ("radon", 400, None),
}
_cache = {}


def st(name):
    if name not in _cache:
        fam, wg, wd = _DEF[name]
        _cache[name] = Style(fam, wg, wd)
    return _cache[name]
