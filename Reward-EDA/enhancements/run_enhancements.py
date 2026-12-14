import argparse,json,sys,os,subprocess,time,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent
R=E.parent
logs=R/'_private/enhanced_local/logs'
logs.mkdir(parents=True,exist_ok=True)
os.environ.update(MPLBACKEND='Agg',PYTHONIOENCODING='utf-8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
p=argparse.ArgumentParser()
p.add_argument('--all',action='store_true')
p.add_argument('--skip-baseline-render',action='store_true')
args=p.parse_args()
if not __debug__:raise RuntimeError('Assertions are required.')
scripts=['neuroscience/code/maps','neuroscience/code/paired','neuroscience/code/models','visualization/code/analysis','visualization/code/context']
if not args.skip_baseline_render:scripts.append('visualization/code/baseline')
if args.all:scripts.insert(0,'../run_all')
scripts.append('collect')
runs=[]
for s in scripts:
    start=time.time()
    q=subprocess.run([sys.executable,str(E/(s+'.py'))],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    output=q.stdout.decode('utf8','replace')
    (logs/(Path(s).name+'.txt')).write_bytes(q.stdout)
    runs.append({'file':s+'.py','exit':q.returncode,'seconds':round(time.time()-start,2),'warnings':output.count('Warning:'),'glyph':output.count('glyph')})
    (logs/'status.json').write_text(json.dumps(runs,indent=2),encoding='utf-8')
    print(runs[-1],flush=True)
    if q.returncode or 'missing from font' in output or 'dummy symbol' in output:
        raise RuntimeError(output[-900:])
