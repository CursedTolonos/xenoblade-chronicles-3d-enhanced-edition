"""Add new pictures to a layout of the game: src/*.png become textures, with a material and a pane of their own each."""
import struct, zlib
def name_id(name):
    h = 0
    for c in name:
        if c not in b"/\\": h = (h*31+(c | 32)) & 0xFFFFFFFF
    return h
def read_png(d):                                       # 8 bits, RGBA, not interlaced
    p = 8; z = b""
    while p < len(d):
        n, t = struct.unpack_from(">I4s", d, p); c = d[p+8:p+8+n]; p += n+12
        if t == b"IHDR": w, h, *k = struct.unpack(">IIBBBBB", c); assert k == [8, 6, 0, 0, 0]
        if t == b"IDAT": z += c
    z = zlib.decompress(z); rows = []; last = bytes(w*4)
    for y in range(h):
        f = z[y*(w*4+1)]; r = bytearray(z[y*(w*4+1)+1:(y+1)*(w*4+1)])
        for i in range(w*4):
            a = r[i-4] if i > 3 else 0; b = last[i]; c = last[i-4] if i > 3 else 0; q = a+b-c
            r[i] = (r[i]+(0, a, b, (a+b)//2, min((a, b, c), key=lambda v: abs(q-v)))[f]) & 255
        rows.append(bytes(r)); last = bytes(r)
    return w, h, rows
def texels(w, h, rows):                                # 4 bits each for red, green, blue, opacity; the rounding error goes to the neighbours
    e = [[float(v) for v in r]+[0.0]*8 for r in rows]+[[0.0]*(w*4+8)]; out = bytearray(w*h*2)
    for y in range(h):
        for x in range(w):
            v = 0
            for c in range(4):
                i = x*4+c; q = max(0, min(15, round(e[y][i]/17))); q = 0 if c == 3 and not rows[y][i] else q; d = e[y][i]-q*17; v = v << 4 | q
                e[y][i+4] += d*7/16; e[y+1][i] += d*5/16; e[y+1][i+4] += d/16
                if x: e[y+1][i-4] += d*3/16
            b = h-1-y; k = (b >> 3)*(w >> 3)*64+(x >> 3)*64+sum((x >> j & 1) << 2*j | (b >> j & 1) << 2*j+1 for j in range(3)); struct.pack_into("<H", out, k*2, v)      # from the bottom up, 8 x 8 blocks in Z order
    return bytes(out)
def texture(model, png):                               # the file of a new texture; the rest of its header comes from another
    if png[:4] != b"\x89PNG": assert png[:16] == model[:16]; return png        # already one
    w, h, rows = read_png(png); data = texels(w, h, rows); x = bytearray(model[:0x100]); struct.pack_into("<HHI", x, 0x14, h, w, 9); struct.pack_into("<HHBB", x, 0x84, w, h, 1, 0x23); struct.pack_into("<I", x, 0x9C, len(data)); return bytes(x)+data
def read_arc(arc):                                     # -> alignment, [[id, type, contents]]
    assert arc[:4] == b"cram"; n, align = struct.unpack_from("<II", arc, 4); E = []
    for i in range(n): h, t, o, z = struct.unpack_from("<I4sII", arc, 16+16*i); E.append([h, t, arc[o:o+z]])
    return align, E
def write_arc(arc, align, E):
    o = struct.unpack_from("<I", arc, 24)[0]; assert 16+16*len(E) <= o; head = b"cram"+struct.pack("<III", len(E), align, 16+16*len(E)); out = b""
    for h, t, d in E: head += struct.pack("<I4sII", h, t, o+len(out), len(d)); out += bytes(d)+bytes(-len(d) % align)
    return head.ljust(o, b"\0")+out
def add_texture(arc, name, like, png):                 # for pictures that the program itself puts on the screen
    align, E = read_arc(arc); assert name_id(name) not in [e[0] for e in E]; model = next(e for e in E if e[0] == name_id(like))
    return write_arc(arc, align, E+[[name_id(name), model[1], texture(model[2], png)]])
def add_pictures(arc, layout, like, after, new, clear=False, white=(255, 255, 255)):
    """layout = its id in the arc file; like = (texture, picture pane) to copy the format from; after = pane they follow, as its
    neighbours; new = [(texture, pane, png, (x, y), (width, height))], centre and size in the units of the layout. A texture may come
    again, with None for the png. clear = start invisible, for panes that the program fades in; white = what white becomes, for grey pictures"""
    align, E = read_arc(arc); lay = next(e for e in E if e[0] == layout); model = next(e for e in E if e[0] == name_id(like[0])); b = lay[2]; p = 16; S = []
    while p < len(b): z = struct.unpack_from("<I", b, p+4)[0]; S.append(bytearray(b[p:p+z])); p += z
    pad = lambda x, k=4: bytes(x)+bytes(-len(x) % k); fix = lambda s: s[:4]+struct.pack("<I", len(s))+s[8:]; nul = lambda x, k: x.ljust(k, b"\0")
    pane = lambda name: next(i for i, s in enumerate(S) if s[:4] in (b"1cip", b"1nap", b"1txt") and s[12:28] == nul(name, 16))
    tex = next(i for i, s in enumerate(S) if s[:4] == b"1lxt"); mat = next(i for i, s in enumerate(S) if s[:4] == b"1tam")
    s = S[tex]; k = struct.unpack_from("<I", s, 8)[0]; names = [bytes(s[12+o:]).split(b"\0")[0] for o in struct.unpack_from(f"<{2*k}I", s, 12)[::2]]
    s = S[mat]; k = struct.unpack_from("<I", s, 8)[0]; at = list(struct.unpack_from(f"<{k}I", s, 12))+[len(s)]; M = [bytes(s[x:y]) for x, y in zip(at, at[1:])]
    m0 = next(x for x in M if x.startswith(nul(like[1], 20))); assert m0[60:64] == bytes.fromhex("11010000") and len(m0) == 92      # one texture, nothing else
    place = pane(after)+1; depth = 0; used = {}
    while depth or S[place][:4] == b"1sap": depth += {b"1sap": 1, b"1eap": -1}.get(bytes(S[place][:4]), 0); place += 1      # behind its children
    for name_, name, png, xy, size in new:
        again = name_ in used
        if not again:
            assert name_id(name_) not in [e[0] for e in E]; names.append(name_); m = bytearray(m0); m[:20] = nul(name, 20)
            struct.pack_into("<8h", m, 20, *[0]*4, *white, 255); struct.pack_into("<I", m, 64, len(names)-1); M.append(bytes(m)); used[name_] = len(M)-1      # colours as in the png
        q = bytearray(S[pane(like[1])]); q[12:28] = nul(name, 16); struct.pack_into("<10f", q, 0x24, *xy, 0, 0, 0, 0, 1, 1, *size); struct.pack_into("<H", q, 0x5C, used[name_]); struct.pack_into("<8f", q, 0x60, 0, 0, 1, 0, 0, 1, 1, 1); S.insert(place, q); place += 1
        if clear: q[10] = 0
        if again: continue
        E.append([name_id(name_), model[1], texture(model[2], png)])
    o = 8*len(names); t = b""; q = b""
    for x in names: t += struct.pack("<II", o+len(q), 0); q += x+b"\0"
    S[tex] = fix(bytes(S[tex][:8])+struct.pack("<I", len(names))+t+pad(q)); o = 12+4*len(M); t = b""
    for x in M: t += struct.pack("<I", o); o += len(x)
    S[mat] = fix(bytes(S[mat][:8])+struct.pack("<I", len(M))+t+b"".join(M)); body = b"".join(S); lay[2] = b[:8]+struct.pack("<IHH", 16+len(body), 16, len(S))+body
    return write_arc(arc, align, E)
def place_panes(arc, layout, copies, moved, hidden=()):
    """copies = [(pane, name of its copy, (x, y), its scale if not the same)], right behind the pane; moved = [(pane, (x, y), (width, height))].
    A copied text starts empty and a hidden picture unseen, until the code fills or shows them."""
    align, E = read_arc(arc); lay = next(e for e in E if e[0] == layout); b = lay[2]; p = 16; S = []
    while p < len(b): z = struct.unpack_from("<I", b, p+4)[0]; S.append(bytearray(b[p:p+z])); p += z
    pane = lambda name: next(i for i, s in enumerate(S) if s[:4] in (b"1cip", b"1nap", b"1txt", b"1dnw") and s[12:28] == name.ljust(16, b"\0"))
    for like, name, xy, *scale in copies:
        i = pane(like); assert S[i+1][:4] != b"1sap"; q = bytearray(S[i]); q[12:28] = name.ljust(16, b"\0"); struct.pack_into("<2f", q, 0x24, *xy)
        if scale: struct.pack_into("<2f", q, 0x3c, *scale*2)
        if q[:4] == b"1txt": n = struct.unpack_from("<H", q, 0x4c)[0]; at = struct.unpack_from("<I", q, 0x58)[0]; q[at:at+n] = bytes(n); struct.pack_into("<H", q, 0x4e, 2)
        S.insert(i+1, q)
    for name, xy, size in moved: q = S[pane(name)]; struct.pack_into("<2f", q, 0x24, *xy); struct.pack_into("<2f", q, 0x44, *size)
    for name in hidden: S[pane(name)][8] &= 0xfe
    body = b"".join(S); lay[2] = b[:8]+struct.pack("<IHH", 16+len(body), 16, len(S))+body
    return write_arc(arc, align, E)
def hang_copies(arc, layout, parent, new):
    """copies of a layout's own picture panes, with their look, below another of its panes: they move, grow and hide with it.
    new = [(pane to copy, name, how far up or down)]"""
    n = struct.unpack_from("<I", arc, 4)[0]; k = next(i for i in range(n) if struct.unpack_from("<I", arc, 16+16*i)[0] == layout); start, size = struct.unpack_from("<II", arc, 24+16*k); b = arc[start:start+size]; p = 16; S = []
    while p < len(b): z = struct.unpack_from("<I", b, p+4)[0]; S.append(b[p:p+z]); p += z
    pane = lambda name: next(i for i, s in enumerate(S) if s[:4] == b"1cip" and s[12:28] == name.ljust(16, b"\0")); at = pane(parent)+1; assert S[at][:4] != b"1sap"; kids = []
    for like, name, y in new: q = bytearray(S[pane(like)]); q[12:28] = name.ljust(16, b"\0"); struct.pack_into("<f", q, 0x28, y); kids.append(bytes(q))
    mark = lambda m: m+struct.pack("<I", 8); S[at:at] = [mark(b"1sap"), *kids, mark(b"1eap")]; body = b"".join(S); body = b[:8]+struct.pack("<IHH", 16+len(body), 16, len(S))+body; align = struct.unpack_from("<I", arc, 8)[0]
    old = size+-size % align; body += bytes(-len(body) % align); out = bytearray(arc[:start]+body+arc[start+old:]); struct.pack_into("<I", out, 28+16*k, struct.unpack_from("<I", body, 8)[0])
    for i in range(n):
        o = struct.unpack_from("<I", out, 24+16*i)[0]
        if o > start: struct.pack_into("<I", out, 24+16*i, o+len(body)-old)
    return bytes(out)
