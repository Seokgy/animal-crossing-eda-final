"""Single local entry point. Never commits, publishes or removes anything."""
from pathlib import Path
import sys, subprocess, os, time, json, platform, importlib.metadata as md
root=Path(__file__).resolve().parent
os.environ.update(MPLBACKEND='Agg',PYTHONIOENCODING='utf-8',PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
if not __debug__:
    raise RuntimeError('Use normal Python mode so validation assertions are enabled.')
from matplotlib import font_manager
fonts=[f for f in ('Malgun Gothic','Noto Sans CJK KR','AppleGothic','NanumGothic') if f in {x.name for x in font_manager.fontManager.ttflist}]
if not fonts:
    raise RuntimeError('Install Malgun Gothic, Noto Sans CJK KR, AppleGothic or NanumGothic.')
logdir=root/'_private'/'logs'
logdir.mkdir(parents=True,exist_ok=True)
run={'platform':platform.system(),'python':platform.python_version(),'fonts':fonts,
     'dependencies':{k:md.version(k) for k in ['numpy','pandas','matplotlib','pillow','pyreadr','tzdata','ipython']},'runs':[]}
for name in ['restore_inputs','run_local','extension','future','verify']:
    start=time.monotonic()
    args=(sys.argv[1:] or ['--source',str(root/'_private')]) if name=='restore_inputs' else []
    proc=subprocess.run([sys.executable,str(root/'code'/f'{name}.py'),*args],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (logdir/(name+'.log')).write_bytes(proc.stdout)
    seconds=round(time.monotonic()-start,2)
    content=proc.stdout.decode('utf-8','replace')
    run['runs'].append(dict(module=name,seconds=seconds,exit=proc.returncode,warnings=content.count('Warning:')))
    (logdir/'run.json').write_text(json.dumps(run,indent=2),encoding='utf-8')
    print(name,proc.returncode,seconds,flush=True)
    if proc.returncode or ('Glyph ' in content and 'missing' in content):
        print(content[-1000:])
        raise SystemExit(1)
print('Complete. Public aggregates in FINAL_VERIFIED_RESULTS.csv and graphs/. Keep _private local.')
