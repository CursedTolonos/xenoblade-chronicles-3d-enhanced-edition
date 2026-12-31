"""Makes the builder for the release page on the system it runs on: a program that needs no Python. Needs PyInstaller and Pillow (for the
icon). Usage: make_builder.py OUTFOLDER. .github/workflows/builder.yml runs it on Windows, Linux and macOS."""
import os, platform, shutil, subprocess, sys, tarfile, tempfile
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
NAME = "Xenoblade-3D-Enhanced-Edition-Builder"; mac, win = sys.platform == "darwin", sys.platform == "win32"
system = "Windows" if win else ("macOS-Apple-Silicon" if platform.machine() == "arm64" else "macOS-Intel") if mac else "Linux"
work = tempfile.mkdtemp(); inside = os.path.join(work, "inside")
for d in ("tools", "src", "mod"): shutil.copytree(os.path.join(root, d), os.path.join(inside, d), ignore=shutil.ignore_patterns("__pycache__", "*.c", "*.s", "*.ld", "build_code.py", "startup.py", "version.py"))
os.makedirs(os.path.join(inside, "builder")); shutil.copy(os.path.join(here, "icon.png"), os.path.join(inside, "builder"))
subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--log-level", "WARN", "--windowed", "--onedir" if mac else "--onefile", "--name", NAME, "--icon", os.path.join(here, "icon.png"),
                "--paths", root, "--paths", os.path.join(root, "tools"), "--exclude-module", "PIL", *(x for d in os.listdir(inside) for x in ("--add-data", os.path.join(inside, d)+os.pathsep+d)),
                "--distpath", os.path.join(work, "dist"), "--workpath", os.path.join(work, "build"), "--specpath", work, os.path.join(here, "builder.py")], check=True)
made = os.path.join(work, "dist", NAME+(".exe" if win else ".app" if mac else "")); program = os.path.join(made, "Contents", "MacOS", NAME) if mac else made
subprocess.run([program, "--check"], check=True, timeout=120)
target = os.path.join(out, f"{NAME}-{system}"+(".exe" if win else ".zip" if mac else ".tar.gz"))
if win: shutil.copyfile(made, target)
elif mac: subprocess.run(["ditto", "-c", "-k", "--keepParent", made, target], check=True)
else:                                            # a .tar.gz keeps the mark that this is a program
    with tarfile.open(target, "w:gz") as t: t.add(made, NAME)
shutil.rmtree(work, ignore_errors=True); print("made", target, os.path.getsize(target), "bytes")
