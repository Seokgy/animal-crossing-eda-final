"""Restore a minimal set of inputs to a non-published local directory. Python 3.12."""
import argparse, hashlib, io, json, re, urllib.request, zipfile
from pathlib import Path
import pandas as pd
import pyreadr

ROOT=Path(__file__).resolve().parents[1]
LOCAL=ROOT/'_private'
M=json.loads((ROOT/'code/inputs.json').read_text(encoding='utf-8'))
GIT='https://raw.githubusercontent.com/'
TREE='57288476d8092c43568aa2a24b71f0a2bd4379aa'
def sha(data):
    return hashlib.sha256(data).hexdigest()
def variants(data):
    yield data
    if b'\0' not in data:
        lf=data.replace(b'\r\n',b'\n')
        yield lf
        yield lf.replace(b'\n',b'\r\n')
def checked(data,expected,label):
    for b in variants(data):
        if sha(b)==expected:
            return b
    raise ValueError(f'{label} SHA-256 mismatch. Check the published version.')
def put(path,data):
    if not path.resolve().is_relative_to(LOCAL.resolve()):
        raise ValueError('Invalid destination')
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_bytes()!=data:
            raise FileExistsError(f'Conflicting local input: {path.name}')
        return
    with path.open('xb') as f:
        f.write(data)
def fetch(url):
    request=urllib.request.Request(url,headers={'User-Agent':'ACNH-EDA-reproduction/1.0'})
    with urllib.request.urlopen(request,timeout=60) as r:
        if not r.geturl().startswith('https://'):
            raise ValueError('HTTPS required')
        data=r.read(40_000_001)
    if len(data)>40_000_000:
        raise ValueError('Unexpected size')
    return data
def official(key,cache):
    name=Path(key).name
    if '/acnh/' in key:
        return fetch(GIT+'alexislours/ACNHAPI/6df0d7318a97ab8d0e4a5646bff57180fde1eec5/'+name)
    if name=='zstat-data.csv':
        return fetch(GIT+'DVS-Lab/istart-socdoors/fe3a4096a8d14b619e155f1844529bbe3baa80f6/code/zstat-data.csv')
    if name=='map_790566.nii.gz':
        return fetch(M['map']['file'].replace('http:','https:'))
    if name=='data_640_validated.csv':
        return fetch('https://china.scidb.cn/download?fileId=61601896ab0eab0d2c6673a1')
    if '61개국' in name:
        return fetch('https://osf.io/download/bu6fd/')
    if '옥스퍼드' in key:
        if 'noa' not in cache:
            data=checked(fetch('https://osf.io/download/fev95/'),'225a6793f1b1d5dc2f22c82c4eaafb46a41bf3490a8bfd701112048cdfe460f7','Oxford')
            cache['noa']=zipfile.ZipFile(io.BytesIO(data))
        z=cache['noa']
        entry,=[k for k in z.namelist() if Path(k).name==name]
        return z.read(entry)
    raise ValueError(name)
def events(source,download):
    prefix='data/raw/reward'
    regex=r'sub-[0-9]+/func/sub-[0-9]+_task-(?:social)?doors_run-1_events\.tsv'
    if source:
        folder=source/prefix
        names=[f.relative_to(folder).as_posix() for f in folder.glob('sub-*/func/*_events.tsv')]
    elif download:
        response=json.loads(fetch(f'https://api.github.com/repos/OpenNeuroDatasets/ds004920/git/trees/{TREE}?recursive=1'))
        if response.get('truncated'):
            raise ValueError('Incomplete OpenNeuro file listing')
        names=[x['path'] for x in response['tree'] if re.fullmatch(regex,x['path'])]
    else:
        raise ValueError('Missing event data')
    if len(set(names))!=118 or not all(re.fullmatch(regex,k) for k in names):
        raise ValueError('Expected 118 event files')
    data={k:(folder/k).read_bytes() if source else fetch(GIT+'OpenNeuroDatasets/ds004920/1.1.3/'+k) for k in names}
    for i in range(3):
        normalized={k:list(variants(v))[i] for k,v in data.items()}
        if sha('\n'.join(sorted(sha(v) for v in normalized.values())).encode())==M['events']:
            for k,v in normalized.items():
                put(LOCAL/prefix/k,v)
            put(LOCAL/prefix/'snapshot.json',b'{"file_count":118}')
            return
    raise ValueError('Event bundle checksum failed')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Local f705282 Reward-EDA folder, read only')
    parser.add_argument('--download',action='store_true',help='Fetch missing files from original sources only')
    parser.add_argument('--background',type=Path,help='Optional standard T1, never included in PNG')
    a=parser.parse_args()
    source=a.source.resolve() if a.source else None
    if source and (source/'_private/data/raw/acnh/art.json').is_file() and not (source/'data/raw/acnh/art.json').is_file():
        source=source/'_private'
    if not (source or a.download):
        parser.error('Provide --source or --download')
    # Only carry across the three verified group-level templates when available.
    manifest=ROOT/'enhancements/neuroscience/references/templates.csv'
    if source and manifest.is_file() and (source/'atlas').is_dir():
        for row in pd.read_csv(manifest).itertuples():
            if row.file in {'aal.tgz','mni.nii.gz','seed-VS_thr5.nii.gz'}:
                path=source/'atlas'/row.file
                if path.is_file():
                    put(LOCAL/'atlas'/row.file,checked(path.read_bytes(),row.sha256,row.file))
    cache={}
    for k,digest in M['hashes'].items():
        path=LOCAL/k
        original=source/k if source else None
        if path.exists():
            data=path.read_bytes()
        elif original and original.is_file():
            data=original.read_bytes()
        elif k=='data/raw/brain/map_790566.nii.gz' and (ROOT/'data/neuroscience/map_790566.nii.gz').is_file():
            data=(ROOT/'data/neuroscience/map_790566.nii.gz').read_bytes()
        elif a.download and k.endswith('/turnips.csv'):
            rda=LOCAL/'miller/turnips.rda'
            data=rda.read_bytes() if rda.exists() else fetch(GIT+'svmiller/stevedata/master/data/turnips.rda')
            put(rda,checked(data,M['rda'],'Miller'))
            frame=pyreadr.read_r(str(rda))['turnips']
            if len(frame)!=1429 or frame.price.notna().sum()!=1423:
                raise ValueError('Miller RDA')
            put(path,frame[['date','time','price']].to_csv(index=False).encode())
            continue
        elif a.download:
            try:
                data=official(k,cache)
            except Exception as exc:
                raise RuntimeError(f'Official download unavailable for {Path(k).name}. Supply the verified file under --source as in README.') from exc
        else:
            raise FileNotFoundError(f'{k} missing. See README for --source or --download. For the public subset use python run_public.py.')
        if k.endswith('/turnips.csv') and (LOCAL/'miller/turnips.rda').exists():
            rda=LOCAL/'miller/turnips.rda'
            checked(rda.read_bytes(),M['rda'],'Miller')
            frame=pyreadr.read_r(str(rda))['turnips']
            if data!=frame[['date','time','price']].to_csv(index=False).encode():
                raise ValueError('Miller CSV')
        else:
            put(path,checked(data,digest,k))
    for k,digest in M['refs'].items():
        if k=='video.csv':
            checked((ROOT/'reference'/k).read_bytes(),digest,k)
        else:
            put(LOCAL/'data/raw'/k,checked((ROOT/'reference'/k).read_bytes(),digest,k))
    put(LOCAL/'data/raw/brain/map_790566.json',json.dumps(M['map']).encode())
    if a.background:
        put(LOCAL/'data/raw/brain/mni152_t1.nii.gz',checked(a.background.read_bytes(),M['t1'],'T1'))
    events(LOCAL if (LOCAL/'data/raw/reward/snapshot.json').exists() else (source if source and (source/'data/raw/reward').exists() else None),a.download)
    df=pd.read_csv(next((LOCAL/'data/raw/society').glob('*61개국*.csv')),usecols=['Residence','score','presbias'])
    group=df[df.score.between(0,19)].groupby('Residence')
    summary=group.score.agg(n='count',mean='mean',sd='std').join(group.presbias.agg(present_bias_n='count',present_bias_share='mean'))
    put(LOCAL/'data/raw/country_discount.csv',summary.to_csv().encode('utf-8-sig'))
    print('Inputs verified. No health table or individual MRI requested.')
if __name__=='__main__':
    main()
