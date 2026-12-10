"""Use the configured GitHub connector without handling its credentials."""
import argparse, base64, json, subprocess, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HELPER=Path.home()/'workspace/custom-connectors/custom.github/bin/gh.py'
BASE='/repos/kinoyxxxx/annm'
WF='rumah-video-02-grade-b.yml'
def api(method,path,data=None):
    cmd=['python3',str(HELPER),method,BASE+path]
    with tempfile.TemporaryDirectory() as temp:
        if data is not None:
            payload=Path(temp)/'payload.json'
            payload.write_text(json.dumps(data))
            cmd+=['--data-file',str(payload)]
        proc=subprocess.run(cmd,capture_output=True,text=True)
    if proc.returncode:
        # Only expose API status and message, never request headers or payload.
        import re
        message=re.search(r'"message"\s*:\s*"([^"]{1,220})"',proc.stdout+proc.stderr)
        statuses=re.findall(r'\b[45]\d\d\b',proc.stderr[:400]+proc.stdout[:400])
        raise RuntimeError(f'{method} {path}: {statuses[:1]} {message.group(1) if message else "helper exit "+str(proc.returncode)}')
    return json.loads(proc.stdout) if proc.stdout.strip() else {}
def upload():
    paths=sorted(ROOT.glob('*.py'))+[ROOT/'assets.json',ROOT/'render.yml']
    nodes=[]
    for file in paths:
        path=('.github/workflows/'+WF if file.name=='render.yml' else 'videos/rumah-video-02-grade-b/'+file.name)
        nodes.append(dict(path=path,mode='100644',type='blob',content=file.read_text()))
    head=api('GET','/commits/main')
    tree=api('POST','/git/trees',dict(base_tree=head['commit']['tree']['sha'],tree=nodes))
    if tree['sha']==head['commit']['tree']['sha']:return head['sha']
    commit=api('POST','/git/commits',dict(message='Rumah Selasar Sawo · scene, cameras and render pipeline',tree=tree['sha'],parents=[head['sha']]))
    api('PATCH','/git/refs/heads/main',dict(sha=commit['sha'],force=False))
    return commit['sha']

def dispatch(tag,chunks,samples,percent,sha):
    if not tag.startswith('rumah-sawo-v02-'):raise ValueError(tag)
    try:release=api('GET','/releases/tags/'+tag)
    except RuntimeError as e:
        if '404' not in str(e) and 'Not Found' not in str(e):raise
        release=api('POST','/releases',dict(tag_name=tag,target_commitish=sha,name=tag,body='Rumah Selasar Sawo · arsip perantara Cycles.',make_latest='false'))
    assert api('GET','/commits/'+tag)['sha']==sha
    def lookup():
        return next((r for r in api('GET','/actions/workflows/'+WF+'/runs?per_page=100')['workflow_runs'] if r['display_title']=='rumah-sawo '+tag and r['head_sha']==sha),None)
    run=lookup()
    if not run:
        api('POST','/actions/workflows/'+WF+'/dispatches',dict(ref=tag,inputs=dict(tag=tag,chunks=json.dumps(chunks.split(',')),percent=percent,samples=samples)))
    for _ in range(30):
        run=lookup()
        if run:
            print(run['id'],run['head_sha'],run['html_url'],flush=True);return run
        time.sleep(2)
    raise RuntimeError('Dispatch accepted, run lookup pending')

if __name__=='__main__':
    import sys
    if sys.argv[1]=='upload':print(upload())
    else:dispatch(*sys.argv[2:])
