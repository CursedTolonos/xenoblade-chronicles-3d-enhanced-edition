"""Make room for new code without touching anything the game does.

The game starts by running a table of 572 small functions. 439 of them only copy constants from the read-only data into
variables, each with its own unrolled code (24 KB). space() replaces the largest groups of these by one short list and a
loop, and returns the memory that becomes free. It refuses a group if anything else refers to it. The list is cut into
sections of their own, as no free area is large enough for all of it."""
import struct
B, RO, DATA = 0x100000, 0x479000, 0x4BD000
TABLE, ENTRIES = 0x4BBDC4, 572                   # self-relative offsets
ror = lambda op: ((op & 255) >> (op >> 8 & 15)*2 | (op & 255) << (32-(op >> 8 & 15)*2)) & 0xffffffff
def copies(at, a):
    """[(to, from)] if the function at a only copies words of read-only data, with its literals and its end; else None"""
    reg, out, lits = {}, [], []
    while True:
        w = at(a); rn, rd = w >> 16 & 15, w >> 12 & 15; off = w & 0xfff if w >> 23 & 1 else -(w & 0xfff)
        if w == 0xE12FFF1E: return out, lits, a+4
        if w >> 28 != 14: return None
        if (w & 0x0F7F0000) == 0x051F0000: lits.append(a+8+off); reg[rd] = ("value", at(a+8+off))
        elif (w & 0x0F600000) == 0x05000000 and reg.get(rn, "?")[0] == "value":
            t = reg[rn][1]+off
            if w >> 20 & 1: reg[rd] = ("word at", t)
            elif reg.get(rd, "?")[0] == "word at" and RO <= reg[rd][1] < DATA and t >= DATA: out.append((t, reg[rd][1]))
            else: return None
        elif (w & 0x0FE00000) in (0x02800000, 0x02400000) and reg.get(rn, "?")[0] == "value":
            reg[rd] = ("value", (reg[rn][1]+(ror(w) if w >> 23 & 1 else -ror(w))) & 0xffffffff)
        else: return None
        a += 4
def space(orig, want, TEXT_END, pieces):
    """-> free areas [(start, end)], patches [(address, bytes)], report. The first area begins with the new loop."""
    W = struct.unpack(f"<{len(orig)//4}I", orig[:len(orig)//4*4]); at = lambda a: W[(a-B)//4]
    F = [(TABLE+4*k+at(TABLE+4*k)) & 0xffffffff for k in range(ENTRIES)]; assert len(set(F)) == ENTRIES and all(B <= f < TEXT_END for f in F)
    P = {f: c for f in F if (c := copies(at, f)) and len(c[0]) % 4 == 0 and all(c[0][i+j] == (c[0][i][0]+4*j, c[0][i][1]+4*j) for i in range(0, len(c[0]), 4) for j in range(4))}
    runs = []
    for f in sorted(P):
        e = max([P[f][2]]+[x+4 for x in P[f][1]])
        if runs and f <= runs[-1][1]: runs[-1][1] = max(e, runs[-1][1]); runs[-1][2].append(f)
        else: runs.append([f, e, [f]])
    runs = [r for r in runs if not any(r[0] <= f < r[1] and f not in P for f in F)]
    inside = {a: k for k, (s, e, _) in enumerate(runs) for a in range(s, e, 4)}; bad = set()
    for i, w in enumerate(W):                    # anything outside a group that refers to it
        a = B+4*i; me = inside.get(a); t = None
        if (k := inside.get(w & ~3)) is not None and k != me: bad.add(k)
        if a >= TEXT_END or me is not None: continue
        off = w & 0xfff if w >> 23 & 1 else -(w & 0xfff)
        if (w >> 25 & 7) == 5: t = a+8+(((w & 0xffffff) ^ 0x800000)-0x800000)*4
        elif (w & 0x0F3F0000) == 0x051F0000 or (w & 0x0E3F0000) == 0x041F0000: t = a+8+off
        elif (w & 0x0F3F0000) == 0x0D1F0000: t = a+8+(4*(w & 255) if w >> 23 & 1 else -4*(w & 255))
        elif (w & 0x0F7F0090) == 0x015F0090: o = (w & 15) | (w >> 4 & 0xF0); t = a+8+(o if w >> 23 & 1 else -o)
        elif (w & 0x0FEF0000) in (0x028F0000, 0x024F0000, 0x020F0000): t = a+8+(ror(w) if w >> 23 & 1 else -ror(w))
        if t is not None and (k := inside.get(t & ~3)) is not None: bad.add(k)
    runs = sorted((r for k, r in enumerate(runs) if k not in bad), key=lambda r: r[0]-r[1])
    use, got = [], 0
    while got < want: use.append(runs.pop(0)); got += use[-1][1]-use[-1][0]-4*sum(len(P[f][0])//4 for f in use[-1][2])
    gone = [f for f in F if any(f in r[2] for r in use)]              # in the order the game runs them
    blocks = [P[f][0][i] for f in gone for i in range(0, len(P[f][0]), 4)]; dst = [t for t, _ in blocks]
    assert len(set(dst)) == len(dst) and all(abs(a-b) >= 16 for a, b in zip(sorted(dst), sorted(dst)[1:])), "a variable is set twice"
    areas = [(a, b) for a, b, _ in use]; to = min(dst); rows = []
    for t, f in sorted(blocks):                  # one number for up to 8 blocks in a row: to (14 bits), from (15), how many more (3)
        if rows and rows[-1][2] < 8 and (t, f) == (rows[-1][0]+16*rows[-1][2], rows[-1][1]+16*rows[-1][2]): rows[-1][2] += 1
        else: rows.append([t, f, 1])
    assert sum(n for _, _, n in rows) == len(blocks) and max(dst)-to < 4 << 14 and all(0 <= f-RO < 4 << 15 and (f | t) & 3 == 0 for t, f, _ in rows)
    n = -(-len(rows)//pieces); cut = [rows[i:i+n] for i in range(0, len(rows), n)]; asm = f""".syntax unified
.arm
.section .startup, "ax"
.global startup_copies, startup_nothing
startup_copies:
    push  {{r4, r5, r6, r7, r8, r9, r10, lr}}
    adr   r8, 3f
    ldr   r3, ={RO:#x}
    ldr   r12, ={to:#x}
0:  ldm   r8!, {{r2, lr}}                          @ a list, how many it has
1:  ldr   r9, [r2], #4
    lsr   r1, r9, #18
    add   r1, r12, r1, lsl #2
    lsl   r0, r9, #14
    lsr   r0, r0, #17
    add   r0, r3, r0, lsl #2
    and   r9, r9, #7
2:  ldm   r0!, {{r4, r5, r6, r7}}
    stm   r1!, {{r4, r5, r6, r7}}
    subs  r9, r9, #1
    bpl   2b
    subs  lr, lr, #1
    bne   1b
    ldr   r0, [r8]
    cmp   r0, #0
    bne   0b
    pop   {{r4, r5, r6, r7, r8, r9, r10, pc}}
startup_nothing:
    bx    lr
    .ltorg
startup_lists:
.global startup_lists
3:  .word """ + ", ".join(f"startup_list{i}, {len(c)}" for i, c in enumerate(cut)) + ", 0\n" + "".join(f'.section .rodata.startup{i}, "a"\nstartup_list{i}:\n' + "".join(f"    .word {(t-to)//4 << 18 | (f-RO)//4 << 3 | n-1:#x}\n" for t, f, n in c) for i, c in enumerate(cut))
    def table(at_start, nothing):                # the first of the replaced entries runs the loop, the others return at once
        return [(TABLE+4*F.index(f), struct.pack("<I", ((at_start if f == gone[0] else nothing)-TABLE-4*F.index(f)) & 0xffffffff)) for f in gone]
    return areas, asm, table, f"{len(gone)} start-up functions replaced by a list of {len(rows)}, {got} bytes gained"
