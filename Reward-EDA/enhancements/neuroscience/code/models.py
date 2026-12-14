from shared import *
from matplotlib.patches import FancyBboxPatch
def box(ax,x,y,w,h,t,s,c=green):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.004,rounding_size=.012',facecolor=c+'0D',edgecolor=c,lw=1.3))
    ax.text(x+w/2,y+h*.68,t,fontsize=12,ha='center',va='center',weight='bold',color=c)
    ax.text(x+w/2,y+h*.3,s,fontsize=10,ha='center',va='center',linespacing=1.5)
def arrow(ax,x,y,u,v):
    ax.annotate('',xy=(u,v),xytext=(x,y),arrowprops={'arrowstyle':'-|>','color':grey,'lw':1.6})
fig,ax=plt.subplots(figsize=(12.2,6.4))
ax.axis('off')
for i,(t,s) in enumerate([('01   보상 기대','예상 가치와 노력 비용'),('02   행동 선택','지금의 행동을 고르기'),('03   목표 수행','시도와 달성 여부'),('04   결과 확인','얻은 결과를 평가'),('05   예측오차와 학습','예상과 달랐던 만큼 갱신'),('06   이후 선택','갱신된 가치와 습관의 영향')]):
    j=i if i<3 else 5-i
    box(ax,.012+.345*j,.72 if i<3 else .4,.283,.23,t,s,green if i<3 else blue)
for x in [.30,.645]:
    arrow(ax,x,.835,x+.053,.835)
    arrow(ax,x+.053,.515,x,.515)
arrow(ax,.845,.71,.845,.64)
arrow(ax,.158,.64,.158,.71)
ax.text(.01,.29,'관련 영역의 역할',fontweight='bold',fontsize=12)
for j,t in enumerate(['VTA   일부 도파민 신경세포의 예측오차 신호','VS · NAcc   기대 가치와 접근 동기','전전두피질   목표와 선택지의 가치 평가','등쪽선조체   행동과 결과의 연결, 습관']):
    ax.text(.01+.5*(j%2),.17-.105*(j//2),t,fontsize=11)
save(fig,'reward_system','learning_enhanced','기대와 결과의 차이가 다음 선택을 바꿀 수 있다','문헌 기반 개념도   |   화살표는 설명을 위한 처리 순서이며 신경 섬유의 경로나 측정된 인과 효과를 나타내지 않는다.','Berridge et al.  ·  PMC3131314   /   Striatal circuits, PMC7231228    |    이번 분석에서 도파민 농도나 학습률은 측정하지 않았다.')
fig,ax=plt.subplots(figsize=(12,6.5))
ax.axis('off')
for i,(t,s,c) in enumerate([('금전 과제','문 2개 중 선택',blue),('사회 과제','또래 얼굴 2개 중 선택',red)]):
    y=.72-i*.29
    box(ax,.015,y,.255,.21,t,s,c)
    box(ax,.36,y,.26,.21,'선택 단계','자극 제시 후 버튼 응답',c)
    box(ax,.71,y,.27,.21,'피드백 단계','0.50달러 이득 / 0.25달러 손실' if i==0 else '긍정 또는 부정 평가',c)
    for x in [.28,.63]:arrow(ax,x,y+.105,x+.07,y+.105)
for i,(t,s) in enumerate([('① 행동 · 57명','선택 시 반응시간 (초)\\n개인별 중앙값 비교'),('② 선택 지도 · 44명','사회 선택과 금전 선택의\\n기준선 대비 차이 (집단 Z)'),('③ 피드백 ROI · 44명','VS 관련 저자 요약 Z\\n이득과 손실 대비')]):
    box(ax,.015+i*.333,.04,.30,.26,t,s.replace('\\n','\n'))
save(fig,'experiment','task_enhanced','같은 실험에서 무엇을 언제 측정했을까?','OpenNeuro 59명 자료   |   과제당 60시행 설계, 각 결과 50%   ·   두 과제를 모두 수행한 사람끼리 비교','Wyngaarden et al. (2024), Table 1  ·  ds004920  ·  NeuroVault 790566    |    ROI 44명 전원이 행동 분석에 포함됨')
k=read(B/'tables/25_kang_published_vmpfc.csv')
fig,ax=plt.subplots(figsize=(10,5.4))
for j,(_,r) in enumerate(k.iterrows()):
    y=3-j
    c=blue if j<2 else red
    ax.plot([r.loss,r.gain],[y,y],color=c,lw=2)
    ax.scatter(r.loss,y,s=75,edgecolors=c,facecolors='white',zorder=3,linewidth=2)
    ax.scatter(r.gain,y,s=75,color=c,zorder=3)
    ax.text(.78,y,f'차이 {r.gain_minus_loss:+.2f}    p={r.p_published:.3f}',va='center',fontsize=10)
ax.set(yticks=range(4),yticklabels=(k.country+' · '+k.income)[::-1],xlabel='vmPFC 모수 추정치',xlim=(-.56,1.29),ylim=(-.5,3.5))
ax.axvline(0,color=grey,lw=.85,ls=':')
save(fig,'cultural_neuroscience','comparison_enhanced','상대 수익과 절대 수익을 분리해 읽기','한국과 미국 여성 각 11명   |   채운 원은 이득, 빈 원은 손실   ·   차이 = 이득 - 손실','Kang et al. (2013), Fig. 4    |    논문 보고값 재시각화    ·    p는 조건 내 비교이며 집단 간 검정과 구분')
