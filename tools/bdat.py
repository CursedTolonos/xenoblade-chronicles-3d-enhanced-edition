"""Reader for Xenoblade 3D BDAT files (little-endian, magic 'TADB', unscrambled)."""
import struct
T = {1:("B",1),2:("H",2),3:("I",4),4:("b",1),5:("h",2),6:("i",4),7:("I",4),8:("f",4)}
def cstr(d, o): return d[o:d.index(b"\0", o)].decode("utf-8", "replace")
class Table:
    def __init__(s, d, base=0):
        s.d, s.base = d, base
        (m, s.flags, s.names, s.rowsize, s.hash, s.hashlen, s.rows, s.count, s.first, s.unk, s.sum, s.stroff, s.strsize) = struct.unpack("<4s9HHII", d[:32])
        assert m == b"TADB" and s.flags == 1, (m, s.flags)
        s.name = cstr(d, s.names); s.cols = []
        nodes = {}
        o = s.names + len(s.name.encode()) + 1; o += o & 1
        while o < s.hash:
            info, nxt = struct.unpack("<HH", d[o:o+4])
            if not (32 <= info < s.names): break
            nm = cstr(d, o+4); k = d[info]
            if k == 1: c = dict(name=nm, kind="v", t=d[info+1], off=struct.unpack("<H", d[info+2:info+4])[0])
            elif k == 2: a, n = struct.unpack("<HH", d[info+2:info+6]); c = dict(name=nm, kind="a", t=d[info+1], off=a, n=n)
            elif k == 3: mask, par = struct.unpack("<IH", d[info+2:info+8]); c = dict(name=nm, kind="f", shift=d[info+1], mask=mask, parent=par)
            else: raise ValueError((s.name, nm, k))
            nodes[o] = c; c["node"] = o; s.cols.append(c)
            o += 4 + len(nm.encode()) + 1; o += o & 1
        for c in s.cols:
            if c["kind"] == "f": p = nodes[c["parent"]]; c["t"], c["off"] = p["t"], p["off"]
        s.col = {c["name"]: c for c in s.cols}
    def cell(s, i, name):
        c = s.col[name]; f, z = T[c["t"]]; o = s.rows + i*s.rowsize + c["off"]
        if c["kind"] == "a": return list(struct.unpack(f"<{c['n']}{f}", s.d[o:o+z*c["n"]]))
        v = struct.unpack("<"+f, s.d[o:o+z])[0]
        if c["kind"] == "f": return (v & c["mask"]) >> c["shift"]
        return cstr(s.d, v) if c["t"] == 7 else v
    def row(s, i): return {c["name"]: s.cell(i, c["name"]) for c in s.cols}
    def all(s): return {s.first+i: s.row(i) for i in range(s.count)}
def load(d):
    n, size = struct.unpack("<II", d[:8]); offs = struct.unpack(f"<{n}I", d[8:8+4*n]); ends = list(offs[1:]) + [len(d)]
    return [Table(d[a:b], a) for a, b in zip(offs, ends)]
