"""Check that copied writing evidence matches its recorded SHA256."""
import hashlib
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'evidence/manifest.json').read_text())
for entry in manifest:
    path = root / entry['repository_path']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != entry['sha256']:
        raise SystemExit('Evidence mismatch: ' + entry['repository_path'])
print(f'PASS: {len(manifest)} evidence files match their recorded SHA256.')
