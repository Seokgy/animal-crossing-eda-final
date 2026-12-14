from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'neuroscience/code'))
from shared import *
T=B/'tables'
F=V/'tables'
items=read(B/'processed/01_game_items.csv')
prices=items.groupby('category').median_bells
quant=prices.quantile([0,.25,.5,.75,1]).unstack().sort_values(.5)
csv(quant.reset_index(),'item_quartiles',F)
loan=read(T/'05_loans.csv')
week=read(T/'04_turnip_weekly.csv').query('complete')
fig,axs=plt.subplots(1,3,figsize=(13.2,5.4))
for i,(name,row) in enumerate(quant.iterrows()):
    axs[0].plot([row.iloc[1],row.iloc[3]],[i,i],color=blue,lw=5)
    axs[0].scatter(row.iloc[2],i,color=red,zorder=3)
axs[0].set(yticks=range(len(quant)),yticklabels=quant.index,xlabel='가격 (벨)',title='품목 중앙값과 중간 50%')
axs[1].hist(week.best_margin,bins=18,color=green)
axs[1].axvline(0,color=red,ls='--')
axs[1].set(title='주간 최고 매도가 - 매입가',xlabel='사후 가격 차이 (벨/개)',ylabel='주 수')
axs[2].bar(range(7),loan['대출금_벨']/1e4,color=grey,label='단계별')
axs[2].plot(range(7),loan['누적대출_벨']/1e4,'o-',color=red,label='누적')
axs[2].set(xticks=range(7),xticklabels=range(1,8),title='주택 확장 비용',xlabel='주택 단계',ylabel='만 벨')
axs[2].legend()
save(fig,'general','economy_enhanced','경제활동이 게임의 목표가 되는 조건','아이템 1,458종   ·   한 섬의 완전 관찰 104주   ·   주택 대출 7단계','ACNHAPI  ·  Miller  ·  Nookipedia    |    주황 점은 품목 중앙값, 파란 선은 사분위 범위   ·   주간 최고가는 사후에만 알 수 있다.')
pr=read(D/'data/raw/turnips.csv')
pr.date=pd.to_datetime(pr.date)
pr['week']=(pr.date-pd.to_timedelta((pr.date.dt.day_of_week+1)%7,unit='D')).dt.strftime('%Y-%m-%d')
pr=pr[pr.week.isin(week.week)]
assert not pr.duplicated(['date','time']).any()
pr['phase']=pr.time.map({'5:00 a.m.':0,'8:00 a.m.':1,'12:00 p.m.':2})
assert pr.phase.notna().all()
matrix=np.array([a.sort_values(['date','phase']).price.values for _,a in pr.groupby('week')],float)
assert matrix.shape==(104,13) and np.isfinite(matrix).all()
buy=matrix[:,0]
quotes=matrix[:,1:]
rules=[]
for i,day in enumerate(['월','화','수','목','금','토']):
    rules.append((day+' 오후 고정',quotes[:,2*i+1]))
for pct in (10,25,50):
    sales=[]
    for cost,seq in zip(buy,quotes):
        for sell in seq:
            if 100*sell>=(100+pct)*cost:break
        sales.append(sell)
    rules.append((f'+{pct}% 첫 도달',np.array(sales)))
summary=[]
for label,sold in rules:
    ret=100*(sold/buy-1)
    summary.append([label,len(ret),ret.mean(),np.median(ret),ret.std(ddof=1),int((ret<0).sum())])
st=pd.DataFrame(summary,columns=['rule','n','mean_pct','median_pct','sd_pct','negative_weeks'])
csv(st,'turnip_scenarios',F)
print(st)
fig,ax=plt.subplots(figsize=(10.3,5.6))
ax.axvline(0,ls=':',color=grey)
for j,r in st.iterrows():
    ax.plot([r.mean_pct,r.median_pct],[j,j],color=grey)
ax.scatter(st.mean_pct,range(9),color=blue,label='평균',s=60,zorder=3)
ax.scatter(st.median_pct,range(9),color=red,label='중앙값',marker='D',s=40,zorder=4)
ax.set(yticks=range(9),yticklabels=st.rule,xlabel='한 개당 주별 가상 매매 가격 변화율 (%)')
ax.invert_yaxis()
ax.legend(loc='upper left',bbox_to_anchor=(1,1))
save(fig,'general','turnip_rules_enhanced','무 가격 기록으로 비교한 가상 매도 규칙','한 섬 104주   |   목표에 도달하지 않으면 토요일 오후 가격을 적용   ·   거래비용과 섬 이동은 제외','Miller, stevedata    |    관찰이 완전한 주만 사용한 회고적 시나리오다. 실제 투자 수익과 이용자 행동을 측정하지 않았다.')
a=read(D/'results/future_reward_advanced/02_country_summary.csv')
csv(a,'country_summaries',F)
k=a.query('Residence=="South_Korea"').iloc[0]
o=a.query('Residence!="South_Korea"')
sample=o['mean'].dot(o.n)/o.n.sum()
boot=read(X/'03_bootstrap.csv')
model=read(X/'03_model.csv').query('term=="korea"').iloc[-1]
assert abs(k['mean']-sample-boot.gap.iloc[0])<1e-8
fig,axs=plt.subplots(1,2,figsize=(12,5.2))
ax=axs[0]
ax.scatter(o.n,o['mean'],alpha=.7,color=red,s=24)
ax.scatter(k.n,k['mean'],color=blue,s=90,marker='D')
ax.axhline(sample,lw=1,color=ink,label=f'기타 응답자 {sample:.3f}')
ax.axhline(o['mean'].mean(),lw=1,color=green,ls='--',label=f'기타 국가 동일 가중 {o["mean"].mean():.3f}')
ax.set(xlabel='거주국별 표본 수 (명)',ylabel='평균 시간할인 점수',title='국가별 표본 규모와 평균')
ax.legend(fontsize=9,loc='upper right')
ax=axs[1]
for i,(est,l,h) in enumerate([(t.gap,t.lo,t.hi) for t in boot.itertuples()]+[(model.beta,model.lo,model.hi)]):
    ax.errorbar(est,3-i,xerr=[[est-l],[h-est]],fmt='o',color=green if i==3 else blue,capsize=4)
ax.axvline(0,color=grey,ls='--')
ax.set(yticks=range(4),yticklabels=['OLS 보정','국가 ≥ 75명','국가 ≥ 50명','전체'],xlabel='한국 거주 - 기타 (점) 및 95% 구간',title='분석 조건을 바꾼 결과')
ax.margins(y=.18)
save(fig,'general','delay_enhanced','평균의 차이와 그 불확실성','파란 마름모 한국 거주 93명   ·   주황 원 기타 60개국 13,540명   |   높은 점수는 즉시 이득과 지연 손실 방향','Ruggeri et al. (2022)    |    평균차는 개인 재표집 2,000회, 보정은 HC3 구간    ·    국가 내 의존성 미반영')
