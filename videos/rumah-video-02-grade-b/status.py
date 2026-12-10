"""Compact status from the persisted job snapshot and verified local archives."""
from pathlib import Path
from collections import Counter
import json,sys
run=sys.argv[1];q=Path('qc')/f'run-{run}.json'
if not q.exists():print('Menunggu snapshot job');sys.exit()
d=json.loads(q.read_text());j=d['jobs']
files=list(Path(sys.argv[2]).glob('times-*.json'))
times=[v for f in files for v in json.loads(f.read_text())['seconds'].values()]
print('run',run,d['status'],dict(Counter(row['conclusion'] or row['status'] for row in j)), 'arsip',len(files),'frame',len(times),'rerata',round(sum(times)/len(times),2) if times else None)
