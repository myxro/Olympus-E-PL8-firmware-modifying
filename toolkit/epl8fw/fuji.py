"""Data tables of the Fuji-simulation project (all indices verified on the stock 1.1.0 firmware).

Slot order agreed with the user (2026-11-19): ART1 PROVIA ... ART14 SEPIA.  The E-PL8 has 14 art filters.
"""

# (stock filter, plain-name string index, all string indices carrying that name, new Fuji name)
LOOKS = [
    ("Pop Art",          67,   [67, 597, 1436, 1468, 1469],              "PROVIA"),
    ("Soft Focus",       68,   [68, 598],                                "VELVIA"),
    ("Pale&Light Color", 66,   [66, 599, 1482, 1483],                    "ASTIA"),
    ("Light Tone",       65,   [65, 600, 1437],                          "REALA ACE"),
    ("Grainy Film",      64,   [64, 601, 1187, 1484, 1485],              "PRO Neg. Hi"),
    ("Pin Hole",         69,   [69, 602, 1225, 1438, 2111, 2112, 2113],  "PRO Neg. Std"),
    ("Diorama",          61,   [61, 603, 1238, 2114, 2115],              "CLASSIC CHROME"),
    ("Cross Process",    60,   [60, 582, 1439, 2116, 2117],              "CLASSIC Neg."),
    ("Gentle Sepia",     63,   [63, 650],                                "NOSTALGIC Neg."),
    ("Dramatic Tone",    62,   [62, 583, 1261, 2120, 2121],              "ETERNA"),
    ("Key Line",         1584, [1584, 1585, 2122, 2123],                 "ETERNA BLEACH"),
    ("Watercolor",       1849, [1849, 1850, 2124, 2125],                 "ACROS"),
    ("Vintage",          1161, [1161, 1163, 2126, 2127, 2128],           "MONOCHROME"),
    ("Partial Color",    1162, [1162, 1164, 2133, 2134, 2135],           "SEPIA"),
]
# strings deliberately NOT renamed: 764 / 2136 "Soft Focus Effect", 765 / 2137 "Pin Hole Effect"

SHORT_NAMES = ["PROVIA", "VELVIA", "ASTIA", "REALA", "PRO Hi", "PRO Std", "C.CHROME", "C.NEG", "N.NEG",
               "ETERNA", "E.BLEACH", "ACROS", "MONO", "SEPIA"]
CODES = ["P", "V", "As", "Ra", "Nh", "Ns", "Cc", "Nc", "Nn", "E", "Eb", "A", "B", "Se"]   # canister letters

# "ARTn" label strings (identical text in all 34 languages): index for ART1..ART14
LABELS_A = [341, 342, 343, 344, 345, 346, 347, 348, 352, 353, 1836, 2093, 1250, 1251]
LABELS_B = [1781, 1782, 1783, 1784, 1785, 1786, 1787, 1788, 1808, 1809]     # ART1..ART10 only

# ART bitmap families: ART n (1..14) -> bitmap id
ART_BITMAPS = {
    "F0_badge_54x54_dial":      [1188, 1189, 1190, 1191, 1192, 1193, 1194, 1195, 1187, 1301, 2323, 1732, 601, 602],  # ART BKT 2324
    "F1_strip_44x32_white":     [1507, 1508, 1509, 1510, 1511, 1512, 1513, 1514, 1515, 1516, 2581, 1598, 159, 160],
    "F2_overlay_50x38":         [568, 569, 570, 571, 572, 573, 574, 575, 576, 577, 2376, 688, 596, 597],
    "F3_glow_50x38":            [810, 811, 819, 858, 880, 906, None, 910, 970, 971, 992, 1024, 1473, 1474],      # ART7 missing
    "F4_tile_50x38":            [163, 186, 188, 190, 192, 194, 196, 198, 200, 202, 2374, 614, 599, 600],
    "SEL_selected_64x48":       [551, 552, 553, 554, 555, 556, 557, 558, 559, 560, 2373, 689, 123, 124],
    "T64_tile_64x48":           [164, 165, 187, 189, 191, 193, 195, 197, 199, 201, 2371, 623, 120, 121],         # ART BKT 2372
}
ART_SYMBOLS = [0x034, 0x036, 0x037, 0x038, 0x039, 0x03A, 0x03B, 0x03C, 0x03D, 0x035, 0x066, 0x06C, 0x07E, 0x07F]
VARIANT_SYMBOLS = {"I": 0x08E, "II": 0x08F, "III": 0x090}       # plain I / II / III glyphs (28x32)
BOXED_SYMBOLS = {"I": 0x010, "II": 0x011, "III": 0x012}         # boxed I / II / III (36x26 box in a 44x32 cell)
