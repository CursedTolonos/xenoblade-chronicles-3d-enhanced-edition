"""The look of the menus: Monado blue with gold frames. Works on the game's own files: metal parts turn gold, buttons and bars blue,
cursors gold, windows get a dark edge with a fine gold line, and the backgrounds are blue with the pattern of their area in gold."""
import colorsys, struct
from array import array
from pictures import name_id
METAL = ("mf00_reg00_win01", "mf00_reg00_win02", "mf00_reg00_win03", "mf00_reg00_title", "mf00_reg00_wintit", "mf00_reg00_scr", "mf00_reg00_chslbs", "mf00_common00_helpmes", "mf02_box00_bis",
         "mf03_map01_bs00", "mf10_cry00_gage00", "mf15_arts20_frm", "mf20_skl00_facebs", "mf20_skl00_plbs", "mf30_map00_bs02", "mf55_sys01_bis", "mf55_sys01_icbs", "mf70_11clock_fr", "mf71_battle70_party0", "mf85_opt00_bs01", "mf85_opt00_bs04")
CURSOR = ("mf00_cursor", "mf00_reg00_curs", "mf00_reg00_btnref", "mf00_com00_arw01", "mf00_com00_arw02", "mf02_box00_arw", "mf03_map01_flrcrs", "mf03_map01_lndcrs", "mf20_skl00_curs", "mf40_kiz_crs", "mf95_sys10_curs")
BUTTON = ("mf00_reg00_btn", "mf00_reg00_sbj", "mf00_reg00_pl0", "mf00_reg00_map", "mf00_reg00_qt", "mf00_common00_mainmenu", "mf00_common00_submenu", "mf00_reg20_cat", "mf00_reg20_base18", "mf00_reg25_mem", "mf02_box00_base", "mf02_tab", "mf15_arts30",
          "mf20_skl00_infpl", "mf30_qst", "mf35_rv00_win", "mf40_kiz_infpl")
LINES = ("mf00_com00_line", "mf00_com00_plan", "mf10_cry00_deco00")
TRIM = ("mf02_pt00", "mf71_battle60_pcinfo0")                                      # behind the level of the party: dark blue, only the edge is gold
MEANING = ("common", "kizunagram", "mcdata", "mmclock", "scrollbar", "skiptimer")      # here the plain bars and lines say something with their colour
PAPER, PAPER_DARK, EDGE, LINE, GOLD = (236, 242, 250), (12, 22, 50), (22, 44, 88), (214, 168, 88), (214, 164, 84)
GROUND = (6, 13, 34), (46, 84, 138); BOX = (22, 46, 92), (168, 202, 244); INK = {(72, 58, 33): (30, 40, 74), (42, 34, 24): (16, 24, 48)}
def kind(texture): return next((k for k, names in (("cursor", CURSOR), ("metal", METAL), ("button", BUTTON), ("trim", TRIM)) if texture.startswith(names)), None)
def colour(h, s, v): return tuple(round(255*c) for c in colorsys.hsv_to_rgb(h/360, max(0, min(1, s)), max(0, min(1, v))))
def tone(c, k):
    c = tuple(max(0, min(255, x)) for x in c); h, s, v = colorsys.rgb_to_hsv(*(x/255 for x in c)); h *= 360; warm = (h < 75 or h > 330) and s >= .04 and (s < .8 or v < .4); green = 75 <= h < 165 and s > .15; teal = 165 <= h < 215 and s > .12
    if k == "trim": return colour(218, .72, v*1.15) if v < .36 else colour(40, .55, v*1.45)
    if k == "metal":
        if v > .72 and s < .15: return colour(212, .05, v*1.06)                                  # the surface that is written on
        if warm or s < .04: return colour(38, .62 if v > .25 else .7, v*1.5+.04) if v > .16 else colour(220, .6, v*1.1)
    if green and (s > .4 or k == "cursor"): return colour(42, s*.85, v*1.25)
    if k == "button" and (warm or green or s < .04) and .12 < v < .85: return colour(213, .5 if v < .6 else .3, v)
    if k == "button" and warm and .08 <= s < .5 and v >= .85: return colour(212, .2, v)
    if teal: return colour(212, s*1.35+.1, v*.85)
    if warm and .12 < v < .85: return colour(213, s*.9+.3, v)
    return colour(210, .04, v) if v >= .85 and s < .08 else c
def nibbles(c): return round(c[0]/17) << 12 | round(c[1]/17) << 8 | round(c[2]/17) << 4
TONES = {}; WINDOWS = {}
def recolour(b, k):                                        # a picture with 4 bits each for red, green, blue, opacity
    t = TONES.setdefault(k, {}); a = array("H", b[256:])
    for i, v in enumerate(a):
        c = v >> 4
        if c not in t: t[c] = nibbles(tone(((c >> 8)*17, (c >> 4 & 15)*17, (c & 15)*17), k))
        a[i] = t[c] | v & 15
    return b[:256]+a.tobytes()
def window(b):                                             # a piece of a window, grey and opacity: gets its edge and line from its own shape
    if b in WINDOWS: return WINDOWS[b]
    w, h = struct.unpack_from("<HH", b, 0x84); at = lambda x, y: (h-1-y >> 3)*(w >> 3)*64+(x >> 3)*64+sum((x >> j & 1) << 2*j | (h-1-y >> j & 1) << 2*j+1 for j in range(3)); P = [[b[256+at(x, y)] for x in range(w)] for y in range(h)]
    inside = lambda x, y: (lambda v: v >> 4 > 11 and v & 15 > 7)(P[max(0, min(h-1, y))][max(0, min(w-1, x))]); out = array("H", bytes(w*h*2)); near = sorted((x*x+y*y, x, y) for x in range(-4, 5) for y in range(-4, 5) if x*x+y*y <= 17)
    for y in range(h):
        for x in range(w):
            v = P[y][x]
            if inside(x, y): d = next((q for q, i, j in near if not inside(x+i, y+j)), 99); c = EDGE if d <= 5 else LINE if d <= 17 else (255, 255, 255)
            else: c = EDGE if v >> 4 > 11 else (0, 0, 0)
            out[at(x, y)] = nibbles(c) | v & 15
    q = bytearray(b[:256]); struct.pack_into("<I", q, 0x18, 9); q[0x89] = 0x23; struct.pack_into("<I", q, 0x9C, w*h*2); WINDOWS[b] = bytes(q)+out.tobytes(); return WINDOWS[b]
def background(name, texture, dark, light):
    if name == "pic_bg" or texture.startswith("mf03_map01_bg00"): return GROUND
    if texture.startswith("mf00_com00"): return dark, light
    if name.startswith("pic_ptm00"): return (GOLD, GOLD) if dark == light else ((96, 64, 24), (224, 178, 100)) if sum(dark) < sum(light) else ((224, 178, 100), (96, 64, 24))
    if max(light)-min(light) < 8 and max(dark)-min(dark) < 8: return tuple(tuple(round(x*y/255) for x, y in zip(c, (150, 214, 255))) for c in (dark, light))
    return dark, light                                     # the small pattern keeps the colour of the area
def tints(name, texture, dark, light, arc):
    if arc.startswith("bgtex") or texture.startswith("mf03_map01_bg00"): return background(name, texture, dark, light)
    if texture.startswith(("mf00_reg00_win04", "mf00_reg00_win05", "mf00_reg00_win06")):
        c = PAPER if 500 < sum(light) < 750 else PAPER_DARK if sum(light) < 60 else light; return (c if dark == light else dark), c
    k = kind(texture)
    if texture.startswith(LINES) and (arc not in MEANING or light == (141, 138, 134)): k = "button"
    if texture.startswith("mf02_tab") and dark != light and light != (255, 255, 255) and light[0] <= light[1]: return BOX      # the item box, green before
    if arc == "mccrystalbox" and light in ((237, 205, 131), (213, 185, 120)): return dark, light                 # the crystals' box and its places stay gold, the code does the same
    if not k or k == "trim": return dark, light
    return (dark if dark in ((0, 0, 0), (255, 255, 255)) else tone(dark, k)), (light if light == (255, 255, 255) else tone(light, k))
def layout(b, arc):
    d = bytearray(b); p = 16; textures = []; of = []; u = lambda f, o: struct.unpack_from("<"+f, d, o); word = lambda o, n: bytes(d[o:o+n]).split(b"\0")[0].decode()
    while p < len(d):
        k, z = u("4sI", p)
        if k == b"1lxt": n = u("I", p+8)[0]; textures = [word(p+12+o, 64) for o in u(f"{2*n}I", p+12)[::2]]
        elif k == b"1tam":
            for o in u(f"{u('I', p+8)[0]}I", p+12):
                m = p+o; t = textures[u("H", m+64)[0]] if u("I", m+60)[0] & 3 else ""; of.append(t); c = u("8h", m+20)
                if t: a, e = tints(word(m, 20), t, c[:3], c[4:7], arc); struct.pack_into("<8h", d, m+20, *a, c[3], *e, c[7])
        elif k == b"1cip" and "txt" not in of[u("H", p+0x5C)[0]] and (kind(of[u("H", p+0x5C)[0]]) or arc not in MEANING and "dmy" not in of[u("H", p+0x5C)[0]]):
            for o in range(p+0x4C, p+0x5C, 4):             # the four corners: opacity, blue, green, red
                c = (d[o+3], d[o+2], d[o+1])
                if c != (255, 255, 255) and any(c): d[o+1:o+4] = bytes(tone(c, "button")[::-1])
        elif k == b"1txt":
            for o in (p+0x5C, p+0x60):
                c = INK.get((d[o+3], d[o+2], d[o+1]))
                if c: d[o+1:o+4] = bytes(c[::-1])
        p += z
    return bytes(d)
def restyle(path, arc):
    n, align = struct.unpack_from("<II", arc, 4)
    if not n: return arc
    E = [(h, t, arc[o:o+z]) for h, t, o, z in (struct.unpack_from("<I4sII", arc, 16+16*i) for i in range(n))]; names = {}
    for h, t, b in E:
        if t != b"tylb": continue
        p = b.find(b"1lxt")
        if p > 0: k = struct.unpack_from("<I", b, p+8)[0]; names.update((name_id(x), x.decode()) for x in (b[p+12+o:].split(b"\0")[0] for o in struct.unpack_from(f"<{2*k}I", b, p+12)[::2]))
    o = struct.unpack_from("<I", arc, 24)[0]; head = arc[:16]; out = []; at = o; same = True
    for h, t, b in E:
        q = names.get(h, ""); old = b
        if t == b"tylb": b = layout(b, path.split("/")[-1][:-4])
        elif t == b"gmit" and len(b) > 256 and q.startswith("mf00_reg00_win04") and b[0x89] == 0x2A: b = window(b)
        elif t == b"gmit" and len(b) > 256 and b[0x89] == 0x23 and kind(q): b = recolour(b, kind(q))
        same &= b == old; head += struct.pack("<I4sII", h, t, at, len(b)); out.append(b+bytes(-len(b) % align)); at += len(out[-1])
    return arc if same else head.ljust(o, b"\0")+b"".join(out)
