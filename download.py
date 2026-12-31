"""Download a pinned release or verify files already present. Python 3.9+."""
import hashlib
import os
from pathlib import Path
import shutil
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/serenamustrich/Huihui-Qwen3.5-9B-Abliterated-GGUF/releases/download/v1.0.0/"
DEST = ROOT / "models"
DEST.mkdir(exist_ok=True)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def verify(path, expected):
    if not path.is_file() or digest(path) != expected:
        raise SystemExit(f"SHA-256 mismatch or file missing: {path}")


def fetch(name, expected):
    path = DEST / name
    if path.exists() or "--offline" in sys.argv:
        verify(path, expected)
        return path
    print("Downloading", name, flush=True)
    temp = DEST / (name + ".partial")
    with urllib.request.urlopen(BASE + name, timeout=120) as src, temp.open("wb") as out:
        shutil.copyfileobj(src, out, 2**20)
    verify(temp, expected)
    os.replace(temp, path)
    return path


def manifest(filename):
    for line in (ROOT / filename).read_text("ascii").splitlines():
        h, name = line.split()
        if not name.isascii() or not all(c.isalnum() or c in "-_." for c in name) or name.startswith("."):
            raise SystemExit("Invalid filename")
        yield name, h


parts = [fetch(name, h) for name, h in manifest("SHA256SUMS")]
name, expected = next(manifest("MODEL.sha256"))
target = DEST / name
if not target.exists():
    temp = DEST / (name + ".partial")
    with temp.open("wb") as out:
        for part in parts:
            with part.open("rb") as src:
                shutil.copyfileobj(src, out, 2**20)
    verify(temp, expected)
    os.replace(temp, target)
verify(target, expected)
print("Verified", target)
