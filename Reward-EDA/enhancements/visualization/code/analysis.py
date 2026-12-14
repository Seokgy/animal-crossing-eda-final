from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'neuroscience/code'))
from shared import *
import pyreadr
F=V/'tables'
raw=D/'data/raw'
folder=next(raw.glob('*옥스퍼드*'))
logs=pd.read_csv(next(folder.glob('telem*.txt')),sep='\t',dtype={'hashed_id':'string'})
assert set(logs.application_id_hex)=={'01006f8002326000'}
s=pyreadr.read_r(str(folder/'formr.rds'))[None]
s=s[s.code.notna()&~s.code.duplicated(False)].copy()
s.created=pd.to_datetime(s.created,utc=True)
for k in ['enjoyment_attention','enjoymen_boring']:s[k]=8-s[k]
for k,prefix in [('enjoyment','enjoymen'),('competence','competence_'),('autonomy','autonomy_')]:
    items=s.filter(regex='^'+prefix)
    assert items.shape[1]==(4 if k=='enjoyment' else 3)
    s[k]=items.where(items.isin(range(1,8))).mean(axis=1)
for k,t in [('start','lc_recorded_at'),('end','nc_recorded_at')]:
    logs[k]=pd.to_datetime(logs[t],format='%m/%d/%Y %H:%M',errors='coerce').dt.tz_localize('America/Los_Angeles',ambiguous='NaT',nonexistent='NaT').dt.tz_convert('UTC')
logs['hours']=logs.duration/3600
clean=logs.drop_duplicates().dropna(subset=['hashed_id','start','end']).query('hours>0')
j=clean.merge(s[['code','created','enjoyment','competence','autonomy']],left_on='hashed_id',right_on='code',validate='m:1')
w=j[(j.start>=j.created-pd.Timedelta(days=14))&(j.start<j.created)&(j.end<j.created)]
effects=read(X/'01_time_psych.csv')
steps=[['원시 세션',len(logs),logs.hashed_id.nunique()],['중복·시각 정리',len(clean),clean.hashed_id.nunique()],['설문 연결',len(j),j.code.nunique()]]
for name,lab,df in [('main','14일 기본',w),('no_reverse','역전 제외',w[w.start<=w.end]),('strict','엄격 기준',w[(w.start<w.end)&(w.hours<=24)])]:
    a=df.groupby('code').agg(hours=('hours','sum'),enjoyment=('enjoyment','first'),competence=('competence','first'),autonomy=('autonomy','first'))
    assert a.hours.max()<=336
    if name=='main':people=a.copy()
    steps.append([lab,len(df),len(a)])
    for v in effects[effects['sample']==name].itertuples():
        pair=a[['hours',v.y]].dropna()
        assert len(pair)==v.n and abs(stats.spearmanr(*pair.values.T).statistic-v.rho)<1e-8
check=read(X/'01_quality.csv').iloc[0]
assert (w.start>w.end).sum()==check.window_reversed and (w.start==w.end).sum()==check.window_equal
csv(pd.DataFrame(steps,columns=['stage','sessions','ids']),'flow',F)
fig,axs=plt.subplots(1,2,figsize=(11,5.4))
for j,(ax,unit,col) in enumerate(zip(axs,['세션 수 (건)','고유 이용자 수 (명)'],[blue,green])):
    count=[k[j+1] for k in steps]
    bars=ax.barh(range(6),count,color=[grey]*3+[col]*3)
    ax.bar_label(bars,labels=[f'{n:,}' for n in count],padding=5)
    ax.set(yticks=range(6),yticklabels=[k[0] for k in steps],xlim=(0,max(count)*1.26),xlabel=unit)
    ax.invert_yaxis()
save(fig,'general','log_flow_enhanced','설문 전 14일에 포함되는 기록은 얼마나 남을까?',f'설문 6,011행 중 연결 키가 고유한 {len(s):,}행 사용    ·    역전 제외는 동일 시각 유지    ·    엄격 기준은 시작 < 종료 및 24시간 이하','Johannes et al. (2021)  ·  미국 모집    |    14일 기본 기록에서 시작과 종료가 같은 세션 33,799건, 실제 역전 3,179건')
fig,axs=plt.subplots(2,2,figsize=(11.6,7.7))
hours=people.hours
edges=[0,.5,1,2,5,10,20,40,80,np.inf]
bins=pd.cut(hours,edges,right=False)
counts=bins.value_counts(sort=False)
axs[0,0].bar(range(len(counts)),counts,color=grey)
axs[0,0].set(xticks=range(len(counts)),xticklabels=['0','.5','1','2','5','10','20','40','80+'],ylabel='인원 (명)',xlabel='시간 구간의 하한 (시간)',title=f'이용시간 중앙값 {hours.median():.2f}시간  ·  {len(people):,}명')
csv(counts.rename_axis('hours').reset_index(name='n'),'play_hours',F)
rows=[]
for ax,y,label in zip(axs.flat[1:],['enjoyment','competence','autonomy'],['즐거움','유능감','자율성']):
    g=people.groupby(pd.qcut(hours,10,duplicates='drop'),observed=True)[y].agg(['count','mean','std'])
    r=effects[(effects['sample']=='main')&(effects.y==y)].iloc[0]
    g['outcome']=y
    rows.append(g.reset_index())
    ax.errorbar(np.arange(1,len(g)+1),g['mean'],yerr=1.96*g['std']/np.sqrt(g['count']),fmt='o-',color=green,capsize=3)
    ax.set(ylim=(1,7),xticks=range(1,11),xlabel='이용시간 10분위 (낮음 → 높음)',ylabel='응답 평균 (1~7점)',title=f'{label}   n={r.n:,}   ρ={r.rho:.3f}')
csv(pd.concat(rows),'play_deciles',F)
save(fig,'general','play_enhanced','이용시간이 긴 집단은 어떻게 응답했을까?','기본 조건   |   구간별 점은 평균, 막대는 평균의 정규근사 95% 구간   ·   ρ는 개인 단위 순위상관','Johannes et al. (2021)   |   시간 구간의 폭은 서로 다름   ·   10분위 평균을 개인별 변화로 해석하지 않음')
fig,axs=plt.subplots(1,2,figsize=(11.8,4.7))
for i,name in enumerate(['main','no_reverse','strict']):
    sub=effects[effects['sample']==name]
    c=[blue,green,red][i]
    axs[0].barh(2-i,sub.n.iloc[0],color=c)
    axs[0].text(sub.n.iloc[0]+45,2-i,f'{sub.n.iloc[0]:,}명',va='center')
    axs[1].errorbar(sub.rho,np.arange(3)+(1-i)*.2,xerr=[sub.rho-sub.lo,sub.hi-sub.rho],fmt='o',color=c,capsize=3)
axs[0].set(yticks=[2,1,0],yticklabels=['기본','역전 제외','엄격'],xlabel='즐거움 유효 응답자 (명)',xlim=(0,3000))
axs[1].set(yticks=[0,1,2],yticklabels=['즐거움','유능감','자율성'],xlabel='총시간과의 순위상관 ρ 및 95% 구간')
axs[1].axvline(0,ls=':',color=grey)
save(fig,'general','sensitivity_enhanced','시각 조건이 엄격해질수록 표본도 달라진다','파랑 기본   ·   녹색 역전만 제외   ·   주황 동일 시각과 역전, 24시간 초과 제외','Johannes et al. (2021)   |   유능감·자율성 n = 2,390 / 2,257 / 389    ·   개인 단위 1,000회 재표집')
a=read(B/'processed/02_survey_responses.csv')
hc=corr(a.success,a.happiness,3000,642)
csv(pd.DataFrame([hc]),'success_happiness',F)
g=read(X/'02_goal.csv')
r=a[['fast_goal','fun','enjoyment','success','happiness','boredom','play_frequency']].dropna().rank().to_numpy()
x=np.c_[np.ones(len(r)),r[:,-1]]
err=r[:,:-1]-x@np.linalg.lstsq(x,r[:,:-1],rcond=None)[0]
np.testing.assert_allclose(np.corrcoef(err.T)[0,1:],g[g.control.notna()].rho,atol=1e-8)
tab=pd.crosstab(a.fun,a.enjoyment)
assert np.trace(tab)==430
fig,axs=plt.subplots(1,3,figsize=(13,5.3))
for i,(y,lab,c) in enumerate([('fun','재미',blue),('enjoyment','즐거움',red)]):
    axs[0].bar(np.arange(1,6)+(.19 if i else -.19),100*a[y].value_counts(normalize=True).sort_index(),.37,label=lab,color=c)
axs[0].legend()
axs[0].set(xticks=range(1,6),xlabel='응답 점수',ylabel='응답 비율 (%)',title='두 문항의 분포')
axs[1].imshow(tab,cmap='Blues',origin='lower')
for i in range(5):
    for j in range(5):axs[1].text(j,i,str(tab.iloc[i,j]),ha='center',va='center',color='white' if tab.iloc[i,j]>160 else ink)
axs[1].set(xticks=range(5),yticks=range(5),xticklabels=range(1,6),yticklabels=range(1,6),xlabel='즐거움 (점)',ylabel='재미 (점)',title='같은 사람의 응답 (명)')
for i in range(2):
    tmp=g.iloc[i:10:2]
    axs[2].errorbar(tmp.rho,np.arange(5)+(.11 if i else -.11),xerr=[tmp.rho-tmp.lo,tmp.hi-tmp.rho],color=green if i else grey,fmt='o',capsize=2)
axs[2].axvline(0,ls=':',color=grey)
axs[2].set(yticks=range(5),yticklabels=['재미','즐거움','성공감','행복감','지루함'],title='빠른 목표 달성 체감과의 관계',xlabel='순위상관 ρ와 95% 구간')
save(fig,'general','fun_enhanced','재미와 즐거움   |   점수가 같은 응답자는 640명 중 430명','문항 간 ρ = 0.618    ·    오른쪽 회색은 전체 640명, 녹색은 이용 빈도 보정 636명','Vuong et al. (2021)    |    자기보고 문항 F4, F20, F21 및 D5    ·    실제 목표 달성 시간은 측정하지 않음')
print('success_happiness',hc)
