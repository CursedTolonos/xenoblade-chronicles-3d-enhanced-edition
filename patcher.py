"""Xenoblade Chronicles 3D: Enhanced Edition - makes the mod from your own copy of the game.

Windows: drag your game file onto "Patch my game.bat".   Everywhere: python3 patcher.py GAME
GAME is your own decrypted copy of the European or American game (.3ds, .cci, .cxi, .app or .cia). It is only read, never changed.
The result is the folder "output". This program does not connect to the internet."""
import sys
if sys.version_info < (3, 12): sys.exit("This patcher needs Python 3.12 or newer. You have "+sys.version.split()[0]+".\nGet the newest version from https://www.python.org/downloads/")
import hashlib, os, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "tools")); sys.dont_write_bytecode = True
from romfs import RomFS, GameError
OUT = os.path.join(HERE, "output")

def ask():
    try:
        import tkinter; from tkinter import filedialog
        w = tkinter.Tk(); w.withdraw(); w.attributes("-topmost", True)
        p = filedialog.askopenfilename(parent=w, title="Choose your copy of Xenoblade Chronicles 3D", filetypes=[("3DS game", "*.3ds *.cci *.cxi *.app *.cia"), ("All files", "*")]); w.destroy(); return p
    except Exception: return input("Path of your game file: ").strip().strip("\"'")
def checksum(p):
    with open(p, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()
def look(game):                                  # -> the game, or a GameError that says what is wrong with the file
    if not os.path.isfile(game): raise GameError("There is no such file:\n"+game)
    try: return RomFS(game)
    except GameError: raise
    except Exception as e: raise GameError(f"This file could not be read ({type(e).__name__}: {e}).")

def make(game, out=OUT, say=lambda text: print(text, flush=True)):   # -> the mod's folder and how many files it has. The game's region decides which mod is made
    rom = look(game); TITLE = f"{rom.title:016X}"; MOD = os.path.join(out, "luma", "titles", TITLE); DATA = os.path.join(HERE, "mod", rom.region); CODE = os.path.join(DATA, "code.ips")
    if os.path.isdir(MOD) and set(os.listdir(MOD)) - {"code.ips", "romfs"}: raise GameError("This folder holds something that is not from the patcher. Move it away first:\n"+MOD)
    say(f"This is the {rom.region_name} game, with {len(rom.files)} files. Making the mod for all {len(rom.langs)} languages. This takes a few seconds ...")
    try: os.makedirs(out, exist_ok=True); work = tempfile.mkdtemp(prefix="working-", dir=out)
    except OSError as e: raise GameError(f"Nothing can be saved in this folder ({e.strerror}):\n{out}")
    try:
        new = os.path.join(work, "romfs"); log = os.path.join(out, "log.txt")
        with open(log, "w", encoding="utf-8") as f: bad = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "tools", "build_data.py"), os.path.abspath(game), new], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
        if bad: raise GameError("The mod's files could not be made from this copy. Is it an unchanged copy of the game?\nThe details are in "+log)
        # every file must be the same as in the tested mod
        say("Comparing every file with the tested mod ...")
        with open(os.path.join(DATA, "checksums.txt"), encoding="utf-8") as f: want = {p: h for h, p in (l.split(None, 1) for l in f.read().splitlines() if l)}
        have = {"romfs/"+os.path.relpath(os.path.join(d, x), new).replace(os.sep, "/"): os.path.join(d, x) for d, _, F in os.walk(new) for x in F} | {"code.ips": CODE}
        wrong = sorted(p for p in want.keys() | have.keys() if p not in want or p not in have or checksum(have[p]) != want[p])
        if wrong: raise GameError(f"{len(wrong)} of {len(want)} files are not as they should be. Is it an unchanged copy of the game?\nThe first one: {wrong[0]}")
        shutil.rmtree(MOD, ignore_errors=True); os.makedirs(MOD); shutil.move(new, os.path.join(MOD, "romfs")); shutil.copyfile(CODE, os.path.join(MOD, "code.ips"))
    finally: shutil.rmtree(work, ignore_errors=True)
    os.remove(log); return MOD, len(want)

def main():
    print("Xenoblade Chronicles 3D: Enhanced Edition\n"); game = sys.argv[1] if len(sys.argv) > 1 else ask()
    try:
        if not game: raise GameError("No game file was chosen.")
        print("Game file:", game); mod, n = make(game)
    except GameError as e: print(f"\nERROR\n{e}\n\nNo mod was made."); sys.exit(1)
    print(f"""
DONE. All {n} files are correct.

On a New 3DS or New 2DS with Luma3DS:
  1. If the SD card has a folder  luma/titles/{os.path.basename(mod)}  already, delete it.
  2. Copy the folder  luma  from
       {OUT}
     to the top of the SD card, and let it merge with the "luma" folder there.
  3. Hold SELECT while switching the console on, turn on "Enable game patching", press START.

Update 1.1.0 of the game must be installed. For Azahar, see README.md.""")
if __name__ == "__main__": main()
