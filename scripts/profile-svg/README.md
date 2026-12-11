# Profile SVGs

Generates every image in `/assets` (dark) and `/assets/light` (light) used by the profile README.

The SVGs are built for GitHub, which shows them through `<img>`: no scripts, no web fonts, no external files.
So all text is converted to vector outlines (Hubot Sans, Mona Sans and Monaspace, GitHub's own open-source
typefaces) and all motion is SMIL animation. The README width on github.com is 846 px, which is the width of
every section.

## Rebuild

```sh
npm install                      # fonts and the world map, into ./node_modules
pip install -r requirements.txt  # tested with Python 3.13
python build.py                  # every section
python build.py hero about       # or only some
```

## Where things are

| File | Section |
| --- | --- |
| `hero.py` | the name and the 20 s film (Idea, Prompt, Build, Ship) |
| `about.py` | facts and the spinning globe that stops on Brazil |
| `keys.py` | What I build (the keyboard that types prompts) |
| `connect.py` | Get in touch and the three link buttons |
| `footer.py` | footer |
| `theme.py` | colours for the dark and light themes |
| `styles.py` | type styles |
| `lib.py`, `parts.py` | text to outlines, SVG and animation helpers |
