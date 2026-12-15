"""Distinct, high-contrast workspace palettes."""

# Workspace, menu, divider, editor, terminal, UI ink, terminal ink, accent.
THEMES = {
    "HB Standard": ("#F1F4F5", "#DDE7E8", "#A7BEC0", "#FFFFFF", "#E7F4EF",
                    "#19354B", "#124E46", "#155D56"),
    "Contemporary Classic": ("#E9DEC9", "#D9C9AC", "#AC9472", "#FFF9EB", "#F1E2C5",
                             "#49351F", "#533719", "#79502C"),
    "Graphite": ("#303030", "#242424", "#606060", "#202020", "#101010",
                 "#E7E7E7", "#FFC66D", "#946220"),
    "Deep Ocean": ("#102942", "#0A1C32", "#315A79", "#102238", "#07172B",
                   "#D6E9FC", "#8DE8F1", "#225F8B"),
}

SYNTAX = {
    "Contemporary Classic": dict(base=(73,53,31), command=(114,44,15), variable=(125,39,85),
                                number=(110,72,12), label=(79,63,128), comment=(53,99,53)),
    "Graphite": dict(base=(230,230,230), command=(255,197,109), variable=(240,166,201),
                     number=(224,214,157), label=(207,190,255), comment=(151,199,154)),
    "Deep Ocean": dict(base=(214,233,252), command=(111,219,244), variable=(209,176,255),
                        number=(255,204,137), label=(151,188,255), comment=(119,211,174)),
}
