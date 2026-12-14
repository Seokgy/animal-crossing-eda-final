"""Reconcile aggregate outputs before publishing only allowlisted tables and figures."""
from pathlib import Path
import hashlib, json, shutil
import pandas as pd
import numpy as np
from matplotlib import pyplot as plt, font_manager
from urllib.parse import urlparse,parse_qs
from PIL import Image

root=Path(__file__).resolve().parents[1]
d=root/'_private'
base=d/'rerun'
ext=d/'results/extension'
adv=d/'results/future_reward_advanced'
tab=base/'tables'
read=pd.read_csv
m=json.loads((base/'metrics.json').read_text(encoding='utf8'))
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-8)
def atlas():
    for f in ('Malgun Gothic','Noto Sans CJK KR','AppleGothic','NanumGothic'):
        if f in {x.name for x in font_manager.fontManager.ttflist}:
            plt.rcParams['font.family']=f
            return
    raise RuntimeError('Korean font required')
atlas()
q=read(ext/'01_quality.csv').iloc[0]
check(q[['window_equal','window_reversed','window_increasing','window_end_before_lower']].to_numpy(float),[33799,3179,2506,872])
sens=read(ext/'01_time_psych.csv')
s=sens.query('y=="enjoyment"').set_index('sample').loc[['main','no_reverse','strict']]
check(s.n,[2371,2240,387])
check(s.rho,[.207654298882,.195664599057,.127947195861])
survey=read(next(d.glob('②*/*validated.csv')),encoding='latin1',usecols=['F21','F4','F20','D5'])
survey['freq']=7-pd.to_numeric(survey.D5.str.extract(r'^([1-6])\.')[0],errors='coerce')
r=survey[['F21','F4','F20','freq']].dropna().rank().to_numpy()
x=np.c_[np.ones(len(r)),r[:,3]]
resid=r[:,:3]-x@np.linalg.lstsq(x,r[:,:3],rcond=None)[0]
partial=np.corrcoef(resid.T)[0,1:]
goals=read(ext/'02_goal.csv')
diff=read(ext/'02_difference.csv')
check(partial,goals.loc[goals.control.notna()&goals.y.isin(['fun','enjoyment']),'rho'])
check(partial[1]-partial[0],diff.iloc[1].delta_rho)
check(diff.iloc[0].delta_rho,m['psych']['delta_rho'])
check(read(ext/'02_cross.csv').values,read(tab/'15_fun_enjoyment_crosstab.csv').values)
# Refit with QR and a separate sandwich construction.
data=read(next((d/'data/raw/society').glob('*61개국*.csv')),low_memory=False,
          usecols=['score','Residence','Gender','Age','income'])
data=data[data.score.between(0,19)].copy()
data['inc']=pd.to_numeric(data.income,errors='coerce').groupby(data.Residence).rank(method='average',pct=True)
complete=data.dropna(subset=['inc','Age','Gender'])
x=np.column_stack([np.ones(len(complete)),complete.Residence.eq('South_Korea'),(complete.Age-30)/10,
                   complete.inc,pd.get_dummies(complete.Gender,drop_first=True,dtype=float)]).astype(float)
y=complete.score.to_numpy()
Q,R=np.linalg.qr(x,mode='reduced')
b=np.linalg.solve(R,Q.T@y)
cov=np.linalg.solve(R,Q.T)*((y-x@b)/(1-np.square(Q).sum(1)))
se=np.sqrt(np.diag(cov@cov.T))
models=read(ext/'03_model.csv').query('term=="korea"')
z=models.iloc[-1]
check([z.beta,z.se_HC3,z.lo,z.hi],[b[1],se[1],b[1]-1.96*se[1],b[1]+1.96*se[1]])
check([len(complete),len(data)],[13631,13633])
summary=read(adv/'02_country_summary.csv').sort_values('Residence')
basic=read(ext/'03_country.csv').sort_values('Residence')
assert summary.Residence.tolist()==basic.Residence.tolist()
check(summary[['n','mean','median','sd']],basic[['size','mean','median','std']])
basic.rename(columns={'size':'count'}).sort_values('mean').to_csv(d/'results/future_reward_country_summary.csv',index=False,encoding='utf-8-sig')
boots=read(ext/'03_bootstrap.csv')
check(boots.iloc[0].gap,m['discount']['gap'])
check(boots.iloc[0].gap,models.iloc[0].beta)
check(m['roi']['rt_overlap'],44)
check([m['rt']['mean_delta'],m['roi']['mean_delta']],[.22292714162,-.05067276971])
check([m['map']['nonzero'],m['map']['peak']],[1057,9.88720417])
check([m['turnips']['complete_weeks'],m['turnips']['loss_weeks']],[104,21])
# Video evidence is the previous coding sheet. No new frame annotations.
v=read(root/'reference/video.csv')
assert len(v)==10 and v['이번 화면 재확인'].eq('미확인').all()
video_ids=[]
for _,row in v.iterrows():
    url=urlparse(row['바로가기 URL'])
    assert url.hostname=='www.youtube.com'
    query=parse_qs(url.query)
    video_ids.append(query['v'][0])
    sec=sum(int(t)*60**i for i,t in enumerate(row['영상 시각'].split(':')[::-1]))
    assert sec==row['영상 내 초'] and query['t']==[f'{sec}s']
assert len(set(video_ids))==4
fig,ax=plt.subplots(figsize=(10,5.5))
ax.axis('off')
ax.set_title('한영 영상 4편의 기존 기록 10건',loc='left',fontsize=17,fontweight='bold',pad=12)
visible=v[['사례','영상 언어','영상 시각','행동','기존 기록','이번 화면 재확인']].copy()
visible.iloc[-1,4]='전액 입력만'
table=ax.table(cellText=visible.values,colLabels=visible.columns,cellLoc='center',bbox=[0,.13,1,.84])
table.auto_set_font_size(False)
table.set_fontsize(10)
for (i,j),cell in table.get_celld().items():
    cell.set_facecolor('#155b56' if not i else ('#e0f1ef' if i%2 else '#f5f7fa'))
    cell.set_edgecolor('white')
    if not i:cell.set_text_props(color='white',weight='bold')
ax.text(0,.04,'A의 두 영상 사이에는 공백이 있습니다. B와 C는 별도 사례입니다. 최초 행동·국적·이후 접속은 확인할 수 없습니다.',fontsize=10)
fig.savefig(base/'video.png',bbox_inches='tight',dpi=175)
plt.close(fig)
assert len(read(tab/'04_turnip_weekly.csv'))==110
assert (read(tab/'04_turnip_weekly.csv').query('complete').best_margin<0).sum()==21
check(m['psych']['delta_ci'],[.064023981,.188612070])
check(boots.iloc[0][['lo','hi']].values,[-1.20697563127,.08533992565])
assert len(goals)==11 and len(sens)==9
registry=read(root/'FINAL_DATA_REGISTRY.csv',keep_default_na=False).set_index('ID')
assert registry.index.is_unique
rows=[]
def record(id,metric,n,estimate,unit,lo=None,hi=None,details=''):
    metadata=registry.loc[id].to_dict()
    rows.append({'ID':id,'지표':metric,'분석분모':n,'값':estimate,'단위':unit,'95%하한':lo,'95%상한':hi,'산출조건':details,**metadata})
record('G1','변형 통합 후 품목',5605,m['economy']['items'],'종')
record('G2','사후 최고가도 매입가 미만',104,100*m['turnips']['loss_weeks']/104,'%',details='21주')
record('G3','누적 주택 대출',7,m['turnips']['loan_total'],'벨')
record('V1','기존 시점 기록',4,len(v),'시점',details='이번 화면 재확인 0건')
for _,p in read(tab/'21_acnh_motivation_published.csv').iterrows():
    for k,lab in [('competition_approx','경쟁 동기'),('recreation_approx','여가 동기')]:
        record('C1',p.country+' '+lab,p.n,p[k],'점',details='그림 판독 근삿값')
for _,p in read(tab/'22_esa_korea_global.csv').iterrows():
    record('C2',p.metric,'한국 1,005 / 전체 24,216',p.gap_pp,'%p',details='한국-한국 포함 전체')
for _,p in goals.iterrows():
    record('S1',p.x+' × '+p.y,p.n,p.rho,'ρ',p.lo,p.hi,'빈도 통제' if pd.notna(p.control) else '무통제')
for _,p in diff.iterrows():
    record('S1','즐거움-재미 상관 차이',p.n,p.delta_rho,'Δρ',p.lo,p.hi,'3,000회 '+p.control)
record('S1','즐거움-재미 상관 차이',640,m['psych']['delta_rho'],'Δρ',*m['psych']['delta_ci'],'기본 5,000회')
record('S1','점수 일치',640,m['psych']['same'],'명')
record('S1','비가중 일치도',640,read(ext/'02_agreement.csv').iloc[0].kappa,'κ')
for col in ['window_equal','window_reversed','window_increasing','window_end_before_lower']:
    record('O1',col,39484,int(q[col]),'세션')
for _,p in sens.iterrows():
    record('O1',p.y,p.n,p.rho,'ρ',p.lo,p.hi,f'{p["sample"]} / {p.sessions}세션 / {p.ids} ID')
for _,p in boots.iterrows():
    lab=f'국가당 최소 {int(p.min_country_n)}명'
    n=int(p.korea_n+p.other_n)
    record('D1','한국 거주-기타',n,p.gap,'점',p.lo,p.hi,lab+' / 2,000회')
    record('D1','표준화 평균차',n,p.cohen_d,'Cohen d',details=lab)
for _,p in models.iterrows():
    record('D1','한국 거주 지표 계수',p.n,p.beta,'점',p.lo,p.hi,p.model+' / HC3')
for group in ['korea_mean','other_weighted','other_equal']:
    record('D1',group,{'korea_mean':93,'other_weighted':13540,'other_equal':'60개국'}[group],m['discount'][group],'점')
record('D1','국가 내 제곱합 비율',13633,100*read(ext/'03_quality.csv').iloc[0].within,'%')
for _,p in read(ext/'03_anomalies.csv').iterrows():
    record('D1',p.indicator,p.n,100*p.rate,'%',details=p.group+' / 항목별 유효 응답')
for k,id,unit in [('rt','N1','초'),('roi','N2','Z')]:
    v0=m[k]
    for name in ['money','social']:
        record(id,name,v0['n'],v0[name],unit)
    record(id,'사회-금전',v0['n'],v0['mean_delta'],unit,v0['lower95'],v0['upper95'],'개인별 차이 25,000회')
    record(id,'대응 효과크기',v0['n'],v0['dz'],'dz',v0['dz_low'],v0['dz_high'])
    record(id,'부호반전 양측 p',v0['n'],v0['p'],'p')
record('N2','RT 표본과 중복',44,m['roi']['rt_overlap'],'명')
record('N3','선택 대비 최대 Z',44,m['map']['peak'],'Z',details='MNI '+str(m['map']['xyz'])+' mm')
record('N3','비영 복셀',325325,m['map']['nonzero'],'복셀')
for _,p in read(tab/'25_kang_published_vmpfc.csv').iterrows():
    record('N4',p.country+' '+p.income,p.n,p.gain_minus_loss,'모수 차이',details=f'논문 내 이득-손실 / p={p.p_published}')
for _,p in read(tab/'26_pisa_school_context.csv').iterrows():
    record('P1',str(p.year)+' '+p.indicator,'한국 / OECD',p.gap_pp,'%p')
for _,p in read(tab/'27_svo_country_counts.csv').iterrows():
    for key in ['prosocial','competitive']:
        record('P2',p.country+' '+key,p.recruited,p[key+'_all_pct'],'%',details='미분류 포함')
record('P3','사교육 참여율 변화','2024·2025년',m['society_context']['education_participation_change_pp'],'%p')
frame=pd.DataFrame(rows)
frame['지표']=frame['지표'].replace({'window_equal':'시작과 종료 동일','window_reversed':'시작이 종료보다 늦음','window_increasing':'시작이 종료보다 이름','window_end_before_lower':'종료가 관찰창 이전','korea_mean':'한국 거주 평균','other_weighted':'기타 응답자 평균','other_equal':'기타 국가 동일 가중 평균','money':'금전 조건','social':'사회 조건','presbias':'현재편향','absolmag':'금액 효과','gainloss':'이득·손실','delayspeed':'지연·앞당김','subaddit':'하위가산성'})
for key,name in {'fast_goal':'빠른 목표 달성 체감','enjoyment':'즐거움','fun':'재미','competence':'유능감','autonomy':'자율성','boredom':'지루함','success':'성공감','happiness':'행복감','competitive':'경쟁형','prosocial':'친사회형'}.items():
    frame['지표']=frame['지표'].str.replace(key,name,regex=False)
for key,name in {'no_reverse':'역전만 제외','strict':'엄격','main':'기본','age_gender_income':'연령·성별·소득순위','age_gender':'연령·성별','frequency':'빈도 보정','raw':'무보정'}.items():
    frame['산출조건']=frame['산출조건'].str.replace(key,name,regex=False)
assert frame['값'].notna().all()
assert frame['95%하한'].isna().equals(frame['95%상한'].isna())
frame.to_csv(root/'FINAL_VERIFIED_RESULTS.csv',encoding='utf-8-sig',index=False,float_format='%.10g')
for group,path,n in [('basic',base/'graphs',24),('extension',ext,4),('future',adv,6),('video',base,1)]:
    images=sorted(path.glob('*.png'))
    assert len(images)==n
    for file in images:
        with Image.open(file) as image:
            image.verify()
        dest=root/'graphs'/group/file.name
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(file,dest)
print('Verified',len(rows),'metrics, 35 PNGs, 10 video links. Frame review pending.')
