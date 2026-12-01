"""Generate/check portable checksums for committed research evidence."""

import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
parser.add_argument('--scope', choices=['historical', 'v02'], default='historical')
arguments = parser.parse_args()
root = Path(__file__).resolve().parents[1]
reports = root / "artifacts/reports"
if arguments.scope == 'v02':
    reports = reports / 'v02'
destination = reports / "checksums.json"
files = {
    str(path.relative_to(root)).replace("\\", "/"): hashlib.sha256(
        path.read_bytes().replace(b"\r\n", b"\n")
    ).hexdigest()
    for path in sorted(reports.glob("*.json*"))
    if path != destination
}
manifest = {"algorithm": "SHA-256", "text_normalization": "CRLF to LF only", "files": files}
if arguments.check:
    expected = json.loads(destination.read_text(encoding="utf-8"))
    if expected != manifest:
        raise SystemExit("Research evidence checksums differ; inspect changes before regenerating.")
    print(f"Verified {len(files)} evidence artifacts.")
else:
    destination.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Manifested {len(files)} evidence artifacts.")
