"""Prepare a portable end-user package with a deterministic file list and checksums."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, root / "check.py"], check=True)
version = (root / "VERSION").read_text().strip()
name = f"Nin-{version}"
dist = root / "dist"
dist.mkdir(exist_ok=True)
bundle = dist / f"{name}.zip"
files = [
    "README.md", "OFL.txt", "CHANGELOG.md", "VERSION",
    "specimen.html", "specimen.png", "fonts/nin.css",
    "fonts/Nin-Regular.ttf", "fonts/Nin-Italic.ttf",
    "fonts/Nin-Regular.woff2", "fonts/Nin-Italic.woff2",
    "fonts/Nin-Bold.ttf", "fonts/Nin-BoldItalic.ttf",
    "fonts/Nin-Bold.woff2", "fonts/Nin-BoldItalic.woff2",
]
with ZipFile(bundle, "w", ZIP_DEFLATED) as archive:
    for filename in files:
        data = (root / filename).read_bytes()
        if filename == "README.md":
            url = f"https://github.com/b4rb13/nin/blob/v{version}/BUILD.md"
            data = data.replace(b"(BUILD.md)", f"({url})".encode())
        entry = ZipInfo(name + "/" + filename)
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
with ZipFile(bundle) as archive:
    assert archive.testzip() is None
checksum = sha256(bundle.read_bytes()).hexdigest()
(dist / f"{name}.zip.sha256").write_text(f"{checksum}  {bundle.name}\n")
print(f"{bundle.name}  {checksum}")
