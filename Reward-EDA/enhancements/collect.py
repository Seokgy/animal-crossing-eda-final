from pathlib import Path
import pandas as pd,json
e=Path(__file__).resolve().parent
r=e.parent
d=e/'documentation'
d.mkdir(exist_ok=True)
a=e/'neuroscience/tables'
v=e/'visualization/tables'
data=pd.read_csv(r/'FINAL_DATA_REGISTRY.csv',dtype=str,keep_default_na=False).set_index('ID')
templates=pd.read_csv(e/'neuroscience/references/templates.csv').set_index('file')
for k,fn,name,u,method,caution,terms in [
('A1','aal.tgz','GIN AAL3v2 배포본','1 mm AAL3v1 라벨','최근접 격자 및 최대점 등거리 이웃','아틀라스 경계·판본 의존','GIN 지침·GPL. 라벨 도식에 출처 표시'),
('A2','mni.nii.gz','Nilearn 0.12.1 · ICBM152 2009a','대칭 표준 T1 1 mm','affine 좌표 변환과 배경 검사','개인별 정합 검증 불가','MNI 저작권 고지 동봉'),
('A3','seed-VS_thr5.nii.gz','DVS-Lab VS seed','3 mm 시드','양수 마스크와 선택 지도 중첩','ROI 추출 절차와 동일성 미확인','원파일 재배포 생략. 저자와 경로 표기')]:
    data.loc[k]=[name,templates.loc[fn,'url'],'표준 영상 1개','참조용 1개',u,'공간 행렬 확인',method,'위치 설명',caution,terms,'가공 그림과 집계만','_private/atlas/'+fn]
data.loc['N5']=['Wyngaarden 등 (2024) 과제 연결','https://doi.org/10.1093/scan/nsae033','N1 57명과 N2 44명','44명, 민감도 41명','x 선택 RT 차이, y 피드백 ROI 차이. 사회−금전','일대일 내부 결합, IQR 1.5배 양쪽 적용','순위상관, 순열 25000회, 사람별 재표집 10000회','뚜렷한 관련성 미검출','단계 차이·소표본','N1·N2 조건 함께 적용','집계만','N1 + N2']
data.loc['G2','분석기법']+=' 및 9개 매도 규칙 모의 계산'
data.loc['G2','한계']='실현 손익 미확인. 완전 관찰 주를 사후 선택한 모의 계산'
data.loc['G2','공개범위']='주간 요약 그림과 규칙별 집계'
data.loc['S1','분석기법']+=' 및 성공감·행복감 순위상관'
data.to_csv(d/'FINAL_DATA_REGISTRY.csv',encoding='utf-8-sig')
base=pd.read_csv(r/'FINAL_VERIFIED_RESULTS.csv',dtype=str,keep_default_na=False)
for k in ['G2','S1']:
    for col in data.columns:
        base.loc[base.ID==k,col]=data.loc[k,col]
out=[]
def row(k,key,n,x,unit,condition,l='',h=''):
    out.append([k,key,n,x,unit,l,h,condition,*data.loc[k].tolist()])
for t in pd.read_csv(a/'brain_behavior.csv').itertuples():
    row('N5','선택 RT와 ROI 차이의 순위상관',t.n,t.rho,'ρ',t.filter,t.lo,t.hi)
    row('N5','순열 양측 확률',t.n,t.permutation_p,'p',t.filter)
    row('N5','선형상관',t.n,t.pearson,'r',t.filter)
for t in pd.read_csv(a/'paired.csv').itertuples():
    if t.filter=='IQR':
        k,u=('N1','초') if t.measure=='reaction_time' else ('N2','Z')
        row(k,'사회−금전 평균차',t.n,t.mean,u,'IQR',t.lo,t.hi)
        row(k,'대응 효과크기',t.n,t.dz,'dz','IQR',t.dz_lo,t.dz_hi)
t=pd.read_csv(v/'success_happiness.csv').iloc[0]
row('S1','성공감과 행복감',int(t.n),t.rho,'ρ','비보정',t.lo,t.hi)
for t in pd.read_csv(v/'turnip_scenarios.csv').itertuples():
    for m,x,u in [('평균',t.mean_pct,'%'),('중앙값',t.median_pct,'%'),('표준편차',t.sd_pct,'%'),('손실 주',t.negative_weeks,'주')]:
        row('G2','모의 매도 '+m,t.n,x,u,t.rule)
q=next(z for z in json.loads((a/'geometry.json').read_text()).values() if isinstance(z,dict) and 'vs_intersection' in z)
row('A3','양의 선택 지도와 시드 교집합',q['vs_voxels'],q['vs_intersection'],'복셀','역치 적용 후')
row('A1','라벨 미할당',q['positive'],q['outside_AAL'],'복셀','최근접')
row('A2','표준 배경 내부',q['positive'],q['T1_nonzero'],'복셀','T1 비영')
final=pd.concat([base,pd.DataFrame(out,columns=base.columns)],ignore_index=True)
assert len(base)==107 and len(final)==157
final.to_csv(d/'FINAL_VERIFIED_RESULTS.csv',index=False,encoding='utf-8-sig',float_format='%.10g')
print(len(final),len(data))
