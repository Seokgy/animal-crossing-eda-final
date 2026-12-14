from shared import *
rows=[]
for p in sorted((D/'data/raw/reward').glob('sub-*/func/*_events.tsv')):
    t=pd.read_csv(p,sep='\t')
    rt=np.array([])
    if len(t):
        ok=t.trial_type.eq('decision')&t.resp.isin(['left','right'])&t.rt.gt(0)&t.rt.le(t.duration)
        rt=t.rt[ok].values
    rows.append([p.name.split('_')[0],p.name.split('_')[1][5:],len(t),len(rt),np.median(rt) if len(rt) else np.nan])
a=pd.DataFrame(rows,columns=['id','task','rows','valid','rt'])
assert len(a)==118 and a.valid.sum()==6715 and a.rows.sum()==13688
csv(a,'valid_trials',L)
rt=a.pivot(index='id',columns='task',values='rt').dropna()
roi=read(D/'data/raw/brain/zstat-data.csv').pivot(index='sub',columns='task',values='zstat').dropna()
assert len(rt)==57 and len(roi)==44 and roi.index.isin(rt.index).all()
p=rt.add_suffix('_rt').join(roi.add_suffix('_roi'),how='inner',validate='one_to_one')
assert len(p)==44
p['x']=p.socialdoors_rt-p.doors_rt
p['y']=p.socialdoors_roi-p.doors_roi
csv(p.reset_index(),'joined_pairs',L)
def fence(s):
    l,h=s.quantile([.25,.75])
    return s.between(l-1.5*(h-l),h+1.5*(h-l))
paired=[]
for name,g,unit,title,step,src in [('reaction_time',rt,'초','선택 반응시간','참가자별 중앙값','OpenNeuro ds004920 v1.1.3'),('roi',roi,'Z','복측선조체 ROI','저자 제공 피드백 관련 통계','DVS-Lab  ·  Wyngaarden et al. (2024)')]:
    diff=g.socialdoors-g.doors
    for case,sel in [('all',diff),('IQR',diff[fence(diff)])]:
        boot=np.random.default_rng(4920).choice(sel,size=(25000,len(sel)))
        bm=boot.mean(1)
        lo,hi=np.quantile(bm,[.025,.975])
        dl,dh=np.quantile(bm/boot.std(1,ddof=1),[.025,.975])
        r=dict(measure=name,filter=case,n=len(sel),money=g.loc[sel.index,'doors'].mean(),social=g.loc[sel.index,'socialdoors'].mean(),mean=sel.mean(),lo=lo,hi=hi,dz=sel.mean()/sel.std(),dz_lo=dl,dz_hi=dh)
        paired.append(r)
    f=paired[-2]
    for private in [False,True]:
        fig,axs=plt.subplots(1,3,figsize=(13,4.9),gridspec_kw={'width_ratios':[1,1.35,1]})
        ax=axs[0]
        values=[g.doors,g.socialdoors]
        if private:
            ax.plot([1,2],np.array(values),color=grey,linewidth=.75,alpha=.44)
            ax.plot([1,2],[s.mean() for s in values],lw=3,marker='o',color=green)
        else:
            v=ax.violinplot(values,widths=.82,showextrema=False)
            for shape,col in zip(v['bodies'],[blue,red]):
                shape.set_facecolor(col)
                shape.set_alpha(.4)
            ax.boxplot(values,widths=.19,showfliers=False,medianprops={'color':ink,'lw':2})
        ax.set(xticks=[1,2],xticklabels=['금전','사회'],ylabel=step+' ('+unit+')',title='동일인 연결 · 평균선' if private else '조건별 분포 · 중앙값')
        axs[1].hist(diff,bins=10,color=green,edgecolor='white')
        axs[1].axvline(0,color=ink,ls='--')
        axs[1].axvline(f['mean'],color=red,lw=2)
        axs[1].set(title='개인 내 차이',xlabel='사회 - 금전 ('+unit+')',ylabel='참가자 수 (명)')
        axs[1].yaxis.get_major_locator().set_params(integer=True)
        ax=axs[2]
        ax.axvline(0,color=grey,ls='--')
        for j,row in enumerate(paired[-2:]):
            mu=row['mean']
            ax.errorbar(mu,1-j,xerr=[[mu-row['lo']],[row['hi']-mu]],fmt='o',color=blue,capsize=4)
            ax.text(.5,1-j+.15,f"{mu:+.3f}  [{row['lo']:.3f}, {row['hi']:.3f}]",transform=ax.get_yaxis_transform(),ha='center',fontsize=9)
        ax.set(title='평균 차이와 95% 구간',yticks=[1,0],yticklabels=[f'전체 {len(g)}명',f'IQR {len(sel)}명'],ylim=(-.45,1.5),xlabel='사회 - 금전 ('+unit+')')
        ax.margins(x=.15)
        save(fig,name,name+('_paired_local' if private else '_enhanced'),title+f"   |   대응 {len(g)}명",f"금전 {f['money']:.3f}   ·   사회 {f['social']:.3f} {unit}     /     차이 {f['mean']:+.3f} {unit}     /     대응 dz = {f['dz']:.3f}",src+'    |    주황선은 평균 차이, 점선은 0    ·    IQR은 차이값 기준 탐색적 제외    ·    개인 단위 재표집 25,000회',private)
csv(pd.DataFrame(paired),'paired')
keep=fence(p.x)&fence(p.y)
results=[]
for key,z in [('all',p),('IQR',p[keep])]:
    r=corr(z.x,z.y)
    rho=stats.spearmanr(z.x,z.y).statistic
    assert np.isclose(rho,z.x.rank().corr(z.y.rank()))
    rng=np.random.default_rng(705)
    x=z.x.rank().values
    y=z.y.rank().values
    x=(x-x.mean())/np.linalg.norm(x-x.mean())
    y=(y-y.mean())/np.linalg.norm(y-y.mean())
    perm=rng.permuted(np.tile(y,(25000,1)),axis=1)@x
    r['permutation_p']=(1+(abs(perm)>=abs(rho)-1e-12).sum())/25001
    results.append(dict(filter=key,**r))
csv(pd.DataFrame(results),'brain_behavior')
print(results)
for priv in [True,False]:
    fig,axes=plt.subplots(1,2,figsize=(11.8,5.2))
    if priv:
        for sl,col,lab in [(keep,blue,'기준 안'),(~keep,red,'IQR 경계 밖')]:
            axes[0].scatter(p.x[sl],p.y[sl],color=col,s=42,label=lab,alpha=.8)
        axes[0].axhline(0,color=grey,ls=':',zorder=0)
        axes[0].axvline(0,color=grey,ls=':',zorder=0)
        axes[0].set(xlabel='선택 RT 차이 (초)',ylabel='피드백 ROI 차이 (Z)',title='개별 관측값 · 로컬 전용')
        axes[0].legend(fontsize=9)
    else:
        xt=['RT 차이 < 0','RT 차이 ≥ 0']
        yt=['ROI 차이 < 0','ROI 차이 ≥ 0']
        counts=pd.crosstab(p.y.ge(0),p.x.ge(0)).values
        if counts.min()>=5:
            axes[0].imshow(counts,cmap='Blues',vmin=0,vmax=counts.max()*1.2,origin='lower',aspect='auto')
            for j in range(2):
                for k in range(2):axes[0].text(k,j,f'{counts[j,k]}명',ha='center',va='center',color='white' if counts[j,k]>.7*counts.max() else ink,fontsize=15)
            axes[0].set(xticks=[0,1],yticks=[0,1],xticklabels=xt,yticklabels=yt,title='차이 부호별 인원')
        else:
            axes[0].barh(['선택 RT','피드백 ROI'],[p.x.ge(0).sum(),p.y.ge(0).sum()],color=[blue,green])
            axes[0].set(xlim=(0,len(p)),xlabel='참가자 수 (명)',title='사회 조건 값이 금전 이상인 인원')
    ax=axes[1]
    ax.axvline(0,ls='--',color=grey)
    for i,r in enumerate(results):
        mu=r['rho']
        ax.errorbar(mu,1-i,xerr=[[mu-r['lo']],[r['hi']-mu]],color=green,fmt='o',capsize=5)
        ax.text(.5,1-i+.16,f"ρ = {mu:+.3f}   [{r['lo']:.3f}, {r['hi']:.3f}]",transform=ax.get_yaxis_transform(),ha='center')
    ax.set(xlim=(-1,1),ylim=(-.45,1.5),yticks=[1,0],yticklabels=['전체 44명',f'IQR {keep.sum()}명'],title='순위상관과 95% 구간',xlabel='Spearman ρ')
    save(fig,'brain_behavior','linked_scatter_local' if priv else 'linked_enhanced','선택 시간이 더 길었던 사람은 피드백 반응도 더 컸을까?', '공통 참가자 44명   |   두 차이는 모두 사회 - 금전   ·   선택과 결과는 서로 다른 단계', 'OpenNeuro ds004920 × DVS-Lab  |  참가자 단위 재표집 10,000회  ·  IQR은 두 차이 중 하나라도 경계를 벗어나면 제외',priv)
