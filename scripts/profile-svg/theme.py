"""Design tokens.

Two accents with a job each: teal = the work (code, AI, what gets built), orange = live (launches, what runs now).
The film is a 'screen', so it keeps one dark palette in both GitHub themes.
"""

THEMES = {
    "dark": dict(
        name="dark", fg="#eef2f6", fg2="#a6b0bc", fg3="#6c7684", line="#2a313b", line2="#1c222a",
        teal="#36d1c8", orange="#ff8a3d", page="#0d1117", key_top="#1b222c", key_top2="#151b23",
        key_side="#0a0e13", key_edge="#2c3541", key_txt="#dfe5ec", shadow="#000000", shadow_op=0.55,
        deck="#10151c", deck_line="#1f2630", dot="#7d8a99", sea="#141d28", sea2="#0d1219",
    ),
    "light": dict(
        name="light", fg="#0d131a", fg2="#4a5563", fg3="#8a94a1", line="#d3d9e0", line2="#e7ebef",
        teal="#0b968f", orange="#e2580e", page="#ffffff", key_top="#ffffff", key_top2="#f3f5f8",
        key_side="#c9d0d8", key_edge="#d5dbe2", key_txt="#1a2330", shadow="#1b2733", shadow_op=0.10,
        deck="#eef1f5", deck_line="#dfe4ea", dot="#9ba6b3", sea="#f8fafc", sea2="#e6ebf0",
    ),
}

FILM = dict(
    bg="#0a0e15", bg2="#0d121a", panel="#10161f", panel2="#141b26", line="#1d2532", line2="#283243",
    grid="#18202c", fg="#e9eef4", fg2="#9aa5b4", fg3="#5d6979", teal="#36d1c8", orange="#ff8a3d",
    teal_bg="#0f2a2b", orange_bg="#33200f",
    # syntax
    kw="#36d1c8", s="#f7b37a", tag="#82a8ff", attr="#a9b4c2", punc="#5d6979", ident="#e9eef4",
    # "ponto", the made-up bus map built in the film
    card="#ffffff", card_line="#e3e7eb", ink="#15212c", muted="#6d7986", route="#13a89e",
    map_land="#eceee9", map_road="#ffffff", map_avenue="#fbe4ad", map_park="#d2e7c6", map_water="#c7e0ee",
)
