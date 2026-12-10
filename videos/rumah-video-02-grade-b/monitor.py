"""Keep release retrieval moving while the parallel jobs finish."""
from pathlib import Path
import json,sys,time,statistics
from collections import Counter
from remote import api
from collect import collect

def snapshot(run):
    state=api('GET','/actions/runs/'+run)
    jobs=[];page=1
    while True:
        data=api('GET',f'/actions/runs/{run}/jobs?per_page=100&page={page}')['jobs']
        jobs.extend(data)
        if len(data)<100:break
        page+=1
    keep=['id','html_url','head_sha','run_attempt','status','conclusion','created_at','updated_at']
    out={k:state[k] for k in keep}
    out['jobs']=[{k:j.get(k) for k in ['id','name','status','conclusion','started_at','completed_at']} for j in jobs]
    file=Path('qc')/f'run-{run}.json'
    temp=file.with_suffix('.tmp');temp.write_text(json.dumps(out,indent=2));temp.replace(file)
    return out
if __name__=='__main__':
    run,tag,target=sys.argv[1:];target=Path(target);previous=None;failures=0
    while True:
        try:
            data=snapshot(run)
            collect(tag,target)
            count=len(list(target.glob('f*.jpg')))
            status=dict(Counter(j['conclusion'] or j['status'] for j in data['jobs']))
            msg=(status,count)
            if msg!=previous:print(time.strftime('%H:%M UTC',time.gmtime()),msg,flush=True);previous=msg
            if data['status']=='completed':
                if data['conclusion']!='success':sys.exit(1)
                break
            failures=0
        except Exception as exc:
            failures+=1;print(type(exc).__name__,flush=True)
            if failures>=6:raise
        time.sleep(50)
