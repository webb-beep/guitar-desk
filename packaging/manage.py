"""Install a checked GitHub revision alongside the running per-user copy."""
import json
import msvcrt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
import urllib.request
import zipfile
from pathlib import Path

REPO = "webb-beep/guitar-desk"
ROOT = Path(os.environ["LOCALAPPDATA"]) / "GuitarDesk"
CURRENT = ROOT / "current.txt"
FILES = ("guitar_desk.py", "desk_ui.py", "audio_engine.py", "tones.py",
         "quiet_monitor.py", "wave_send.py", "guitar-desk.ico", "requirements.txt",
         "packaging/manage.py")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "GuitarDesk-Setup"})
    return urllib.request.urlopen(request, timeout=120)


def install(uv):
    with fetch(f"https://api.github.com/repos/{REPO}/commits/main") as response:
        revision = json.load(response)["sha"]
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("GitHub returned an invalid revision.")
    versions = ROOT / "versions"
    versions.mkdir(exist_ok=True)
    active = CURRENT.read_text().strip() if CURRENT.exists() else ""
    if re.fullmatch(revision + r"-[\w-]+", active) and (versions / active / "env/Scripts/pythonw.exe").is_file():
        return "Guitar Desk is up to date."
    # Virtual environments retain their absolute paths. Activate by switching a pointer.
    app = Path(tempfile.mkdtemp(prefix=revision + "-", dir=versions))
    try:
        with tempfile.TemporaryFile() as archive:
            with fetch(f"https://codeload.github.com/{REPO}/zip/{revision}") as response:
                shutil.copyfileobj(response, archive)
            with zipfile.ZipFile(archive) as bundle:
                for name in FILES:
                    path = app / name
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(bundle.read(f"guitar-desk-{revision}/{name}"))
        python = app / "env/Scripts/python.exe"
        # Windows Setup may reject junctions in a managed Python environment.
        subprocess.run([sys._base_executable, "-m", "venv", "--copies", "--without-pip", app / "env"], check=True)
        subprocess.run([uv, "pip", "install", "--python", python, "-r", app / "requirements.txt"], check=True)
        subprocess.run([python, "-c", "import desk_ui, sounddevice; sounddevice.query_hostapis()"], cwd=app, check=True)
        pending = CURRENT.with_suffix(".tmp")
        pending.write_text(app.name, encoding="ascii")
        os.replace(pending, CURRENT)
    except BaseException:
        shutil.rmtree(app, ignore_errors=True)
        raise
    return "New version installed. Reopen Guitar Desk from Start to use it."


def main():
    ROOT.mkdir(exist_ok=True)
    with (ROOT / "install.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise RuntimeError("Another Guitar Desk installation is already running.") from None
        print(install(sys.argv[1]), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        (ROOT / "install.log").write_text(traceback.format_exc(), encoding="utf-8")
        traceback.print_exc()
        sys.exit(1)
