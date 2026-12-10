"""Build every profile SVG (dark + light) into the repo's assets folder."""
import os
import sys

from lib import write
from theme import THEMES

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO", os.path.normpath(os.path.join(HERE, "..", "..")))

SECTIONS = {}


def register():
    import hero
    SECTIONS["hero"] = hero.build
    for mod, names in [("about", ["about"]), ("focus", ["focus"]), ("keys", ["builds"]),
                       ("connect", ["connect", "connect-linkedin", "connect-email", "connect-instagram"]),
                       ("footer", ["footer"])]:
        try:
            m = __import__(mod)
        except ImportError:
            continue
        for n in names:
            SECTIONS[n] = getattr(m, "build_" + n.replace("-", "_"))


def main(only=None):
    register()
    for name, fn in SECTIONS.items():
        if only and name not in only:
            continue
        for tname, theme in THEMES.items():
            sub = "assets" if tname == "dark" else os.path.join("assets", "light")
            path = os.path.join(REPO, sub, name + ".svg")
            size = write(path, fn(theme))
            print("%-28s %-6s %7.1f KB" % (name, tname, size / 1024))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
