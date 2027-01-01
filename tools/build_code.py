"""For developers; players use patcher.py. Assemble src/*.s, compile src/*.c, place each piece where there is room, and write code.ips. Usage: build_code.py code.bin out.ips [patched.bin]"""
import glob, os, random, re, struct, subprocess, sys, tempfile, zlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), "src")]; import startup, texts, version
LLVM = r"C:\Program Files\LLVM\bin"; BASE = 0x100000
HOOKS = {".hook1": (0x406088, 0x0A, 0x0A000020),   # section: (address, new branch type, original instruction)
         ".hook2": (0x4060A4, 0x1A, 0x1A000019),   # beq / bne 0x406110
         ".hook3": (0x4077A4, 0xEB, 0xEBFFFD1B),   # bl 0x406c18
         ".hook4": (0x428C8C, 0xEA, 0xE28DD06C),   # add sp, sp, #108
         ".hook5": (0x1D57BC, 0x0A, 0x0AFFFFE8),   # beq 0x1d5764
         ".hook6": (0x187BEC, 0xEA, 0xE59FA278),   # ldr r10, =0xc81e1eff
         ".hook7": (0x2001CC, 0xEB, 0xEBFFFD04),   # bl 0x1ff5e4
         ".hook8": (0x42BC9C, 0xEB, 0xEBFFFE46),   # bl 0x42b5bc
         ".hook9": (0x42B758, 0xEB, 0xEBFFE17B),   # bl 0x423d4c
         ".hook10": (0x429D48, 0xEB, 0xEBFAC632),  # bl 0x2db618
         ".hook11": (0x429DAC, 0xEB, 0xEDDF0AAF),  # vldr s1, =60.0
         ".hook12": (0x428070, 0xEB, 0xED9F1A51),  # vldr s2, =60.0
         ".hook13": (0x17CADC, 0xEB, 0xED9F0A76),  # vldr s0, =3600.0
         ".hook14": (0x45B9B0, 0xEB, 0xEBFA8E97),  # bl 0x2ff414
         ".hook15": (0x45B9D4, 0xEB, 0xEBFA8E8E),   # bl 0x2ff414
         ".hook16": (0x2FD66C, 0xEB, 0xEBFAECCB),  # bl 0x1b89a0
         ".hook17": (0x3B79A0, 0xEB, 0xEBFC9638),  # bl 0x2dd288
         ".hook18": (0x1E61CC, 0xEB, 0xEBFFFDD3),  # bl 0x1e5920
         ".hook19": (0x23C68C, 0xEA, 0xEE006A10),  # vmov s0, r6
         ".hook20": (0x23C7FC, 0xEA, 0xEE006A10),  # vmov s0, r6
         ".hook21": (0x221880, 0xEB, 0xE5D41029),  # ldrb r1, [r4, #0x29]
         ".hook22": (0x221910, 0xEB, 0xE5D41029),  # ldrb r1, [r4, #0x29]
         ".hook23": (0x1E61D0, 0xEB, 0xE599006C),  # ldr r0, [r9, #0x6c]
         ".hook24": (0x421B40, 0xEA, 0xE3510012),  # the Options menu's functions, see FREED: value of a row
         ".hook25": (0x422734, 0xEA, 0xE92D4010),  # up
         ".hook26": (0x422E54, 0xEA, 0xE92D4070),  # down
         ".hook27": (0x422F74, 0xEA, 0xE92D4010),  # left
         ".hook28": (0x42303C, 0xEA, 0xE92D4010),  # anything changed?
         ".hook29": (0x423188, 0xEA, 0xE92D4010),  # right
         ".hook30": (0x264C04, 0xEA, 0xE92D4FF0),  # draw the rows
         ".hook31": (0x4222DC, 0xEB, 0xEBFB2291),  # bl 0x2ead28
         ".hook32": (0x422C38, 0xEB, 0xEBF9AE5F),  # bl 0x28e5bc
         ".hook33": (0x422E00, 0xEB, 0xEBF9077F),  # bl 0x264c04
         ".hook34": (0x2858F4, 0xEB, 0xED840A17),  # vstr s0, [r4, #92]
         ".hook35": (0x1B2C04, 0xEB, 0xEB04A9BF),  # bl 0x2dd308
         ".hook36": (0x1B5450, 0xEB, 0xEB049FAC),  # bl 0x2dd308
         ".hook37": (0x1E6790, 0xEB, 0xEB03DADC),  # bl 0x2dd308
         ".hook38": (0x34EF24, 0xEB, 0xEBFF1A79),  # bl 0x315910
         ".hook39": (0x350490, 0xEB, 0xE5D402C0),  # ldrb r0, [r4, #0x2c0]
         ".hook40": (0x350D84, 0xEB, 0xE5D402C0),  # ldrb r0, [r4, #0x2c0]
         ".hook41": (0x34A328, 0xEB, 0xEBFFF1C6),  # bl 0x346a48
         ".hook42": (0x2DD4B0, 0xEB, 0xEB019632),  # bl 0x342d80
         ".hook43": (0x24DAE4, 0xEB, 0xEB0578D8),  # bl 0x3abe4c
         ".hook44": (0x1F7184, 0xEB, 0xE5950084),  # ldr r0, [r5, #0x84]
         ".hook45": (0x24DB18, 0xEB, 0xEBFFBE1E),  # bl 0x23d398
         ".hook46": (0x1F9BF8, 0xEA, 0xE28DD014),  # add sp, sp, #20
         ".hook47": (0x1AD9F0, 0xEB, 0xEB0A1D49),  # bl 0x434f1c
         ".hook48": (0x435794, 0xEB, 0xE320F000),  # nop
         ".hook49": (0x1B5D9C, 0xEB, 0xEB01605E),   # bl 0x20df1c
         ".hook50": (0x450A18, 0xEA, 0xE8BD8010),  # pop {r4, pc}
         ".hook51": (0x280EC8, 0xEA, 0xE92D41F0),  # push {r4, r5, r6, r7, r8, lr}
         ".hook52": (0x2EFFF0, 0xEB, 0xE5D50045),  # ldrb r0, [r5, #0x45]
         ".hook53": (0x2F1284, 0xEB, 0xE5D40560),  # ldrb r0, [r4, #0x560]
         ".hook54": (0x172CE0, 0xEA, 0xE28DD040),  # add sp, sp, #64
         ".hook55": (0x2C2CE4, 0xEA, 0xE92D47F0),  # push {r4-r10, lr}
         ".hook56": (0x2C2CA8, 0xEA, 0xE0802081),  # add r2, r0, r1, lsl #1
         ".hook57": (0x29D47C, 0xEB, 0xE1D500BC),  # ldrh r0, [r5, #12]
         ".hook58": (0x202964, 0xEB, 0xE6FF0070),  # uxth r0, r0
         ".hook59": (0x1E9C68, 0xEB, 0xE3100C02),  # tst r0, #0x200
         ".hook60": (0x2D80D0, 0xEA, 0xE92D4FF0),  # push {r4-r11, lr}
         ".hook61": (0x2E77FC, 0xEA, 0xE92D4FF0),  # push {r4-r11, lr}
         ".hook62": (0x166F08, 0xEA, 0xEAFFC432),  # b 0x157fd8
         ".hook63": (0x290C2C, 0xEB, 0xE1D801B8),  # ldrh r0, [r8, #24]
         ".hook64": (0x42539C, 0xEB, 0xEBFB1F6F),  # bl 0x2ed160
         ".hook65": (0x1EB1E4, 0xEB, 0xEB04B952),  # bl 0x319734
         ".hook66": (0x1E9EA4, 0xEB, 0xEB03A36B),  # bl 0x2d2c58
         ".hook67": (0x1EB51C, 0xEB, 0xEB0383FE),  # bl 0x2cc51c
         ".hook68": (0x439C54, 0xEB, 0xEBFF27C0),  # bl 0x403b5c
         ".hook69": (0x262030, 0xEB, 0xEB068D68),  # bl 0x4055d8
         ".hook70": (0x43C89C, 0xEA, 0xEAFFFD27),  # b 0x43bd40
         ".hook71": (0x348F70, 0xEB, 0xE59B0000)}  # ldr r0, [r11]
# the rest of the functions that difficulty.c replaces: their first instruction is a hook, the space behind it is free
FREED = [(0x421B44, 0x4222A0), (0x422738, 0x422858), (0x422E58, 0x422F74), (0x422F78, 0x42303C), (0x423040, 0x423188), (0x42318C, 0x423270), (0x264C08, 0x264F78),
         # the Collection's rows for tokens, which are gone (see VALUES): the draw, buttons and texts of these rows, the amiibo reader
         (0x22A0DC, 0x22A310), (0x22ACF8, 0x22AD20), (0x22AD6C, 0x22AE38), (0x22AE40, 0x22AE64), (0x22AE74, 0x22B3CC), (0x22A57C, 0x22A74C),
         # what only the reader and those rows called: start and stop of the reader, its icon, a mutex, the token count
         (0x3C36E8, 0x3C3954), (0x15BAB8, 0x15BCE0), (0x15B56C, 0x15B5AC), (0x3BFF8C, 0x3C0000), (0x2B8E04, 0x2B8E94), (0x1DE0BC, 0x1DE148), (0x16795C, 0x1679EC)]
VALUES = {0x428B04: ("<I", 0xE3A04008, 0xE3A04007),  # icon of the current quest on the mini-map: 8 (empty) -> 7 (flag)
          0x4A8C7C: ("<3f", (-0.2, 1.81, -260.26), (-0.2666, 1.0796, -185.9)),       # arrow to the next destination: 16 pixels
          0x4A8C88: ("<3f", (-0.18, 1.76, -338.3), (-0.2592, 1.05, -241.64)),        # lower, 1.4 times as big, a little left
          0x428078: ("<I", 0xEDDF0A50, 0xEE610A01),  # with .hook12: vldr s1, =3600.0 -> vmul.f32 s1, s2, s2
          0x49C19C: ("<I", 0x44CCA4, 0x453650),      # the mini-map's place among the panels of the bottom screen: 0 (like all
                                                     # others, the last one loaded comes on top) -> -1, behind them
          0x221884: ("<I", 0xEDDF1A13, 0xEA000009),      # with .hook21: b 0x2218b0
          0x221914: ("<I", 0xEDDF0A0C, 0xE8BD8010),      # with .hook22: pop {r4, pc}
          0x1F4764: ("<I", 0x0A00001B, 0xEA00001B),      # left and right pick the party in the order of the panels: beq -> b 0x1f47d8
          0x4CE20A: ("<H", 0, 96),                   # Quest Log button hints: add row 96 of MNU_kyeassign
          **{a: ("<H", 0, 36) for a in (0x4CE016, 0x4CE024, 0x4CE030, 0x4CE040,
                                         0x4CE06A, 0x4CE076, 0x4CE086, 0x4CE092)},   # the lists of gear: add row 36, ZL (src/look.c)
          **{a: ("<H", 57, 39) for a in (0x4CDFDA, 0x4CDFE8, 0x4CE012, 0x4CE066, 0x4CE082)},                    # and in both row 39, a shorter "Change Character"
          **{a: ("<H", 0, 38) for a in (0x4CDFDE, 0x4CDFEC, 0x4CDFFA, 0x4CE006)},   # the parts of the body: add row 38, ZL (src/best_gear.c)
          # In Italian and French the game has shorter lists for these screens, without "Select". Everything fits now, so they get all four
          **{at+2*k: ("<H", *v) for at, old, new in ((0x4CE55E, (57, 58, 0, 0), (55, 39, 58, 38)), (0x4CE596, (57, 59, 0, 0), (55, 39, 59, 36)),
                                                    (0x4CE5A4, (57, 84, 0, 0), (55, 39, 84, 36))) for k, v in enumerate(zip(old, new))}}
# The Collection: everything the story has released so far is open, without tokens
NOP = 0xE1A00000
VALUES |= {0x2BA064: ("<I", 0xE1D000D1, 0xE1D000D0),  # "is it unlocked?" reads what "is it available?" does; saves stay as they are
           0x48C684: ("<I", 6, 2),                    # rows of its menu: Model Viewer, Jukebox
           0x22D174: ("<I", 0xEB034999, 0xE28F0F4F),  # texts of the other four rows: bl get_text -> add r0, pc, ... = empty
           0x22D180: ("<I", 0xEB034996, 0xE28F0E13),
           0x22D18C: ("<I", 0xEB034993, 0xE28F0F49),
           0x22D198: ("<I", 0xEB034990, 0xE28F0F46),
           0x2299F8: ("<f", 23, 23-4*23),             # menu window: so much higher than in the layout, four rows less
           0x2299FC: ("<f", 11.5, 11.5-2*23),         # and so much lower: its top stays in place
           0x229A00: ("<f", 40, 40-2*30),             # the same for the status window, two rows less
           0x229A10: ("<f", 20, 20-30),
           0x229B34: ("<I", 0xEB035729, 0xE24F0C01),  # text "Tokens" -> empty
           0x22961C: ("16s", b"mgi_pic_win0_00", b"pic_win01_04"),      # hides the bar behind it, instead of showing the next
           0x229494: ("<I", 0xE3811001, NOP), 0x2294C0: ("<I", 0xE3811001, NOP), 0x2294E8: ("<I", 0xE3811001, NOP), 0x229654: ("<I", 0xE3811001, NOP),
           0x22ACF4: ("<I", 0x0A000009, 0xEA000009),  # its page is always the menu: beq -> b 0x22ad20
           0x22AD68: ("<I", 0x0AFFFF2A, 0xEAFFFF2A),  # rows after the Jukebox: beq -> b 0x22aa18
           0x22C560: ("<I", 0xABFFF805, NOP)}  # the amiibo reader: never called
VALUES[0x36F57C] = ("<I", 0xE1D404B0, 0xE5D40040)     # blue orbs have sparks, those of src/needed_items.c too: ldrh r0, [r4, #64] -> ldrb
VALUES[0x406B44] = ("<I", 0xE594207C, 0xE1D429B4)     # the icon of a heart-to-heart is named after its spot, for src/area_map.c: ldr r2, [r4, #124] -> ldrh r2, [r4, #148]
VALUES[0x1F9C64] = ("<I", 0xE3A02BFB, 0xE3A02A4E)     # memory for the enemies' HP gauges: 257024 -> 319488, for src/status_timers.c
# Colours that the program itself gives to the menus (see tools/menu_look.py): one "mov" for each red, green and blue
BLUE = {  # (before, after): addresses
    ((26, 67, 83), (22, 46, 92)): ((0x469D94, 0x469D8C, 0x469D80), (0x469214, 0x46920C, 0x469200),),
    ((196, 232, 235), (168, 202, 244)): ((0x469DB4, 0x469DAC, 0x469DA0), (0x469E2C, 0x469E24, 0x469E1C), (0x469234, 0x46922C, 0x469220),),
    ((61, 104, 120), (38, 72, 120)): ((0x469E0C, 0x469E00, 0x469DE0),),
    ((33, 28, 21), (6, 13, 34)): ((0x4672B8, 0x4672AC, 0x46728C),),
    ((181, 177, 171), (46, 84, 138)): ((0x4672E8, 0x4672E0, 0x4672D8), (0x467330, 0x467328, 0x467320), (0x4673A8, 0x4673BC, 0x4673B4), (0x467408, 0x467400, 0x4673F8), (0x467494, 0x46748C, 0x467484),),
    ((33, 30, 21), (6, 13, 34)): ((0x46730C, 0x467304, 0x4672FC), (0x467474, 0x46746C, 0x467464),),
    ((23, 33, 21), (6, 13, 34)): ((0x467354, 0x46734C, 0x467344),),
    ((179, 175, 151), (46, 84, 138)): ((0x467378, 0x467370, 0x467368),),
    ((28, 36, 45), (6, 13, 34)): ((0x46739C, 0x467390, 0x467388),),
    ((28, 32, 49), (6, 13, 34)): ((0x4673E4, 0x4673DC, 0x4673D4),),
    ((28, 44, 26), (6, 13, 34)): ((0x46742C, 0x467424, 0x46741C),),
    ((229, 234, 222), (46, 84, 138)): ((0x467450, 0x467448, 0x467440),)}
for (was, now), places in BLUE.items():
    for place in places:
        for a, x, y in zip(place, was, now): VALUES[a] = ("<B", x, y)          # the number is the lowest byte of the instruction
VALUES[0x100044] = ("<I", 0x6B7770, 0x6B8000)  # the game clears its variables when it starts: now up to the end of that page,
                                                 # where the mod keeps its own
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
orig = open(sys.argv[1], "rb").read(); V = version.Version(orig); print("game version", V.name)
TEXT_END = V.text_end; CAVE_END = 0x479000       # zero padding after the program's code
CAVE = TEXT_END+512                              # Luma3DS copies its own LayeredFS code (about 276 bytes) to TEXT_END after
                                                 # applying code.ips, so the first 512 bytes stay free
# all addresses above are those of version 1.0.0: turn them into those of this version
HOOKS = {s: (V.place(a), op, V.word(a, was)) for s, (a, op, was) in HOOKS.items()}; FREED = [V.span(*x) for x in FREED]
VALUES = {V.place(a): (f, V.word(a, was), V.word(a, v)) if f == "<I" else (f, was, v) for a, (f, was, v) in VALUES.items()}
for a, n, crc, keep, text in texts.COLLECTION:
    a = V.place(a); old = orig[a-BASE:a-BASE+n]; text = old[:keep]+text.encode()
    assert zlib.crc32(old) == crc and len(text) <= n, hex(a); VALUES[a] = (f"{n+1}s", old, text)
def target(b, a): w = struct.unpack_from("<I", b, a-BASE)[0] & 0xFFFFFF; return a+8+(((w ^ 0x800000)-0x800000) << 2)
for s, (a, _, was) in HOOKS.items():
    assert struct.unpack_from("<I", orig, a-BASE)[0] == was, f"{s}: not the expected code"
values = lambda f, v: struct.pack(f, *(v if type(v) is tuple else (v,)))
for a, (f, was, _) in VALUES.items(): assert orig[a-BASE:a-BASE+struct.calcsize(f)] == values(f, was), hex(a)
t = tempfile.mkdtemp(); run = lambda *a: subprocess.run(a, check=True); out = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
areas, asm, table, report = startup.space(orig, 19300, TEXT_END, 8); print(report); new = bytearray(orig); patches = []
def put(a, d): patches.append((a-BASE, bytes(d))); new[a-BASE:a-BASE+len(d)] = d
def refers(a, w):                                # the address inside the program that an instruction or number means, if any
    off = w & 0xfff if w >> 23 & 1 else -(w & 0xfff)
    if (w >> 25 & 7) == 5: return a+8+(((w & 0xffffff) ^ 0x800000)-0x800000)*4
    if (w & 0x0F3F0000) == 0x051F0000: return a+8+off
    if (w & 0x0F3F0000) == 0x0D1F0000: return a+8+(4*(w & 255) if w >> 23 & 1 else -4*(w & 255))
    if (w & 0x0F7F0090) == 0x015F0090: o = (w & 15) | (w >> 4 & 0xF0); return a+8+(o if w >> 23 & 1 else -o)
    if (w & 0x0FEF0000) in (0x028F0000, 0x024F0000): return a+8+(startup.ror(w) if w >> 23 & 1 else -startup.ror(w))
gone = lambda a: any(lo <= a < hi for lo, hi in FREED); entry = {a for a, _, _ in HOOKS.values()}
kept = bytearray(orig)
for a, (f, _, v) in VALUES.items(): kept[a-BASE:a-BASE+struct.calcsize(f)] = values(f, v)
for i, w in enumerate(struct.unpack(f"<{len(kept)//4}I", kept[:len(kept)//4*4])):      # nothing that stays may use the freed space
    a = BASE+4*i
    if gone(a) or a in entry: continue
    assert not gone(w & ~3) or a == V.place(0x25918C), f"{a:#x} holds {w:#x}"      # there it is an instruction: subeq r2, r2, r0
    if a < TEXT_END: to = refers(a, w); assert to is None or not gone(to), f"{a:#x} uses {to:#x}"
areas += FREED
for a, b in areas: new[a-BASE:b-BASE] = bytes(b-a)
areas.append((CAVE, CAVE_END)); assert not any(orig[CAVE-BASE:CAVE_END-BASE])
open(os.path.join(t, "startup.s"), "w").write(asm); objs, parts = [], []
C = "-Oz -mfpu=vfpv2 -mfloat-abi=hard -ffreestanding -fno-builtin -ffunction-sections -fdata-sections -fno-unwind-tables -fno-asynchronous-unwind-tables -fno-ident -Wall -Werror -Wno-incompatible-library-redeclaration".split()
for src in sorted(glob.glob(os.path.join(here, "src", "*.s"))+glob.glob(os.path.join(here, "src", "*.c")))+[os.path.join(t, "startup.s")]:
    name = os.path.basename(src)+".o"; o = os.path.join(t, name); objs.append(o)
    if src.endswith(".s") and V.name != "EUR 1.0.0": s = V.source(open(src, encoding="utf-8").read()); src = os.path.join(t, os.path.basename(src)); open(src, "w", encoding="utf-8").write(s)
    run(LLVM+r"\clang.exe", "--target=armv6k-none-eabi", *(C if src.endswith(".c") else []), "-c", src, "-o", o)
    for s, n in re.findall(r"^\s*\d+ (\.\S+)\s+([0-9a-f]{8})\s+\S+\s+(?:TEXT|DATA)", out(LLVM+r"\llvm-objdump.exe", "-h", o), re.M):
        if s not in HOOKS and int(n, 16) and not s.startswith(".ARM"): parts.append((int(n, 16)+3 & ~3, name, s))
def fill(size, pieces):                         # -> the pieces that together come closest to this size, and the others; the first ones count more
    way = {0: None}
    for i, (n, _, _) in enumerate(pieces):
        for t in [t for t in way if t+n <= size and t+n not in way]: way[t+n] = (t, i)
        if size in way: break
    t = max(way); got = []
    while t: t, i = way[t]; got.append(i)
    return [pieces[i] for i in got], [p for i, p in enumerate(pieces) if i not in got]
def pack():                                      # the small areas first; then a few areas at a time are emptied and filled anew, until everything has its place
    mix = random.Random(1); left = sorted(parts, reverse=True); found = {}; size = dict((a, b-a) for a, b in areas)
    print("free places", sum(size.values()), "bytes, code", sum(n for n, _, _ in parts))
    for a in sorted(size, key=size.get): found[a], left = fill(size[a], left)
    def worth(at, out, some=None):                # few pieces without a place, and large gaps instead of many small ones
        return -sum(p[0]**2 for p in out), sum((size[a]-sum(p[0] for p in at[a]))**2 for a in some or at)
    for _ in range(40000):
        if not left: break
        some = mix.sample(sorted(size), mix.choice((2, 3, 3, 4, 5))); pool = left+[p for a in some for p in found[a]]; mix.shuffle(pool)
        if mix.random() < .5: pool.sort(reverse=True)
        new = {}
        for a in some: new[a], pool = fill(size[a], pool)
        if worth(new, pool) >= worth(found, left, some): left = pool; found.update(new)
    assert not left, f"no room for {left}"
    room = []; numbers = set()                   # numbers = places of texts and tables: no instructions, whatever they look like
    for a, b in areas:
        at = a
        for n, _, s in found[a]:
            if s.startswith(".rodata"): numbers |= set(range(at, at+n))
            at += n
        room.append((at, b, [f"*{name}({s})" for _, name, s in found[a]]))
    return room, numbers
room, numbers = pack()
e = os.path.join(t, "a.elf"); ld = os.path.join(t, "l.ld"); PLACES = {**{s: a for s, (a, _, _) in HOOKS.items()}, **{f".area{k}": areas[k][0] for k, r in enumerate(room) if r[2]}}
secs = "\n".join(f"  {s} {a:#x} : SUBALIGN(4) {{ {' '.join(x+' . = ALIGN(4);' for x in room[int(s[5:])][2]) if s.startswith('.area') else f'*({s})'} }}" for s, a in sorted(PLACES.items(), key=lambda x: x[1]))
funcs = V.source(open(os.path.join(here, "src", "game_functions_eur.ld")).read())
open(ld, "w").write(funcs + f"SECTIONS {{\n{secs}\n  /DISCARD/ : {{ *(.ARM.*) *(.comment) }}\n}}\n")
run(LLVM+r"\ld.lld.exe", "-O0", "-T", ld, *objs, "-o", e)
code = []
for s, a in PLACES.items():
    b = os.path.join(t, s[1:]+".bin"); run(LLVM+r"\llvm-objcopy.exe", "-O", "binary", "-j", s, e, b); d = open(b, "rb").read()
    if s in HOOKS: assert len(d) == 4
    else: lo, hi = areas[int(s[5:])]; assert a == lo and a+len(d) <= hi, s; code.append((a, a+len(d)))
    put(a, d)
mine = lambda a: any(lo <= a < hi for lo, hi in code)
for a, (f, _, v) in VALUES.items(): put(a, values(f, v))
assert sum(b-a for a, b in code) == sum(n for n, _, _ in parts)
names = {n: int(a, 16) for a, n in re.findall(r"^([0-9a-f]+) \w (\w+)$", out(LLVM+r"\llvm-nm.exe", e), re.M)}
for a, d in table(names["startup_copies"], names["startup_nothing"]): put(a, d)
for s, (a, op, _) in HOOKS.items(): assert new[a-BASE+3] == op and mine(target(new, a)), s; print(f"{s} {a:#x} -> {target(new, a):#x}")
# every branch in the new code must stay inside it or land on a listed game function
numbers |= set(range(names["startup_lists"], names["startup_lists"]+4*(2*asm.count(".section .rodata.startup")+1)))
known = {int(x, 16) for x in re.findall(r"=\s*(0x[0-9a-f]+);", funcs)}; calls = 0
for s in PLACES:
    if s in HOOKS: continue
    listing = out(LLVM+r"\llvm-objdump.exe", "-d", "--triple=armv6k", "--mattr=+vfp2", "--no-show-raw-insn", "-j", s, e)
    for a, op, d in re.findall(r"^\s*([0-9a-f]+):\s+(b\w*)\s+0x([0-9a-f]+)", listing, re.M):
        if int(a, 16) in numbers: continue
        d = int(d, 16); assert d in known or mine(d), f"{op} at {a} goes to {d:#x}"; calls += d in known
    for a in re.findall(r"^\s*([0-9a-f]+):\s+<unknown>", listing, re.M):      # only texts may not decode
        assert all(c == 0 or 32 <= c < 127 for c in new[int(a, 16)-BASE:int(a, 16)-BASE+4]) or names["setting_at"] <= int(a, 16) < names["setting_at"]+24 or int(a, 16) in numbers, a
print("calls into the game checked:", calls); assert calls > 30
assert not any(new[TEXT_END-BASE:CAVE-BASE]), "space for Luma3DS is not free"
assert len(new) == len(orig) and all(o != 0x454F46 for o, _ in patches)
print(f"new code {sum(b-a for a, b in code)} bytes, room left:", sorted((b-a for a, b, _ in room), reverse=True), "in all", sum(b-a for a, b, _ in room)); b, a = max((b-a, a) for a, b, _ in room); print(f"largest free place {a:#x}, {b} bytes")
def differ(o, d):                                # only what differs from the game: 8 or more bytes that stay as they are divide a patch
    R = []; same = 0; at = None
    for i, x in enumerate(d):
        if x != orig[o+i]:
            if at is None or same >= 8:
                if at is not None: R.append((o+at, d[at:i-same]))
                at = i
            same = 0
        else: same += 1
    return R+[(o+at, d[at:len(d)-same])] if at is not None else R
full = patches; patches = [x for o, d in full for x in differ(o, d)]; assert all(o != 0x454F46 for o, _ in patches)
ips = b"PATCH" + b"".join(struct.pack(">I", o)[1:] + struct.pack(">H", len(d)) + d for o, d in sorted(patches)) + b"EOF"
os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True); open(sys.argv[2], "wb").write(ips); print("wrote code.ips", len(ips), "bytes")
test = bytearray(orig)                           # what a loader makes of it; the emptied areas keep their old bytes, nothing runs them
for o, d in patches: test[o:o+len(d)] = d
whole = bytearray(orig)
for o, d in full: whole[o:o+len(d)] = d
assert test == whole
if len(sys.argv) > 3: open(sys.argv[3], "wb").write(test)
