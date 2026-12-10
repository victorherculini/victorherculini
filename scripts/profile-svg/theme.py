"""Design tokens.

Two accents with a job each: teal = build (software, AI), orange = grow (stores, ads, sales).
The film is a 'screen', so it keeps one dark palette in both GitHub themes.
"""

THEMES = {
    "dark": dict(
        name="dark", fg="#eef2f6", fg2="#a6b0bc", fg3="#6c7684", line="#2a313b", line2="#1c222a",
        teal="#36d1c8", orange="#ff8a3d", page="#0d1117", key_top="#1b222c", key_top2="#151b23",
        key_side="#0a0e13", key_edge="#2c3541", key_txt="#dfe5ec", shadow="#000000", shadow_op=0.55,
        deck="#10151c", deck_line="#1f2630",
    ),
    "light": dict(
        name="light", fg="#0d131a", fg2="#4a5563", fg3="#8a94a1", line="#d3d9e0", line2="#e7ebef",
        teal="#0b968f", orange="#e2580e", page="#ffffff", key_top="#ffffff", key_top2="#f3f5f8",
        key_side="#c9d0d8", key_edge="#d5dbe2", key_txt="#1a2330", shadow="#1b2733", shadow_op=0.10,
        deck="#eef1f5", deck_line="#dfe4ea",
    ),
}

FILM = dict(
    bg="#0a0e15", bg2="#0d121a", panel="#10161f", panel2="#141b26", line="#1d2532", line2="#283243",
    grid="#18202c", fg="#e9eef4", fg2="#9aa5b4", fg3="#5d6979", teal="#36d1c8", orange="#ff8a3d",
    teal_bg="#0f2a2b", orange_bg="#33200f",
    # syntax
    kw="#36d1c8", s="#f7b37a", tag="#82a8ff", attr="#a9b4c2", punc="#5d6979", ident="#e9eef4",
    # the fictional coffee store shown in the preview
    cream="#f4ede4", card="#fbf8f4", card_line="#e4dacd", espresso="#2a1b12", espresso2="#3c271a",
    kraft="#b9875a", kraft2="#9d6f45", muted="#8a7766",
)
