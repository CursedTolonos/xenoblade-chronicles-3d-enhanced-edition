"""The versions of the game: 1.0.0 (cartridge or download without an update) and update 1.1.0 (v1040), European and American.

The sources and build_code.py name every place in the program by its address in the European 1.0.0. The update moves code around,
but not the read-only data and the variables. place() turns such an address into the one of the version that is being patched. It
stops at the places that the update rewrote (title screen, saving, sound buffers), because a patch must not touch them blindly.

The American versions are the European ones with 16 bytes less of code at one place, somewhere in USA_GAP: everything before it is at
the same address, everything behind it 16 bytes earlier. The mod uses nothing in between. The update moves both alike."""
import bisect, hashlib, re, struct
BASE = 0x100000
KNOWN = {"a2008a7519ed6319b5a9b96c0686ea70421d235a4ab95736359f5179aa6e746a": "EUR 1.0.0",
         "107f288b19517a75133a5faab6e97d0f70c93fb1b4b5d88d4c740f8ee1593df0": "EUR 1.1.0",
         "66fd4c9f09b61545013c19e9fd544c309d0bc989bd0720b652f07cea087c6aa5": "USA 1.0.0",
         "073309046977644baef2b11c6fb21eb0a85d97dae9542abdb41e0274979430a6": "USA 1.1.0"}
TEXT_ENDS = {"EUR 1.0.0": 0x478524, "EUR 1.1.0": 0x47880C, "USA 1.0.0": 0x478514, "USA 1.1.0": 0x4787FC}   # end of the program's code; the read-only data starts at 0x479000 in all
USA_GAP = 0x31AA10, 0x342D80                                # in the European 1.0.0
# European 1.1.0: address in 1.0.0, address in 1.1.0, size of a stretch of code that is the same in both but for the addresses in it
SAME = """
0x100000 0x100000 0x5b7c0  0x15b7e8 0x15b7c0 0x2150  0x15d954 0x15d910 0xad2c  0x1686b0 0x16866c 0x38
0x1686ec 0x1686a8 0x34  0x168740 0x1686fc 0x9c  0x1687f4 0x1687b0 0x3c  0x168834 0x1687f0 0x8c
0x1688c4 0x168880 0x30  0x1688f8 0x1688b4 0x5c  0x168968 0x168924 0x48  0x1689e0 0x16899c 0x38
0x168a2c 0x1689e8 0x5b7c  0x16e670 0x16e62c 0x44  0x16e6d4 0x16e690 0x68  0x16e75c 0x16e718 0x50
0x16e7b4 0x16e860 0xf8  0x16e8d0 0x16e9a0 0x64  0x16e968 0x16ea38 0x64  0x16e9d4 0x16eaa4 0x40
0x16ea18 0x16eae8 0x60  0x16ea7c 0x16eb4c 0x70624  0x1df0a4 0x1df174 0x1e4  0x1df28c 0x1df35c 0x348
0x1df5d8 0x1df6a8 0xe8  0x1df6c4 0x1df794 0x8b86c  0x26af30 0x26b094 0x2d4  0x26b204 0x26b430 0xdef0
0x2790f8 0x279320 0x562ac  0x2cf3a8 0x2cf5d0 0x230  0x2cf5d8 0x2cf86c 0x289c  0x2d1e78 0x2d210c 0x116e4
0x2e3560 0x2e37f0 0x6f0c  0x2ea46c 0x2ea718 0x13bec  0x2fe05c 0x2fe308 0x6240  0x30429c 0x304570 0x130c8
0x317368 0x31763c 0x120c  0x318578 0x31884c 0x81a4  0x320720 0x3209f0 0xa6eb8  0x3c75fc 0x3c78cc 0x6c
0x3c76d0 0x3c79a0 0x4c  0x3c77e4 0x3c7ab0 0x80  0x3c7904 0x3c7bcc 0x40  0x3c7950 0x3c7c18 0x124
0x3c7a78 0x3c7d40 0x34  0x3c7ab0 0x3c7d78 0x90  0x3c7d74 0x3c8030 0x32488  0x3fa290 0x3fa4b8 0x738
0x3fa9c8 0x3fad10 0x1539c  0x40fd68 0x4100b0 0x40  0x40fdb8 0x410100 0x58  0x40fe2c 0x410174 0x78
0x40fed0 0x410218 0x34  0x40ff3c 0x410284 0x5c  0x40ffa0 0x4102e8 0x54  0x40fff8 0x41035c 0xc8
0x4100d0 0x410434 0x5c  0x410134 0x410498 0x4c  0x4101a8 0x41055c 0x150  0x4102fc 0x4106b0 0x3c
0x41033c 0x4106f0 0x5c  0x41039c 0x410750 0xb8  0x4104c0 0x410874 0x64  0x410528 0x4108dc 0xac
0x4105e4 0x410998 0x44  0x410650 0x410a04 0x88  0x4106e8 0x410a9c 0x5c  0x41074c 0x410b00 0xb4
0x410804 0x410bb8 0x14c  0x41098c 0x410d40 0x1ccd8  0x42d668 0x42da18 0x1bb94  0x449240 0x4495f0 0x1bfc
0x44ae40 0x44b1f0 0x8a8  0x44b6ec 0x44ba9c 0x258  0x44b948 0x44bcf8 0x1b0  0x44bafc 0x44beac 0xdd8c
0x45988c 0x459c3c 0xbd8  0x45a468 0x45a818 0x1dfc  0x45c268 0x45c618 0xc9c  0x45cf24 0x45d2d4 0x18b0c
0x475af8 0x475de0 0x2a2c
"""
R = [int(x, 16) for x in SAME.split()]; R = list(zip(R[::3], R[1::3], R[2::3])); STARTS = [r[0] for r in R]
class Version:
    def __init__(self, code):
        h = hashlib.sha256(code).hexdigest(); assert h in KNOWN, "this is no known version of the game's program (SHA-256 "+h+")"
        self.name = KNOWN[h]; self.text_end = TEXT_ENDS[self.name]
    def place(self, a):
        if not BASE <= a < TEXT_ENDS["EUR 1.0.0"]: return a
        less = 0
        if self.name.startswith("USA"): assert not USA_GAP[0] <= a < USA_GAP[1], f"{a:#x} may be different in the American game"; less = 16 if a >= USA_GAP[1] else 0
        if self.name.endswith("1.0.0"): return a-less
        lo, to, n = R[bisect.bisect_right(STARTS, a)-1]; assert lo <= a < lo+n, f"{a:#x} was changed by the update"
        return a-lo+to-less
    def span(self, lo, hi):                      # a range that has to stay in one piece
        a = self.place(lo); assert self.place(hi-4) == a+hi-4-lo, f"{lo:#x} to {hi:#x} is split by the update"
        return a, a+hi-lo
    def word(self, at, w):                       # an instruction or a number at the address `at` of 1.0.0, as this version has it
        if (w >> 25 & 7) == 5 and w >> 28 != 15:                    # a jump: its distance changes
            t = self.place(at+8+(((w & 0xffffff) ^ 0x800000)-0x800000)*4); return w & 0xff000000 | (t-self.place(at)-8 >> 2 & 0xffffff)
        return self.place(w)
    def source(self, text):                      # addresses in an assembler source or a linker script, not in its comments
        def line(s):
            code, mark, rest = s.partition("@"); return re.sub(r"\b0x[0-9a-fA-F]{6}\b", lambda m: f"{self.place(int(m.group(), 16)):#x}", code)+mark+rest
        return "\n".join(map(line, text.split("\n")))
