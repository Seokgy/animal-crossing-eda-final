from pathlib import Path
import os,sys,subprocess,shutil,tempfile,runpy
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'neuroscience/code'))
from shared import *
from matplotlib.figure import Figure
export=V/'figures'/'baseline_v2'
if len(sys.argv)==1:
    with tempfile.TemporaryDirectory(dir=L) as folder:
        root=Path(folder)
        for name in ('code','reference'):
            shutil.copytree(R/name,root/name)
        shutil.copyfile(R/'FINAL_DATA_REGISTRY.csv',root/'FINAL_DATA_REGISTRY.csv')
        subprocess.run([sys.executable,str(root/'code/restore_inputs.py'),'--source',str(D)],check=True)
        for script in ('run_local','extension','future','verify'):
            proc=subprocess.run([sys.executable,str(Path(__file__).resolve()),str(root),script],capture_output=True)
            (L/(script+'_v2.log')).write_bytes(proc.stdout+proc.stderr)
            if proc.returncode:raise RuntimeError(proc.stderr.decode('utf8','replace')[-500:])
            print(script,proc.returncode,flush=True)
        old=read(R/'FINAL_VERIFIED_RESULTS.csv')
        new=read(root/'FINAL_VERIFIED_RESULTS.csv')
        pd.testing.assert_frame_equal(old,new,check_dtype=False,rtol=1e-8,atol=1e-9)
        assert len(list(export.rglob('*.png')))==35
        print('107 rows verified against baseline')
else:
    folder=Path(sys.argv[1])
    name=sys.argv[2]
    original=Figure.savefig
    group=dict(run_local='basic',extension='extension',future='future',verify='video')[name]
    dest=export/group
    dest.mkdir(parents=True,exist_ok=True)
    def output(self,path,*args,**kwargs):
        original(self,path,*args,**kwargs)
        path=Path(path)
        if path.suffix!='.png':return
        if group!='basic':
            source={'future':'Ruggeri et al. (2022)  ·  61개국  |  점수 유효 n=13,633  ·  지표별 분모 상이','video':'팀의 기존 관찰표  ·  4편 10시점  ·  화면 재확인 미실시','extension':{'01':'Johannes et al. (2021)  ·  설문 전 14일 기본 2,752 ID','02':'Vuong et al. (2021)  ·  전체 640명, 빈도 보정 636명','03':'Ruggeri et al. (2022)  ·  보정 전 13,633명, 소득 포함 13,631명'}.get(path.stem[:2],'')}[group]
            self.text(.03,-.04,source,fontsize=9,color=grey)
        for suffix in ('png','svg','pdf'):
            original(self,dest/(path.stem+'_v2.'+suffix),dpi=300,bbox_inches='tight',pad_inches=.15,facecolor='white')
    Figure.savefig=output
    runpy.run_path(str(folder/'code'/(name+'.py')),run_name='__main__')
