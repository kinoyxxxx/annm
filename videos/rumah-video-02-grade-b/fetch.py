"""Download pinned CC0 assets used in the scene, checking each file."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import time
import urllib.request

ROOT = Path(__file__).resolve().parent

def fetch(pair):
    name, entry = pair
    path = ROOT / 'assets' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and hashlib.md5(path.read_bytes()).hexdigest() == entry['md5']:
        return
    for attempt in range(4):
        try:
            with urllib.request.urlopen(entry['url'], timeout=90) as stream:
                data = stream.read()
            if hashlib.md5(data).hexdigest() != entry['md5']:
                raise ValueError(f'checksum {name}')
            path.write_bytes(data)
            return
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)

if __name__ == '__main__':
    manifest = json.loads((ROOT / 'assets.json').read_text())
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(fetch, manifest.items()))
    print('CC0 files verified', len(manifest))
