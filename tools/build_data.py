"""Build the mod's data files from an unmodified European or American .3ds, for all its languages. Usage: build_data.py game.3ds outdir
Below, all paths and tables are those of the English files; `rom` reads and the end writes those of the language instead."""
import collections, functools, math, os, re, struct, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), "src")]
import bdat, people; from pictures import add_pictures, add_texture, hang_copies, name_id, place_panes, read_arc; from menu_look import restyle; from romfs import RomFS; import quest_text; from exits import EXITS; import texts
rom, out = RomFS(sys.argv[1]), sys.argv[2]
def file_id(path):                               # as computed by the game at 0x15ea2c
    h = 0
    for c in path.encode():
        if c not in b"/\\": h = (h*31+(c | 32)) & 0xFFFFFFFF
    return h
if len(sys.argv) == 3:                           # one run for each language, at the same time; then the list of the files' sizes: a header of 16 bytes, then (id, size) sorted by id
    runs = [subprocess.Popen([sys.executable, "-I", "-B", __file__, *sys.argv[1:], l]) for l in rom.langs]; assert not any([r.wait() for r in runs])
    fs = bytearray(rom.read("fsize.dat")); at = {struct.unpack_from("<I", fs, o)[0]: o+4 for o in range(16, len(fs)-7, 8)}
    known = sum(file_id(k) in at and struct.unpack_from("<I", fs, at[file_id(k)])[0] == z for k, (_, z) in rom.files.items())
    print("file ids confirmed for", known, "of", len(rom.files), "files"); assert known > {"EUR": 9500, "USA": 7200}[rom.region]
    for d, _, F in os.walk(out):
        for f in F:
            p = os.path.relpath(os.path.join(d, f), out).replace(os.sep, "/")
            if p != "fsize.dat": assert p in rom.files; struct.pack_into("<I", fs, at[file_id(p)], os.path.getsize(os.path.join(d, f)))
    for l in rom.langs:                          # what the game loads when it starts; with the files as they are in memory it needs less than it reserves
        start = {p: s for p, (_, s) in rom.files.items() if p.startswith(f"common/{l}/")}; start.update({p: os.path.getsize(os.path.join(out, p)) for p in start if os.path.exists(os.path.join(out, p))})
        print(l, "files loaded at the start:", hex(sum(start.values())), "of 0x180000"); assert sum(start.values()) < 0x170000
    open(os.path.join(out, "fsize.dat"), "wb").write(fs); sys.exit()
LANG = sys.argv[3]; N = texts.LANGS.index(LANG); LINES = {k: v[N] for k, v in quest_text.LINES.items()}
own = lambda p: re.sub(r"^(common|menu|mapbdat)/en/", rf"\1/{LANG}/", p)
original = {p: bdat.load(rom.read(p)) for p in ("common/en/bdat_common.bin",)}; english = dict(rom.files)             # to tell the rows by their English texts
rom.files.update({p: rom.files[own(p)] for p in english if own(p) in rom.files})
MAXCHARS, MAXLINES = 52, 2                      # what the original one-objective lines use
strip = lambda s: re.sub(r"<[^>]*>", "", s)
files = {}                                       # path -> list of table bytearrays
def load(path):
    if path not in files: files[path] = [bytearray(t.d) for t in bdat.load(rom.read(path))]
    return files[path]
def tables(path): return {t.name: t for t in map(lambda b: bdat.Table(bytes(b)), load(path))}
def set_strings(path, name, edits):              # edits: {(row id, column): text}
    L = load(path)
    for k, b in enumerate(L):
        t = bdat.Table(bytes(b))
        if t.name != name: continue
        body = bytearray(b[:t.stroff+t.strsize])
        for (rid, col), s in edits.items():
            c = t.col[col]; assert c["t"] == 7 and t.first <= rid < t.first+t.count
            struct.pack_into("<I", body, t.rows+(rid-t.first)*t.rowsize+c["off"], len(body)); body += s.encode("utf-8")+b"\0"
        struct.pack_into("<I", body, 28, len(body)-t.stroff); L[k] = body; return
    raise KeyError(name)
def add_rows(path, name, first, new):             # rows of texts; they and the old rows move behind the texts
    L = load(path); k = next(i for i, b in enumerate(L) if bdat.Table(bytes(b)).name == name); b = L[k]; t = bdat.Table(bytes(b)); assert first == t.first+t.count
    body = bytearray(b[:t.stroff+t.strsize]); lines = bytearray(b[t.rows:t.rows+t.count*t.rowsize])
    for r in new:
        line = bytearray(t.rowsize)
        for col, s in r.items(): assert t.col[col]["t"] == 7; struct.pack_into("<I", line, t.col[col]["off"], len(body)); body += s.encode()+b"\0"
        lines += line
    struct.pack_into("<I", body, 28, len(body)-t.stroff); body += bytes(-len(body) % 4); struct.pack_into("<HH", body, 14, len(body), t.count+len(new)); L[k] = body+lines
def set_number(path, name, rid, col, v):
    for b in load(path):
        t = bdat.Table(bytes(b))
        if t.name == name: c = t.col[col]; f, _ = bdat.T[c["t"]]; struct.pack_into("<"+f, b, t.rows+(rid-t.first)*t.rowsize+c["off"], v); return
    raise KeyError(name)
def pack(path):
    old = rom.read(path); L = files[path]; head = 8+4*len(L); body = bytearray(); offs = []
    for b in L: body += b"\0"*(-len(body) % 4); offs.append(head+len(body)); body += b
    size = struct.unpack("<I", old[4:8])[0]+max(0, head+len(body)-len(old))
    return struct.pack("<II", len(L), size)+struct.pack(f"<{len(L)}I", *offs)+bytes(body)
ENGLISH = {t.name: t.all() for t in original["common/en/bdat_common.bin"]}; C = tables("common/en/bdat_common.bin"); rows = lambda t: t.all() if t else {}
NPC = rows(C["FLD_npclist"]); MAPS = {r["resource"][2:]: i for i, r in rows(C["FLD_maplist"]).items()}
M = {m: tables(f"mapbdat/en/bdat_ma{m}.bin") for m in MAPS if f"mapbdat/en/bdat_ma{m}.bin" in rom.files}
Q = {i: (n[9:], q) for n, t in C.items() if n.startswith("JNL_quest") for i, q in t.all().items() if q["title"]}
WHERE = people.load(rom, MAPS)                   # person -> places and times, from the game's scripts
# ---- 1. quest log text
edits = collections.defaultdict(dict); hours = 0
THERE = {m: {t.name: t for t in bdat.load(rom.rd(*english[f"common/en/bdat_qs{m}.bin"]))}[f"MNU_qt{m}"] for m in {q[0] for q in Q.values()} if f"common/en/bdat_qs{m}.bin" in english and m != ""} if LANG != "en" else None
TEXT = {m: tables(f"common/en/bdat_qs{m}.bin")[f"MNU_qt{m}"] for m in {q[0] for q in Q.values()} if f"common/en/bdat_qs{m}.bin" in rom.files and f"MNU_qt{m}" in tables(f"common/en/bdat_qs{m}.bin")}
for (q, col), parts in LINES.items():
    m = Q[q][0]; edits[m][(q, col)] = quest_text.line(parts, TEXT[m].cell(q-TEXT[m].first, col))
for i, (m, q) in Q.items():
    t = TEXT.get(m)
    if not t or not t.first <= i < t.first+t.count: continue
    s = t.cell(i-t.first, "info_report"); n = ENGLISH["FLD_npclist"].get(q["npc_id"]); e = (THERE or TEXT)[m].cell(i-t.first, "info_report")
    if n and e == f"Return to {n['name']}." and n["range_s"] != n["range_e"] and (n["range_s"], n["range_e"]) not in ((0, 3), (12, 15)) and people.hours(people.on_map(WHERE.get(q["npc_id"], []), MAPS.get(m)), i, 252) == (n["range_s"], n["range_e"]):
        edits[m][(i, "info_report")] = s+texts.HOURS[LANG].format(n["range_s"], n["range_e"]); hours += 1
for m, e in edits.items():
    for k, s in e.items():
        ls = strip(s).split("@"); assert len(ls) <= MAXLINES and max(map(len, ls)) <= MAXCHARS, (k, s)
        old = TEXT[m].cell(k[0]-TEXT[m].first, k[1]); assert old, ("no original line", k)
        if k in LINES: assert re.findall(r"<col=item>(.*?) ?<", s) == re.findall(r"<col=item>(.*?) ?<", old), ("item name changed", k, old)
    set_strings(f"common/en/bdat_qs{m}.bin", f"MNU_qt{m}", e)
# ---- button hint for quest tracking (src/quest_tracking.s): row 96 is empty and unused, next to the Quest Log's own hints
KEYS = tables("common/en/bdat_common.bin")["MNU_kyeassign"]; EKEYS = ENGLISH["MNU_kyeassign"]; assert KEYS.all()[96] == {"fileID_1": 0, "fileID_2": 0, "help": ""} and EKEYS[84]["help"] == "Qualities"      # 84 = START
set_strings("common/en/bdat_common.bin", "MNU_kyeassign", {(96, "help"): texts.TRACK[LANG]})
for col in ("fileID_1", "fileID_2"): set_number("common/en/bdat_common.bin", "MNU_kyeassign", 96, col, KEYS.all()[84][col])
# ---- Casual Mode, Expert Mode and Keep Battle Music in the Options menu (src/difficulty.c): rows 124 to 129 are empty and unused
OPTION = dict(enumerate(texts.OPTIONS[LANG], 124))
MENU = tables("common/en/bdat_common.bin")["MNU_main"].all(); assert all(MENU[k] == {"name": "", "help": ""} for k in OPTION) and ENGLISH["MNU_main"][87]["name"] == "On" and ENGLISH["MNU_main"][88]["name"] == "Off"
set_strings("common/en/bdat_common.bin", "MNU_main", {(k, c): s for k, v in OPTION.items() for c, s in zip(("name", "help"), v) if s})
# ---- button hint for the sprint (src/sprint.s): row 99 is empty and unused, too
assert KEYS.all()[99] == {"fileID_1": 0, "fileID_2": 0, "help": ""} and EKEYS[18]["help"] == "Trade"        # 18 = Y
set_strings("common/en/bdat_common.bin", "MNU_kyeassign", {(99, "help"): texts.SPRINT[LANG]})
for col in ("fileID_1", "fileID_2"): set_number("common/en/bdat_common.bin", "MNU_kyeassign", 99, col, KEYS.all()[18][col])
# ---- button hint for the look (src/look.s): row 36 is empty and unused, too
assert KEYS.all()[36] == {"fileID_1": 0, "fileID_2": 0, "help": ""}
set_strings("common/en/bdat_common.bin", "MNU_kyeassign", {(36, "help"): texts.LOOK[LANG]})
for col in ("fileID_1", "fileID_2"): set_number("common/en/bdat_common.bin", "MNU_kyeassign", 36, col, 28)      # row of SYS_filelist: the picture of ZL
# ---- and for the best equipment (src/best_gear.c), row 38, with a shorter "Change Character", row 39, and others to make room in the same line
assert KEYS.all()[39] == KEYS.all()[38] == {"fileID_1": 0, "fileID_2": 0, "help": ""} and [EKEYS[k]["help"] for k in (55, 57, 58, 59)] == ["Select", "Change Character", "View Character", "Details"]
set_strings("common/en/bdat_common.bin", "MNU_kyeassign", {(39, "help"): texts.CHARACTER[LANG], (38, "help"): texts.BEST[LANG], **{(k, "help"): v[LANG] for k, v in texts.SHORTER.items() if LANG in v}})
for col in ("fileID_1", "fileID_2"): set_number("common/en/bdat_common.bin", "MNU_kyeassign", 38, col, 28); set_number("common/en/bdat_common.bin", "MNU_kyeassign", 39, col, KEYS.all()[57][col])
# ---- 2. target spots for the area map
SPAWN, FIELD, DROP = (collections.defaultdict(list) for _ in range(3)); marked = set()
for m, T in M.items():
    mid = MAPS[m]
    for p in rows(T.get("poplist"+m)).values():
        for k in range(1, 9):
            if p.get(f"ene{k}ID"): SPAWN[p[f"ene{k}ID"]].append((mid, p["posX"], p["posY"], p["posZ"], p["S_FLG_MIN"], p["S_FLG_MAX"], p["questID"]))
    for p in rows(T.get("Litemlist"+m)).values():
        for k in range(1, 9):
            if p.get(f"itm{k}ID"): FIELD[p[f"itm{k}ID"]].append((mid, p["posX"], p["posY"], p["posZ"], p["S_FLG_MIN"], p["S_FLG_MAX"], p["questID"]))
    N = rows(T.get("drop_nmllist"+m))
    for e, r in rows(T.get("BTL_enelist"+m)).items():
        d = N.get(r["drop_nml"], {})
        for it in {d.get("materia1"), d.get("materia2"), r.get("drop_vlb")} - {0, None}: DROP[it].append(e)
    for r in rows(T.get("markerlist"+m)).values():
        if r["type"] in (2, 3, 5, 6): marked.add((r["quest_no"], r["quest"]))
STEP = {"A": (1, 111, 121, 131), "B": (1, 112, 122, 132)}; PAR = 200; pts = []; objectives = 0
for i, (_, q) in Q.items():
    for s in "AB":
        for k in range(4):
            ty, tg = q[f"type_succ_{s}{k+1}"], q[f"cnd_succ_{s}{k+1}"]; seq = q["order_succ_A"] == 1
            if ty not in (1, 2) or not tg or (s == "B" and not seq): continue
            spots = SPAWN[tg] if ty == 1 else FIELD[tg] or [p for e in DROP[tg] for p in SPAWN[e]]
            spots = [p for p in spots if p[6] in (0, i)]
            if not spots or (i, STEP[s][k]) in marked: continue
            groups = []                          # spots within 80 units become one marker; keep the 3 busiest per map
            for p in sorted(set(spots)):
                for g in groups:
                    if g[0][0] == p[0] and g[0][4:6] == p[4:6] and math.dist(g[0][1:4], p[1:4]) < 80: g.append(p); break
                else: groups.append([p])
            per = collections.Counter(); objectives += 1
            for g in sorted(groups, key=len, reverse=True):
                if per[g[0][0]] < 3: per[g[0][0]] += 1; pts.append((g[0][:6], i, STEP[s][k] if seq else PAR+k, 0, 0))
base = [b for b in load("common/en/bdat_menu_map.bin") if bdat.Table(bytes(b)).name == "MNU_mappoint"][0]
t = bdat.Table(bytes(base)); assert t.strsize <= 4
def spot_table(name, pts):
    new = bytearray(base[:t.rows]); assert len(name) == len(t.name)     # same length, so nothing else in the header moves
    new[t.names:t.names+len(name)] = name.encode()
    for p, q, step, who, hours in pts:
        row = bytearray(t.rowsize)
        for col, v in dict(map_id=p[0], sflg1=p[4], eflg1=p[5] or 0xFFFF, COL6_FLG1_NO1=step, quest_FLG=q, COL6_FLG1=hours, COL6_FLG1_NO2=who & 255, COL6_FLG2=who >> 8, posX=p[1], posY=p[2], posZ=p[3]).items():
            f, _ = bdat.T[t.col[col]["t"]]; struct.pack_into("<"+f, row, t.col[col]["off"], v)
        new += row
    struct.pack_into("<H", new, 16, len(pts)); new += b"\0"*(-len(new) % 4); struct.pack_into("<II", new, 24, len(new), t.strsize)
    return new+base[t.stroff:t.stroff+t.strsize]
def add_table(path, new):
    names = [bdat.Table(bytes(b)).name for b in load(path)]; assert names == sorted(names) and bdat.Table(bytes(new)).name not in names
    files[path].append(new); files[path].sort(key=lambda b: bdat.Table(bytes(b)).name)   # the game finds tables by binary search
# people to talk to or report to: the steps the game's own marker lists name, and everybody a finished quest is reported to
talk = {}; placed = 0
for m, T in M.items():
    for r in rows(T.get("markerlist"+m)).values():
        if r["type"] == 1 and r["quest_no"] in Q and (0 < r["quest"] < 200 or r["quest"] == 252) and not any(r[k] for k in ("main_PC", "select_no", "popular_no", "npcmeet_no", "col6_h_no", "col6_k_no")):
            k = (r["quest_no"], r["quest"], r["marker"], MAPS[m]); a, b = talk.get(k, (999, 0)); talk[k] = (min(a, r["scenario_s"]), max(b, r["scenario_e"]))
done = {k[:3] for k in talk}
for i, (m, q) in Q.items():
    if q["npc_id"] and (i, 252, q["npc_id"]) not in done: talk[i, 252, q["npc_id"], MAPS.get(m)] = (0, 404)
for (q, step, who, m), (a, b) in talk.items():
    found, _ = people.find(people.on_map(WHERE.get(who, []), m), q, step, a, b); placed += bool(found)
    pts += [((m, round(x), round(y), round(z), s0, s1), q, step, who, hours) for m, x, y, z, s0, s1, hours in found]
spots_n = sum(not p[3] for p in set(pts)); pts = sorted(set(pts)); n = len(pts)
add_table("common/en/bdat_menu_map.bin", spot_table("MNU_questpnt", pts))            # area map: all maps, loaded with the map menu
for mid in sorted({p[0][0] for p in pts}):                                           # mini-map: one table for each map. The maps' own files are full in some languages
    add_table("common/en/bdat_common.bin", spot_table(f"MNU_questm{mid:02d}", [p for p in pts if p[0][0] == mid]))
# ---- 3. the way to another area: MNU_questway = areas with targets for each step, MNU_questout = exit to take from one area to another
def small_table(name, where, size, rows):        # the columns of MNU_mappoint, moved into a shorter row; `where`: column -> offset. A row may also be plain bytes
    new = bytearray(base[:t.rows]); assert len(name) == len(t.name); new[t.names:t.names+len(name)] = name.encode()
    for col, c in t.col.items():                 # unused columns read the first byte
        info = struct.unpack_from("<H", new, c["node"])[0]; new[info+1] = c["t"] if col in where else 1; struct.pack_into("<H", new, info+2, where.get(col, 0))
    for r in rows:
        row = bytearray(size) if type(r) is dict else r; assert len(row) == size
        for col, v in r.items() if type(r) is dict else (): f, _ = bdat.T[t.col[col]["t"]]; struct.pack_into("<"+f, row, where[col], v)
        new += row
    struct.pack_into("<H", new, 8, size); struct.pack_into("<H", new, 16, len(rows)); new += b"\0"*(-len(new) % 4); struct.pack_into("<II", new, 24, len(new), t.strsize)
    return new+base[t.stroff:t.stroff+t.strsize]
goals = collections.defaultdict(list)            # (quest, step, area) -> story ranges
for p, q, step, _, _ in pts: goals[q, step, p[0]].append((p[4], p[5] or 0xFFFF))
way = []
for (q, step, m), rs in sorted(goals.items()):
    rs.sort(); got = [list(rs[0])]
    for a, b in rs[1:]:
        if a <= got[-1][1]+1: got[-1][1] = max(got[-1][1], b)
        else: got.append([a, b])
    way += [dict(quest_FLG=q, sflg1=a, eflg1=b, COL6_FLG1_NO1=step, map_id=m) for a, b in got]
marks = {(r["map_id"], r["posX"], r["posY"], r["posZ"]): (r["sflg1"], r["eflg1"]) for r in t.all().values() if r["type"] == 5}
assert set(EXITS) <= set(marks), set(EXITS)-set(marks); print("exits without a known destination:", sorted(set(marks)-set(EXITS)))
cuts = sorted({0} | {a for a, _ in marks.values()} | {b+1 for _, b in marks.values() if b < 404}); routes = collections.defaultdict(list)
for a, b in zip(cuts, [c-1 for c in cuts[1:]]+[0xFFFF]):
    links = collections.defaultdict(list)
    for k, to in EXITS.items():
        if marks[k][0] <= a <= marks[k][1]: links[k[0]].append((k[1:], to))
    for start in MAPS.values():
        seen = {start}; line = [(start, None, 0)]
        for here, first, far in line:            # fewest areas on the way
            for spot, to in links[here]:
                if to in seen: continue
                seen.add(to); line.append((to, first or spot, far+1)); k = routes[start, to]
                if k and k[-1][2:] == [first or spot, far+1] and k[-1][1] == a-1: k[-1][1] = b
                else: k.append([a, b, first or spot, far+1])
outs = [dict(map_id=m, type=to, sflg1=a, eflg1=b, posX=p[0], posY=p[1], posZ=p[2], COL6_FLG1=far) for (m, to), k in sorted(routes.items()) for a, b, p, far in k]
# rebuilding Colony 6 for src/colony_tracker.c: for each step's five materials the best place, 4 bytes each: Find. The status of "quest"
# 1502 + what is built is its level. A material of a monster comes from the common one that drops it most often and is there all the
# time. What lies around has its area in the item's own table; the areas of Mechonis close (their landmarks tell when), and then
# Colony 6 has it once Special has the level that switches these spots on
def rebuilding():
    C = tables("common/en/bdat_common.bin"); ITEM, LIES = C["ITM_itemlist"].all(), C["ITM_collectlist"].all(); STEPS = list(C["CL6_materiallist"].all().values()); assert len(STEPS) == 20
    FULL = {r["rev_qstflag"]: n for n, r in enumerate(list(C["CL6_uplist"].all().values())[15:20], 1)}; assert sorted(FULL) == [934, 937, 938, 990, 997]
    LATE = {}                                        # item -> lowest level of Special
    for r in rows(M["0401"]["Litemlist0401"]).values():
        if r["S_FLG_MIN"] == 369 and r["questID"]:
            for k in range(1, 9): LATE[r[f"itm{k}ID"]] = min(FULL[r["questID"]], LATE.get(r[f"itm{k}ID"], 9))
    CLOSED = {17: 321, 18: 321, 21: 342, 23: 342, 24: 342}; FROM = collections.defaultdict(list)       # material -> (score, monster, area, note)
    for m, mid in MAPS.items():
        if "drop_nmllist"+m not in M.get(m, {}): continue
        drops = rows(M[m]["drop_nmllist"+m]); spots = collections.defaultdict(list)
        for r in rows(M[m]["poplist"+m]).values():
            for k in range(1, 6):
                if r[f"ene{k}ID"] and r[f"ene{k}Per"]: spots[r[f"ene{k}ID"]].append(r)
        for e, r in rows(M[m]["BTL_enelist"+m]).items():
            for k in (1, 2):
                if e in spots and r["drop_nml"] and (d := drops[r["drop_nml"]])[f"materia{k}"] and (per := r["drop_nml_per"]*d[f"materia{k}Per"]/100):
                    sky = [s["POP_TIME"] >> 4 & 7 or 7 for s in spots[e]]; hours = [s["POP_TIME"] & 15 or 15 for s in spots[e]]; wet, day = (functools.reduce(int.__or__, x) for x in (sky, hours))
                    note = 1 if not wet & 4 else 2 if day == 8 else 3 if day == 7 else 0        # sky: 4 = clear; hours: 8 = night
                    FROM[d[f"materia{k}"]].append((min(s["S_FLG_MIN"] for s in spots[e]) == 0, per*min(len(spots[e]), 12)**.5, e, mid, note))
    finds = []; way = []; NAMES = C["BTL_enelist"].all()
    for n, r in enumerate(STEPS):
        line = b""; ways = {(5, 0, 0xFFFF)}; what, level = divmod(n, 5)
        for k in range(1, 6):
            i = r[f"material{k}"]; e = a = note = 0
            if i and ITEM[i]["itemType"] == 10:
                a = LIES[ITEM[i]["itemID"]]["mapID"]; note = LATE[i] if a in CLOSED else 0
                ways |= {(a, 0, CLOSED[a]-1), (5, CLOSED[a], 0xFFFF)} if note else {(a, 0, 0xFFFF)}
            elif i: _, _, e, a, note = max(FROM[i]); ways.add((a, 0, 0xFFFF)); assert a not in CLOSED
            if i: print("  Colony 6", what, level+1, i, NAMES[e]["name"] if e else "lies around", "area", a, "note", note)
            line += struct.pack("<HBB", e, a, note)
        finds.append(line); way += [dict(quest_FLG=1502+what, sflg1=x, eflg1=y, COL6_FLG1_NO1=level, map_id=a) for a, x, y in sorted(ways)]
    return finds, way
finds, ways = rebuilding(); way += ways
add_table("common/en/bdat_common.bin", small_table("MNU_col6find", {}, 20, finds))
add_table("common/en/bdat_common.bin", small_table("MNU_questway", dict(quest_FLG=0, sflg1=2, eflg1=4, COL6_FLG1_NO1=6, map_id=7), 8, way))
add_table("common/en/bdat_common.bin", small_table("MNU_questout", dict(map_id=0, type=1, sflg1=2, eflg1=4, posX=6, posY=8, posZ=10, COL6_FLG1=12), 14, outs))
# the items that quests want in the bag, for src/needed_items.c: Goal
items = [dict(quest_FLG=r[f"cnd_succ_{R}{p}"], sflg1=q, COL6_FLG1_NO1=r[f"num_succ_{R}{p}"], map_id=n*4+p-1)
         for q, (_, r) in sorted(Q.items()) for n, R in enumerate("AB") for p in range(1, 5) if r[f"type_succ_{R}{p}"] == 2 and r[f"cnd_succ_{R}{p}"]]
add_table("common/en/bdat_common.bin", small_table("MNU_questitm", dict(quest_FLG=0, sflg1=2, COL6_FLG1_NO1=4, map_id=5), 6, items))
for name, want in (("MNU_questway", way), ("MNU_questout", outs), ("MNU_questitm", items)):                    # must read back as written
    got = list(tables("common/en/bdat_common.bin")[name].all().values()); assert len(got) == len(want) and all(g[c] == v for g, r in zip(got, want) for c, v in r.items())
print("steps with areas", len(way), "routes", len(outs), "items for quests", len(items))
# the named monsters for src/named_monsters.c: Named; those that come back, or come for a quest
named = []; FL = "NAMED_FLG"
for m, mid in MAPS.items():
    E = M.get(m, {}).get("BTL_enelist"+m); P = M.get(m, {}).get("poplist"+m); E = rows(E)
    for r in rows(P).values():
        if r[FL] and r["ene1Per"] and E[r["ene1ID"]]["named"] == 2: named.append((mid, r, E[r["ene1ID"]]["lv"]+r["ene1Lv"]))
levels = sorted({lv for _, _, lv in named}); assert len(levels) == 87 and levels[-1] == 120        # as drawn in level_numbers.png
named = [dict(quest_FLG=r["ene1ID"], sflg1=r["S_FLG_MIN"], eflg1=r["S_FLG_MAX"] if r["S_FLG_MAX"] < 404 else 0xFFFF, posX=r["posX"], posY=r["posY"], posZ=r["posZ"], map_id=mid, type=r[FL], COL6_FLG1=levels.index(lv), COL6_FLG1_NO1=int(r["questID"] > 0)) for mid, r, lv in named]
add_table("common/en/bdat_common.bin", small_table("MNU_namedmon", dict(quest_FLG=0, sflg1=2, eflg1=4, posX=6, posY=8, posZ=10, map_id=12, type=13, COL6_FLG1=14, COL6_FLG1_NO1=15), 16, named))
add_rows("common/en/bdat_common.bin", "SYS_iconlist", 25, [{c: f for c in ("filename_1", "filename_2")} for f in ("mf75_minimap10_icon15", "mf75_minimap10_icon16", "mf75_minimap10_icon17", "mf75_minimap10_icon18", "mf75_minimap10_icon19", "mf75_minimap10_icon20")])
print("named monsters", len(named))
# what src/reminder_dots.c needs of tables that are only loaded in the menus: for each character the shapes of the skill links with
# each partner, and what the levels of each Art cost
A = tables("common/en/bdat_menu_arts.bin"); base_cost = [r["value"] for r in A["grow_arts_base"].all().values()]; assert base_cost == [1000*k for k in (0, 1, 2, 4, 8, 12, 18, 26, 36, 48)]
rates = list(A["grow_arts_rate"].all().values()); forms = list(tables("common/en/bdat_menu_psv.bin")["MNU_PSset"].all().values()); assert len(rates) == 8 and len(forms) == 64
dots = [bytes(f[f"rvs_effect{k:02d}"] for f in forms[8*i:8*i+8] for k in range(1, 6))+bytes(r[f"idx_{k:02d}"] for k in range(17))+bytes(3) for i, r in enumerate(rates)]
add_table("common/en/bdat_common.bin", small_table("MNU_remindot", {}, 60, dots))
# the texts of the program (src/texts.c)
add_rows("common/en/bdat_common.bin", "MNU_shop", 40, [{"name": r[LANG]} for r in texts.ROWS])
# the heart-to-hearts for src/area_map.c: Heart. Their own table is only loaded in their menu
hearts = list(tables("common/en/bdat_menu_kzn.bin")["JNL_kizunalist"].all().values()); assert len(hearts) == 84 and all(h["time"] in (0, 4) and h["friendly"] % 100 == 0 for h in hearts)
add_table("common/en/bdat_menu_map.bin", small_table("MNU_heartpnt", {}, 6, [struct.pack("<4BH", h["chara_01"], h["chara_02"], h["time"], h["friendly"]//100, h["flag"]) for h in hearts]))
# ---- 4. the files
built = {p: pack(p) for p in files if any(bytes(a) != bytes(b.d) for a, b in zip(files[p], bdat.load(rom.read(p)))) or len(files[p]) != len(bdat.load(rom.read(p)))}
PNG = lambda name: open(os.path.join(sys.path[1], name), "rb").read()
# the line below the logo is one more picture in the logo's own group, so it fades in and out with it
built["menu/en/title.arc"] = add_pictures(rom.read("menu/en/title.arc"), 0x187D03BB, (b"mf99_logo00.tpl", b"pic_logo00"), b"pic_logogl_x2",
                                          [(b"mf99_logo04.tpl", b"pic_logo04", PNG("enhanced_edition.png"), (202.4, -44.5), (394.6, 46.8))])
# the mod's address on the title menu is one more picture above the copyright line, right-aligned like it, and fades with the menu
built["menu/en/title.arc"] = add_pictures(built["menu/en/title.arc"], 0x4D633EFC, (b"mf99_menu04_01.tpl", b"pic_cl"), b"pic_cl",
                                          [(b"mf99_menu05_01.tpl", b"pic_link", PNG("github_link.png"), (210.7, -234.5), (228.3, 13.5))])
# the zoom buttons of the map belong to the sun and moon, below them
built["menu/en/mmclock.arc"] = add_pictures(rom.read("menu/en/mmclock.arc"), 0x8EB9EE05, (b"mf70_11clock_fr02.tpl", b"pic_base03"), b"pic_base03",
    [(b"mf70_11clock_zm%02d.tpl" % i, b"pic_zoom%d" % i, PNG(f), (83, y), (24, 24)) for i, f, y in ((0, "zoom_in.png", -48.7), (1, "zoom_out.png", -79.1))])
# the hint "START Track" of the Colony 6 reconstruction screen (src/colony_tracker.c), at the right of the row "Quit"
track = PNG(f"start_track_{LANG}.png"); wide = int.from_bytes(track[16:20], "big")
built["menu/en/col6sys.arc"] = add_pictures(rom.read("menu/en/col6sys.arc"), 0x13DD3C31, (b"mf00_reg00_gold.tpl", b"pic_titbs"), b"txt_sel05",
                                            [(b"mf80_col6_track.tpl", b"pic_track", track, (150-(wide-64)/1.5, 0), (wide/.75, 16/.789))])
# the "!" of the Arts bar: above its cursor, one for each Art, at the upper right of the icon. The screen has 0.49375 x 0.5263 pixels for a unit
SLOTS = [round((200+s*x*.49375+10)) for s, k in ((-1, (305.56, 233.51, 161.47, 89.42)), (1, (89.42, 161.47, 233.51, 305.56))) for x in k]
built["menu/en/common.arc"] = add_pictures(rom.read("menu/en/common.arc"), 0xCD18430C, (b"mf00_cursor00.tpl", b"pic_arrow_u00"), b"nul_arts00",
    [(b"mf15_arts22_hint.tpl", b"pic_hint%d" % (i+1), None if i else PNG("art_hint.png"), ((x-200)/.49375, (120-190)/.5263), (16/.49375, 16/.5263)) for i, x in enumerate(SLOTS)], clear=True)
# icons, new rows of SYS_iconlist: needed items (src/needed_items.c), named monsters, beaten ones, their levels (src/named_monsters.c),
# the menu's dots (src/reminder_dots.c), the look (src/look.c)
for i, f in enumerate(("needed_item.png", "named_monster.png", "named_beaten.png", "level_numbers.png", "reminder_dot.png", "look.png")):
    built["menu/en/common.arc"] = add_texture(built["menu/en/common.arc"], b"mf75_minimap10_icon%d.tpl" % (15+i), b"mf75_minimap10_icon11.tpl", PNG(f))
# how long Break, Topple, Daze or Sleep lasts (src/status_timers.c): a copy of the enemies' HP gauge, below the icon that shows these
built["menu/en/common.arc"] = hang_copies(built["menu/en/common.arc"], file_id("mf71_battle10_hpgage.brlyt"), b"pic_panic",
    [(b"pic_enframe_l", b"pic_time_l", -21), (b"pic_enframe_r", b"pic_time_r", -21), (b"pic_enbar", b"pic_time", -21)])
# one more line in the legend of the area map, for the Collectopaedia (src/area_map.c), with the flower of the item menu
flower = next(e[2] for e in read_arc(rom.read("menu/en/tpl/itemicon.arc"))[1] if e[0] == name_id(b"mf00_reg28_col02.tpl"))
built["menu/en/floormap.arc"] = add_pictures(rom.read("menu/en/floormap.arc"), file_id("mf03_map01_win01.brlyt"), (b"mf70_cf30_icon16.tpl", b"pic_ic08"), b"pic_ic08",
    [(b"mf70_cf30_icon30.tpl", b"pic_ic10", flower, (14, -72), (27, 27))], white=(255, 240, 205))
built["menu/en/floormap.arc"] = place_panes(built["menu/en/floormap.arc"], file_id("mf03_map01_win01.brlyt"), [(b"txt_ic08", b"txt_ic10", (34, -72))], [(b"win_01", (112, 58), (265, 328))], [b"pic_ic10"])
# and beside the title of its list of landmarks how many have been found (src/landmarks.c)
# (the Italian title is a picture twice as wide as the others, "Punto di Riferimento": narrower, so that there is room)
LONG = LANG == "it"
built["menu/en/floormap.arc"] = place_panes(built["menu/en/floormap.arc"], file_id("mf03_map01_win.brlyt"), [(b"txt_land00", b"txt_lndnum", (-146 if LONG else -192, -33), .9 if LONG else .95)],
    [(b"pic_tit_lnd", (-301.125, -32.625), (112, 18))] if LONG else [])
# the look of the menus goes over everything, the new pictures above included
for p in sorted(rom.files):
    if p.startswith("menu/en/") and p.endswith(".arc") and "/tpl/" not in p:
        old = built.get(p) or rom.read(p); new = restyle(p, old)
        if new != old: built[p] = new
for p, d in built.items():
    f = os.path.join(out, *own(p).split("/")); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "wb").write(d)
    if p.endswith(".bin"): [x.all() for x in bdat.load(d)]          # must read back cleanly
print(LANG, f"location lines {len(LINES)}, NPC hours {hours}, objectives with map spots {objectives}, map spots {spots_n}, people {placed} of {len(talk)} steps in {n-spots_n} rows, files {len(built)}")
