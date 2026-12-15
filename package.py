"""Prepare a portable end-user package with a deterministic file list and checksums."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from variable import WEIGHTS, stem

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, root / "check.py"], check=True)
version = (root / "VERSION").read_text().strip()
name = f"Nin-{version}"
dist = root / "dist"
dist.mkdir(exist_ok=True)
bundle = dist / f"{name}.zip"
files = [
    "README.md", "BUILD.md", "OFL.txt", "CHANGELOG.md", "VERSION",
    "specimen.html", "specimen.png", "fonts/nin.css",
    *[f"fonts/{stem(w, italic)}.{ext}" for w in WEIGHTS
      for italic in (False, True) for ext in ("ttf", "woff2")],
    "fonts/nin-variable.css",
    "fonts/Nin-Variable.ttf", "fonts/Nin-VariableItalic.ttf",
    "fonts/Nin-Variable.woff2", "fonts/Nin-VariableItalic.woff2",
]
with ZipFile(bundle, "w", ZIP_DEFLATED) as archive:
    for filename in files:
        data = (root / filename).read_bytes()
        entry = ZipInfo(name + "/" + filename)
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
with ZipFile(bundle) as archive:
    assert archive.testzip() is None
checksum = sha256(bundle.read_bytes()).hexdigest()
(dist / f"{name}.zip.sha256").write_text(f"{checksum}  {bundle.name}\n")
print(f"{bundle.name}  {checksum}")
