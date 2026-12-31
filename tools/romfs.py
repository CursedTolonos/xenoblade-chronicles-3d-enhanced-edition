"""Read files straight out of the player's decrypted copy of the game, without unpacking it all: .3ds and .cci (cartridge), .cxi and .app
(the program alone) or .cia (from the eShop). GameError says in plain words what is wrong with a file."""
import os, struct
# title ID -> region, its name, the folders of its languages. The ID of an update has 0x0004000E in front
GAMES = {0x000400000F700200: ("EUR", "European", ("en", "fr", "de", "it", "sp")), 0x000400000F700100: ("USA", "American", ("en", "fr", "sp"))}
class GameError(Exception): pass
class RomFS:
    def __init__(self, path):
        self.f = open(path, "rb"); size = os.path.getsize(path); h = self.rd(0, 0x200)
        if h[0x100:0x104] == b"NCSD": self.p = struct.unpack("<I", h[0x120:0x124])[0]*0x200
        elif h[0x100:0x104] == b"NCCH": self.p = 0
        elif h[:4] == b"\x20\x20\0\0":                          # .cia: certificates, ticket and list of contents come first, each rounded up to 64 bytes
            self.p = sum(-(-n//64)*64 for n in struct.unpack("<I4x3I", h[:20]))
            if self.rd(self.p+0x100, 4) != b"NCCH": raise GameError("This .cia file is encrypted. Dump the game again as a decrypted file.")
        else: raise GameError("This is not a 3DS game file. It must be a .3ds, .cci, .cxi, .app or .cia file.")
        n = self.rd(self.p, 0x200)
        if n[0x100:0x104] != b"NCCH": raise GameError("This file is damaged: its header is not where it should be.")
        title = struct.unpack("<Q", n[0x118:0x120])[0]
        if title & ~0xE00000000 in GAMES and title not in GAMES: raise GameError("This is only the update. The patcher needs the game itself.")
        if title not in GAMES: raise GameError(f"This is not the European or American version of Xenoblade Chronicles 3D.\nIts title ID is {title:016X}, but it must be "+" or ".join(f"{g:016X}" for g in GAMES)+".")
        self.title = title; self.region, self.region_name, self.langs = GAMES[title]
        if size < self.p+struct.unpack("<I", n[0x104:0x108])[0]*0x200: raise GameError("This file is incomplete: its end is missing. Dump or copy the game again.")
        iv = self.p + struct.unpack("<I", n[0x1B0:0x1B4])[0]*0x200
        if self.rd(iv, 4) != b"IVFC": raise GameError("This file is encrypted. Dump the game again as a decrypted file.")
        self.l3 = iv + 0x1000
        hd = struct.unpack("<10I", self.rd(self.l3, 0x28)); assert hd[0] == 0x28
        self.dm = self.rd(self.l3+hd[3], hd[4]); self.fm = self.rd(self.l3+hd[7], hd[8]); self.data = self.l3+hd[9]
        self.files = {}; self._walk(0, "")
    def rd(self, o, n):
        self.f.seek(o); return self.f.read(n)
    def _walk(self, d, path):
        stack = [(d, path)]
        while stack:
            d, path = stack.pop()
            _, _, child, file, _, nl = struct.unpack("<6I", self.dm[d:d+24])
            name = self.dm[d+24:d+24+nl].decode("utf-16le"); here = f"{path}{name}/" if name else path
            while file != 0xFFFFFFFF:
                _, sib, off, size, _, nl = struct.unpack("<IIQQII", self.fm[file:file+32])
                self.files[here + self.fm[file+32:file+32+nl].decode("utf-16le")] = (self.data+off, size); file = sib
            while child != 0xFFFFFFFF:
                stack.append((child, here)); child = struct.unpack("<I", self.dm[child+4:child+8])[0]
    def read(self, name, off=0, n=None):
        o, s = self.files[name]; return self.rd(o+off, s-off if n is None else min(n, s-off))
