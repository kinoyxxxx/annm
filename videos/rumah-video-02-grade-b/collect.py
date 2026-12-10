"""Read frame archives directly from the authorized annm release."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,re,sys,tarfile,tempfile,time,shutil
import requests
from PIL import Image
from remote import api

def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def collect(tag,target):
    target.mkdir(exist_ok=True,parents=True)
    rel=api('GET','/releases/tags/'+tag)
    assets=[];page=1
    while True:
        rows=api('GET',f"/releases/{rel['id']}/assets?per_page=100&page={page}")
        assets.extend(rows)
        if len(rows)<100:break
        page+=1
    def read(asset):
        m=re.fullmatch(r'frames-(\d+)(?:-(\d+))?\.tar',asset['name'])
        if not m:raise ValueError(asset['name'])
        a=int(m[1]);b=int(m[2] or a);ids=list(range(a,b+1));suffix=asset['name'][7:-4]
        record=target/f'times-{suffix}.json'
        if record.exists():
            prior=json.loads(record.read_text())
            if prior['archive_sha256']==asset['digest'][7:] and all((target/f'f{k:04d}.jpg').is_file() for k in ids):return
        with tempfile.TemporaryDirectory(dir=target) as temp:
            temp=Path(temp);tarpath=temp/'data.tar'
            for attempt in range(4):
                try:
                    with requests.get(asset['browser_download_url'],params={'asset_id':asset['id'],'attempt':attempt},stream=True,timeout=(12,35)) as r:
                        r.raise_for_status()
                        with tarpath.open('wb') as fp:
                            for block in r.iter_content(262144):fp.write(block)
                    assert tarpath.stat().st_size==asset['size']
                    assert 'sha256:'+digest(tarpath)==asset['digest']
                    break
                except Exception:
                    if attempt==3:raise
                    time.sleep(1+attempt*2)
            with tarfile.open(tarpath) as tf:
                files={m.name.removeprefix('./'):m for m in tf if m.isfile()}
                expected=[f'f{k:04d}.jpg' for k in ids];assert set(files)==set(expected)|{'timings.json'}
                metadata=json.load(tf.extractfile(files['timings.json']))
                assert set(map(int,metadata['seconds']))==set(ids)
                assert (metadata['samples'],metadata['percent'],metadata['engine'],metadata['blender'])==(22,100,'CYCLES','4.2.9 LTS')
                metadata.update(archive_sha256=asset['digest'][7:],frame_sha256={})
                for name in expected:
                    file=temp/name
                    with file.open('wb') as fp:shutil.copyfileobj(tf.extractfile(files[name]),fp)
                    with Image.open(file) as im:
                        assert im.size==(1080,1920);im.load()
                    metadata['frame_sha256'][name]=digest(file)
                for name in expected:(temp/name).replace(target/name)
                tmp=temp/'times.json';tmp.write_text(json.dumps(metadata,indent=2));tmp.replace(record)
                print(suffix,round(sum(metadata['seconds'].values())/len(ids),2),flush=True)
    with ThreadPoolExecutor(6) as pool:list(pool.map(read,assets))
if __name__=='__main__':collect(sys.argv[1],Path(sys.argv[2]))
