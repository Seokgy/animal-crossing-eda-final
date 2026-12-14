from pathlib import Path
import os,json,hashlib,sys
import matplotlib as mpl
mpl.use("Agg")
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats
E=Path(__file__).resolve().parents[2]
R=E.parent
D=R/'_private'
B=D/'rerun'
X=D/'results/extension'
N=E/'neuroscience'
V=E/'visualization'
L=D/'enhanced_local'
for p in (N/'tables',V/'tables',L,N/'references',E/'documentation'):p.mkdir(exist_ok=True,parents=True)
font=next(f for f in ['Malgun Gothic','AppleGothic','Noto Sans CJK KR','NanumGothic'] if f in {x.name for x in font_manager.fontManager.ttflist})
blue='#1864A5'
red='#BE5109'
green='#04796F'
grey='#65788A'
ink='#192F43'
mpl.rcParams.update({'font.family':font,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'font.size':10.5,'text.color':ink,'axes.labelcolor':ink,'axes.titlecolor':ink,'axes.edgecolor':'#A3B1BB','axes.titleweight':'bold','axes.titlepad':10,'axes.titlesize':12,'legend.frameon':False,'axes.axisbelow':True,'svg.fonttype':'path','pdf.fonttype':42,'svg.hashsalt':'acnh'})
def save(fig,section,key,title,sub,footer,private=False):
    path=L/'figures' if private else V/'figures' if section=='general' else N/'figures'/section
    path.mkdir(parents=True,exist_ok=True)
    H=fig.get_figheight()
    fig.suptitle(title,x=.035,y=1-.15/H,ha='left',va='top',fontsize=17,fontweight='bold')
    fig.text(.036,1-.55/H,sub,va='top',fontsize=10,color=grey)
    fig.text(.036,.12/H,footer,va='bottom',fontsize=9,color=grey)
    fig.tight_layout(rect=(.022,.38/H,.98,1-.90/H),w_pad=2,h_pad=2)
    for fmt in ['png','svg','pdf']:
        fig.savefig(path/(key+'.'+fmt),dpi=300,facecolor='white',bbox_inches='tight',pad_inches=.14)
    plt.close(fig)
    print(key,flush=True)
def csv(df,key,folder=N/'tables'):
    df.to_csv(folder/(key+'.csv'),index=False,encoding='utf-8-sig',float_format='%.10g')
def corr(x,y,n=10000,seed=414):
    a=np.array([x,y],dtype=float).T
    r=stats.spearmanr(*a.T)
    p=stats.pearsonr(*a.T)
    ix=np.random.default_rng(seed).integers(0,len(a),(n,len(a)))
    values=[]
    for chunk in np.array_split(ix,40):
        z=stats.rankdata(a[chunk],axis=1)
        z-=z.mean(axis=1,keepdims=True)
        values.extend((z[:,:,0]*z[:,:,1]).sum(1)/np.sqrt((z**2).sum(1).prod(1)))
    lo,hi=np.quantile(values,[.025,.975])
    return dict(n=len(a),rho=r.statistic,lo=lo,hi=hi,p_approx=r.pvalue,pearson=p.statistic,p_pearson=p.pvalue)
def read(p):return pd.read_csv(p)
