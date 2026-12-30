"""Where and when each person can be found, worked out from the game's own placement scripts (script/sp/*.sb).

A person has a list of schedules [conditions, slot table, 8 places]. The game (function moveNPC in every script) takes the
first schedule whose conditions all hold, then the place of the current 3-hour slot; an empty place means "not here".
From that place the person walks straight to the place of the next slot that has one and stays there (measured in the game)."""
import collections, math, struct
class Script:                                    # just enough of the script format to read its data tables
    def __init__(s, d):
        s.d = d; h = struct.unpack_from("<12I", d, 8); s.fix = h[3]; s.st = h[9]; s.off, s.n = struct.unpack_from("<II", d, s.st); s.off += s.st
    def raw(s, i): return struct.unpack_from("<BBHI", s.d, s.off+8*i)
    def val(s, i):
        t, _, n, v = s.raw(i); v = v-(1 << 32) if v >> 31 and t in (3, 4) else v
        return [s.val(v+k) for k in range(n)] if t == 6 else v/4096 if t == 4 else v if t == 3 else None
    def people(s):
        for i in range(s.n):
            t, _, n, v = s.raw(i)
            if t == 6 and n == 10 and v+10 <= s.n and s.raw(v)[0] == 3 and s.raw(v+1)[0] == 5: yield s.val(v), s.val(v+8)
def load(rom, maps):                             # person -> [(map id, slots the script is used in, schedules)]
    out = collections.defaultdict(list)
    for p in sorted(rom.files):
        f = p[10:-3]
        if not (p.startswith("script/sp/") and p.endswith(".sb") and f[:4] in maps) or f.startswith("vs"): continue
        use = range(2, 6) if f.endswith("am") else (0, 1, 6, 7) if f.endswith("pm") else range(8) if f[4:] == "f" else None      # "p" repeats "f"
        if use:
            for n, sch in Script(rom.read(p)).people(): out[n].append((maps[f[:4]], tuple(use), [v for v in sch if len(v) == 10]))
    return out
def holds(conds, story, quest, step):            # True, False or None = depends on something else
    r = True if conds else False
    for c in conds:
        if c[0] == 0: return r
        k, no, v = c[:3]
        if k == 2: x = story >= v
        elif k == 3 and no == quest: x = step not in (254, 255) if v == -1 else step == v
        else: x = None
        if x is False: return False
        if x is None: r = None
    return r
def spot(v, use, slot):                          # where a schedule has the person during a slot, None = not here
    at = lambda s: (lambda p: tuple(p[0][:3]) if p and p[0] else None)(v[2+(s if v[1][s] == -1 else v[1][s])])
    return at(slot) and next(filter(None, map(at, sorted(use, key=lambda s: (s-slot-1) % 8))))
def places(entries, story, slot, quest, step):   # for every script that may place the person: (possible places, may be absent)
    out = []
    for m, use, sch in entries:
        if slot not in use: continue
        here = []
        for v in sch:
            h = holds(v[0], story, quest, step)
            if h is False or h is None and not any(p and p[0] for p in v[2:]): continue     # moved away for good, or away for another quest
            p = spot(v, use, slot); p = p and (m, *p)
            if h and p and any(c[0] == 3 and c[1] == quest for c in v[0]): return [([p], False)]                  # there for this very quest
            here.append(p)
            if h: break
        if any(here): out.append(([p for p in here if p], None in here))
    return out
def find(entries, quest, step, s0, s1, near=60, same=15): # -> [(map, x, y, z, story from, story to, slot mask)], number of unclear cases
    cuts = sorted({s0} | {c[2] for _, _, sch in entries for v in sch for c in v[0] if c and c[0] == 2 and s0 < c[2] <= s1}); got = []; unclear = 0
    for a, b in zip(cuts, [c-1 for c in cuts[1:]]+[s1]):
        spots = []                               # [place, mask]
        for slot in range(8):
            may = places(entries, a, slot, quest, step); real = [p for ps, _ in may for p in ps]
            if not real: continue
            if all(gone for _, gone in may) or any(p[0] != real[0][0] or math.dist(p[1:], real[0][1:]) > near for p in real): unclear += 1; continue
            for s in spots:
                if math.dist(s[0][1:], real[0][1:]) <= same: s[1] |= 1 << slot; break
            else: spots.append([real[0], 1 << slot])
        got += [(*p, a, b, m) for p, m in spots]
    merged = []
    for g in got:                                # join story ranges that give the same place and hours
        for m in merged:
            if m[:4] == list(g[:4]) and m[6] == g[6] and m[5]+1 == g[4]: m[5] = g[5]; break
        else: merged.append(list(g))
    return [tuple(m) for m in merged], unclear
def on_map(entries, m):                           # some people move to Colony 6 later: use the area the quest or marker belongs to
    return [e for e in entries if e[0] == m] or entries
def hours(entries, quest, step):                 # (from, to) if every schedule the person may be on has the same hours, else None
    maps = collections.defaultdict(int)
    for m, use, sch in entries:
        masks = set(); own = [v for v in sch if holds(v[0], 404, quest, step) and any(c[0] == 3 and c[1] == quest for c in v[0])]
        for v in own or sch:
            if any(c[0] == 3 and c[1] == quest and holds([c], 0, quest, step) is False for c in v[0]): continue
            mask = 0
            for slot in use:
                mask |= bool(spot(v, use, slot)) << slot
            if mask: masks.add(mask)
        if len(masks) > 1: return None
        if masks: maps[m] |= masks.pop()
    if len(set(maps.values())) != 1: return None
    m = next(iter(maps.values())); starts = [k for k in range(8) if m >> k & 1 and not m >> (k-1) % 8 & 1]
    if len(starts) != 1: return None
    a = starts[0]; return a*3, (a+bin(m).count("1"))*3 % 24
