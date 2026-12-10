"""Dispatch or resume the approved batch, then verify, assemble and decode locally."""
from pathlib import Path
import json,sys,subprocess,statistics,time
from chunks import ranges
from remote import api,WF,dispatch
from monitor import snapshot

root=Path(__file__).resolve().parents[1];lock=json.loads((root/'qc/source-lock.json').read_text());tag=lock['full_tag'];stills=root/'qc'/lock['stills']
manifest=root/'qc'/('batch-'+tag+'.json');progress=root/'PROGRESS.md'
chunks=ranges(stills)
assert chunks==lock['chunks']
import hashlib
for name,digest in lock['files'].items():
    assert hashlib.sha256((root/'produksi'/name).read_bytes()).hexdigest()==digest, name
def checkpoint(header,body):
    with progress.open('a') as fp:fp.write(f'\n## {header}\n\n{body}\n')
def lookup():
    runs=api('GET','/actions/workflows/'+WF+'/runs?per_page=40')['workflow_runs']
    return next((r for r in runs if r['display_title']=='rumah-sawo '+tag),None)
if manifest.exists():
    prior=json.loads(manifest.read_text());assert prior['sha']==lock['sha'] and prior['chunks']==chunks;run=prior['id']
else:
    state=lookup()
    if not state:
        state=dispatch(tag,','.join(chunks),'22','100',lock['sha'])
    assert state and state['head_sha']==lock['sha']
    run=state['id']
    manifest.write_text(json.dumps(dict(id=run,sha=state['head_sha'],chunks=chunks,tag=tag),indent=2))
    checkpoint('Dispatch render penuh',f'[Run {run}]({state["html_url"]}), release {tag}, commit {state["head_sha"]}. Matriks {len(chunks)} job dihitung dari biaya still, meliputi 1–2700 tepat sekali. Batas paralel workflow 100. Data waktu aktual dan jumlah sukses disimpan setelah runner selesai.')
subprocess.run([sys.executable,str(root/'produksi/monitor.py'),str(run),tag,str(root/'frames')],check=True,cwd=root)
state=snapshot(str(run))
jobs=state['jobs']
assert len(jobs)==len(chunks) and all(j['conclusion']=='success' for j in jobs)
dates=sorted([(str(j['started_at']),1) for j in jobs]+[(str(j['completed_at']),-1) for j in jobs])
peak=total=0
for stamp,delta in dates:
    total+=delta;peak=max(peak,total)
files=sorted((root/'frames').glob('times-*.json'))
assert len(files)==len(chunks)
secs={}
for file in files:
    obj=json.loads(file.read_text())
    assert not secs.keys() & obj['seconds'].keys()
    secs.update(obj['seconds'])
assert set(map(int,secs))==set(range(1,2701))
checkpoint('Collect selesai',f'Run {run} selesai {len(jobs)}/{len(chunks)} job sukses. Tumpang tindih maksimum {peak} interval job menurut waktu mulai/selesai API GitHub. Terkumpul {len(secs)} frame 1080 × 1920. Setiap arsip dicocokkan dengan ukuran dan SHA-256 release, setiap JPEG didekode, dan digest per frame disimpan. Rata-rata {statistics.mean(secs.values()):.3f} detik/frame, median {statistics.median(secs.values()):.3f}, rentang {min(secs.values()):.3f}–{max(secs.values()):.3f}.')
subprocess.run([sys.executable,str(root/'produksi/finish.py')],check=True,cwd=root)
subprocess.run([sys.executable,str(root/'produksi/check_final.py')],check=True,cwd=root)
checkpoint('QC teknis selesai', 'Kedua MP4 lolos decode ffmpeg -xerror. Dimensi, durasi audio/video, frame rate, jumlah frame dan SHA-256 tercatat di qc/verification.json. Contact sheet dan crop 100% dari piksel master tersimpan untuk pemeriksaan visual akhir.')
