"""Xenoblade Chronicles 3D: Enhanced Edition - the builder: a window around patcher.py, for the download on the release page.

One program for the European and the American game: the file that is chosen decides. builder/make_builder.py turns it into a program
that needs no Python. With Python: python3 builder/builder.py. It does not connect to the internet."""
import os, runpy, sys, traceback
ROOT = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if sys.argv[1:3] == ["-I", "-B"]:                # patcher.py and build_data.py start "Python" with a script: in the finished program that is this program itself
    sys.argv = sys.argv[3:]
    try: runpy.run_path(sys.argv[0], run_name="__main__")
    except SystemExit: raise
    except BaseException:
        if sys.stderr: traceback.print_exc()
        sys.exit(1)
    sys.exit()
sys.dont_write_bytecode = True; sys.path.insert(0, ROOT)
import queue, subprocess, threading
import patcher; from romfs import GameError, GAMES
LANGUAGES = dict(en="English", fr="French", de="German", it="Italian", sp="Spanish"); FOLDER = "Xenoblade 3D Enhanced Edition"
import tkinter as tk; from tkinter import filedialog, ttk
BACK, PANEL, GOLD, TEXT, SOFT, RED, GREEN = "#101d3a", "#1a2c54", "#e3bd62", "#eef2fb", "#a9b8d8", "#ff9d8a", "#9be0a8"

class Builder:
    def __init__(self, w):
        self.w = w; self.news = queue.Queue(); self.busy = False; self.game = self.out = self.mod = None; self.chosen_out = False
        w.title("Xenoblade Chronicles 3D: Enhanced Edition - Builder"); w.configure(bg=BACK, padx=28, pady=22); w.resizable(False, False)
        try: w.iconphoto(True, tk.PhotoImage(file=os.path.join(ROOT, "builder", "icon.png")))
        except tk.TclError: pass
        s = ttk.Style(w); s.theme_use("clam"); s.configure("G.Horizontal.TProgressbar", troughcolor=PANEL, background=GOLD, bordercolor=PANEL, lightcolor=GOLD, darkcolor=GOLD)
        self.label("Xenoblade Chronicles 3D", 19, TEXT, True).pack(anchor="w"); self.label("Enhanced Edition - Builder", 13, GOLD).pack(anchor="w", pady=(0, 14))
        self.label("Makes the mod from your own decrypted copy of the European or American game.\nYour game file is only read, never changed.", 10, SOFT).pack(anchor="w", pady=(0, 14))
        self.game_text = self.row("Game file", "Choose ...", self.choose_game, ".3ds, .cci, .cxi, .app or .cia"); self.found = self.label("", 10, SOFT); self.found.pack(anchor="w", pady=(2, 10))
        self.out_text = self.row("Save the mod in", "Change ...", self.choose_out, "a new folder beside your game")
        self.go = self.button(w, "Make the mod", self.start, 12, True); self.go.pack(fill="x", pady=(18, 10)); self.go["state"] = "disabled"
        self.bar = ttk.Progressbar(w, mode="indeterminate", style="G.Horizontal.TProgressbar"); self.say = self.label("", 10, TEXT); self.say.pack(anchor="w")
        self.after = tk.Frame(w, bg=BACK); w.protocol("WM_DELETE_WINDOW", self.close)
    def label(self, text, size, colour, bold=False, parent=None): return tk.Label(parent or self.w, text=text, bg=(parent or self.w)["bg"], fg=colour, font=("Helvetica" if sys.platform != "win32" else "Segoe UI", size, "bold" if bold else "normal"), justify="left", anchor="w", wraplength=560)
    def button(self, parent, text, command, size=10, main=False):       # labels, because macOS gives buttons no colours of their own
        b = tk.Button(parent, text=text, command=command, font=("Helvetica" if sys.platform != "win32" else "Segoe UI", size, "bold" if main else "normal"), relief="flat", bd=0, padx=14, pady=8 if main else 4, cursor="hand2")
        if sys.platform != "darwin": b.configure(bg=GOLD if main else PANEL, fg="#1b1608" if main else TEXT, activebackground="#f0d48b" if main else "#28407a", activeforeground="#1b1608" if main else TEXT, disabledforeground="#7d6d43" if main else SOFT)
        return b
    def row(self, name, action, command, hint):
        self.label(name, 10, GOLD).pack(anchor="w"); f = tk.Frame(self.w, bg=PANEL); f.pack(fill="x", pady=(2, 0)); t = self.label(hint, 10, SOFT, parent=f); t.configure(width=62, padx=10, wraplength=0); t.pack(side="left", fill="x", expand=True)
        self.button(f, action, command).pack(side="right"); return t
    def short(self, p): return p if len(p) <= 66 else p[:22]+" ... "+p[-39:]
    def choose_game(self):
        if self.busy: return
        p = filedialog.askopenfilename(parent=self.w, title="Choose your copy of Xenoblade Chronicles 3D", filetypes=[("3DS game", "*.3ds *.cci *.cxi *.app *.cia"), ("All files", "*")])
        if p: self.take(p)
    def take(self, p):
        self.after.pack_forget(); self.say["text"] = ""; self.game_text.configure(text=self.short(os.path.normpath(p)), fg=TEXT); self.game = None
        try: rom = patcher.look(p)
        except GameError as e: self.found.configure(text=str(e), fg=RED); self.go["state"] = "disabled"; return
        rom.f.close(); self.game = p; self.found.configure(text=f"{rom.region_name} game: "+", ".join(LANGUAGES[l] for l in rom.langs), fg=GREEN)
        if not self.chosen_out: self.set_out(os.path.join(os.path.dirname(os.path.abspath(p)), FOLDER))
        self.go["state"] = "normal"
    def set_out(self, p): self.out = os.path.normpath(p); self.out_text.configure(text=self.short(self.out), fg=TEXT)
    def choose_out(self):
        if self.busy: return
        p = filedialog.askdirectory(parent=self.w, title="Where should the mod's folder be?")
        if p: self.chosen_out = True; self.set_out(p if os.path.basename(p) == FOLDER else os.path.join(p, FOLDER))
    def start(self):
        if self.busy or not self.game: return
        self.busy = True; self.go["state"] = "disabled"; self.after.pack_forget(); self.say.configure(fg=TEXT); self.bar.pack(fill="x", pady=(0, 8), before=self.say); self.bar.start(12)
        threading.Thread(target=self.work, args=(self.game, self.out), daemon=True).start(); self.w.after(100, self.look)
    def work(self, game, out):
        try: self.news.put(("done", *patcher.make(game, out, lambda t: self.news.put(("say", t)))))
        except GameError as e: self.news.put(("bad", str(e)))
        except Exception as e: self.news.put(("bad", f"{type(e).__name__}: {e}"))
    def look(self):
        while not self.news.empty():
            kind, *x = self.news.get()
            if kind == "say": self.say["text"] = x[0]; continue
            self.busy = False; self.bar.stop(); self.bar.pack_forget(); self.go["state"] = "normal"
            if kind == "bad": self.say.configure(text="No mod was made.\n"+x[0], fg=RED)
            else: self.done(*x)
        if self.busy: self.w.after(100, self.look)
    def done(self, mod, n):
        self.mod = mod; t = os.path.basename(mod); self.say.configure(text=f"Done. All {n} files are correct.", fg=GREEN)
        for c in self.after.winfo_children(): c.destroy()
        self.after.pack(fill="x", pady=(8, 0))
        self.label("New 3DS or New 2DS with Luma3DS", 10, GOLD, True, self.after).pack(anchor="w")
        self.label(f"1. If the SD card has a folder luma/titles/{t} already, delete it.\n2. Copy the folder \"luma\" to the top of the SD card and let it merge with the one there.\n3. Hold SELECT while switching the console on, turn on \"Enable game patching\", press START.", 10, TEXT, False, self.after).pack(anchor="w")
        self.label("Azahar", 10, GOLD, True, self.after).pack(anchor="w", pady=(6, 0))
        self.label(f"Right-click the game, open its mods folder, and copy code.ips and romfs from luma/titles/{t} into it.", 10, TEXT, False, self.after).pack(anchor="w")
        self.label("Update 1.1.0 of the game must be installed. Please do not share these files: they contain parts of the game.", 10, SOFT, False, self.after).pack(anchor="w", pady=(8, 8))
        self.button(self.after, "Open the folder", self.open).pack(anchor="w")
    def open(self):
        p = os.path.dirname(os.path.dirname(os.path.dirname(self.mod)))
        if sys.platform == "win32": os.startfile(p)
        else:                                    # not with the libraries that are inside this program
            e = dict(os.environ); v = "DYLD_LIBRARY_PATH" if sys.platform == "darwin" else "LD_LIBRARY_PATH"; e.pop(v, None)
            if v+"_ORIG" in e: e[v] = e[v+"_ORIG"]
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", p], env=e)
    def close(self):
        if not self.busy: self.w.destroy()       # while it works, it finishes first

def check():                                     # for make_builder.py: is everything inside, and does the window open?
    import array, bisect, collections, colorsys, functools, hashlib, math, re, runpy, struct, tempfile, zlib       # what the scripts in tools need
    for d, names in (("tools", ("build_data.py", "bdat.py", "menu_look.py", "people.py", "pictures.py", "romfs.py")), ("src", ("exits.py", "quest_text.py", "texts.py", "enhanced_edition.png"))):
        for n in names: assert os.path.isfile(os.path.join(ROOT, d, n)), n
    for r, _, _ in GAMES.values():
        with open(os.path.join(ROOT, "mod", r, "checksums.txt"), encoding="utf-8") as f: want = dict(reversed(l.split(None, 1)) for l in f.read().splitlines())
        assert patcher.checksum(os.path.join(ROOT, "mod", r, "code.ips")) == want["code.ips"], r
    w = tk.Tk(); w.withdraw(); b = Builder(w); b.take(os.path.abspath(__file__)); assert b.game is None and b.found["text"]; w.update(); w.destroy()
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(ROOT, "tools", "bdat.py")]); assert r.returncode == 0       # this program as "Python"

if __name__ == "__main__":
    if "--check" in sys.argv:
        try: check()
        except BaseException:
            if sys.stderr: traceback.print_exc()
            sys.exit(1)
        sys.exit()
    window = tk.Tk(); b = Builder(window)
    if len(sys.argv) > 1: b.take(sys.argv[1]); b.start()       # a file dropped onto the program
    window.mainloop()
