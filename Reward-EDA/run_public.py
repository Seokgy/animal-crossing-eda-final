"""Public subset of code/run_local.py. Only the inputs and output paths differ."""
import os
import hashlib
os.environ["MPLBACKEND"] = "Agg"
from pathlib import Path
import json
import gzip
import struct
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from IPython.display import display

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data"
# Verify just the input files. No dependency on published results or graphs.
manifest = pd.read_csv(RAW / "metadata/PUBLIC_FILES.csv").set_index("제출 경로")
inputs = [f"game_economy/acnh/{k}.json" for k in ("art", "bugs", "fish", "fossils", "houseware", "misc", "sea", "wallmounted")]
inputs += ["game_economy/loans.csv", "game_behavior/nishimura_country.csv", "game_behavior/esa_korea_global.csv",
           "cultural_neuroscience/kang_vmpfc.csv", "neuroscience/map_790566.nii.gz", "neuroscience/map_790566.json",
           "society/pisa_published.csv", "society/svo_published_counts.csv", "society/education_published.csv"]
for name in inputs:
    if hashlib.sha256((RAW / name).read_bytes()).hexdigest() != manifest.at["data/" + name, "sha256"]:
        raise ValueError(name)
OUTPUT = ROOT / "_private" / "public_rerun"
PROCESSED = OUTPUT / 'processed'
TABLES = OUTPUT / 'tables'
FIGURES = OUTPUT / 'graphs'
for folder in (PROCESSED, TABLES, FIGURES):
    folder.mkdir(parents=True, exist_ok=True)
for name in ('Malgun Gothic', 'Noto Sans CJK KR', 'AppleGothic', 'NanumGothic'):
    if any((f.name == name for f in font_manager.fontManager.ttflist)):
        plt.rcParams['font.family'] = name
        break
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'axes.unicode_minus': False, 'font.size': 11})
GREEN, BLUE, GOLD = ('#17695F', '#32798E', '#B97631')
EXPERIENCE = {'not at all': 1, 'slightly': 2, 'moderately': 3, 'fairly': 4, 'extremely': 5}

metrics = {}
def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def table(frame, name, folder=TABLES):
    frame.to_csv(folder / (name + '.csv'), index=False, encoding='utf-8-sig', float_format='%.9g')

def figure(fig, name, caption, bottom=0.07):
    fig.tight_layout(rect=(0, bottom, 1, 1))
    fig.text(0.025, 0.022, caption, fontsize=8.5, color='#43545B')
    fig.savefig(FIGURES / (name + '.png'), dpi=175, facecolor='white')
    plt.close(fig)


# G1, G3: selected source fields, not the final item or loan summaries
labels = {'fish': '물고기', 'bugs': '곤충', 'sea': '해산물', 'fossils': '화석', 'art': '미술품', 'houseware': '가구', 'misc': '소품', 'wallmounted': '벽걸이'}
rows = []
for kind, label in labels.items():
    for key, values in read_json(RAW / 'game_economy/acnh' / f'{kind}.json').items():
        for v in values if isinstance(values, list) else [values]:
            rows.append({'kind': kind, 'category': label, 'item': key, 'bells': v.get('sell-price', v.get('price')), 'rarity': v.get('availability', {}).get('rarity')})
variants = pd.DataFrame(rows)
variants['bells'] = pd.to_numeric(variants.bells, errors='coerce')
valid = variants.loc[variants.bells.ge(0)].copy()
items = valid.groupby(['kind', 'category', 'item'], sort=False).agg(variants=('bells', 'size'), median_bells=('bells', 'median'), min_bells=('bells', 'min'), max_bells=('bells', 'max'), distinct_prices=('bells', 'nunique')).reset_index()
price = items.groupby('category').median_bells.agg(n='size', median='median', minimum='min', maximum='max').reset_index()
audit = variants.groupby('category').agg(raw_rows=('item', 'size'), valid_price=('bells', 'count'), items=('item', 'nunique')).reset_index()
table(items, '01_game_items', PROCESSED)
table(price, '02_price_by_kind')
table(audit, '01_item_audit')
rarity = valid.dropna(subset=['rarity']).groupby(['category', 'rarity']).bells.agg(n='size', median='median').reset_index()
table(rarity, '03_price_by_rarity')
metrics['economy'] = {'raw': len(variants), 'valid': len(valid), 'items': len(items), 'missing_price': int(variants.bells.isna().sum())}
display(audit, price, rarity)
fig, ax = plt.subplots(figsize=(8, 4))
price.sort_values('median').plot.barh(x='category', y='median', legend=False, ax=ax, color=GREEN)
ax.set(xlabel='품목별 기본 판매가 중앙값 (벨)', ylabel='', title='8개 종류의 판매가 비교')
figure(fig, '01_item_price', 'ACNHAPI 8종 JSON · 같은 품목의 변형은 중앙값으로 통합')
fig, ax = plt.subplots(figsize=(8, 4))
for kind, group in rarity.groupby('category'):
    order = ['Common', 'Uncommon', 'Rare', 'Ultra-rare']
    ax.plot(order, group.set_index('rarity')['median'].reindex(order), 'o-', label=kind)
ax.legend()
ax.set(ylabel='기본 판매가 중앙값 (벨)', title='희귀도와 가격')
figure(fig, '02_item_rarity', '희귀도 기록이 있는 품목만 사용 · 희귀도는 실제 포획 확률이 아님')

loans = pd.read_csv(RAW / 'game_economy/loans.csv', usecols=['단계','대출금_벨','해당_단계_기본수납칸','출처'])
loans.insert(3, '누적대출_벨', loans['대출금_벨'].cumsum())
table(loans, '05_loans')
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(loans['단계'], loans['누적대출_벨']/10000, 'o-', color=GREEN)
ax.tick_params(axis='x', rotation=25)
ax.set(ylabel='누적 대출금 (만 벨)', title='주택 대출 단계')
figure(fig, '05_loans', 'Nookipedia 주택 대출표 전사본 · 실제 이용자 상환 이력 아님', bottom=0.17)

# C1, C2, N4: published inputs
nish = pd.read_csv(RAW / 'game_behavior/nishimura_country.csv')
assert nish.country.is_unique and nish.n.gt(0).all()
kr = nish.loc[nish.country.eq('대한민국')].iloc[0]
other = nish.loc[nish.country.ne('대한민국')]
table(nish, '21_acnh_motivation_published')
metrics['nishimura'] = {'korea_n': int(kr.n), 'other_n': int(other.n.sum()), 'table_total': int(nish.n.sum()), 'text_total': 1436, 'restriction_korea': float(kr.restriction_mean), 'restriction_other_weighted': float(np.average(other.restriction_mean, weights=other.n))}
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.barh(nish.country, nish.n, color=[GREEN] + [BLUE] * 4)
ax.invert_yaxis()
for i, r in nish.iterrows():
    ax.text(r.n + 12, i, str(r.n), va='center')
ax.set(xlim=(0, 1200), xlabel='응답자 수 (명)', title='동물의 숲 5개국 조사: 한국 포함')
figure(fig, '18_acnh_country_sample', 'Nishimura (2023) 표 3 전사 · 표 합계 1,437명, 본문 1,436명')
fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(len(nish))
w = 0.34
ax.bar(x - w / 2, nish.competition_approx, w, label='경쟁 동기', color=GREEN, hatch='//')
ax.bar(x + w / 2, nish.recreation_approx, w, label='여가 동기', color=BLUE, hatch='//')
ax.set(xticks=x, xticklabels=nish.country, ylim=(0, 5), ylabel='평균 점수 (약 1~5점)', title='동물의 숲 이용 동기: 공개 그림의 대략적 값')
ax.legend(loc='upper left', bbox_to_anchor=(1.01,1), frameon=False)
figure(fig, '19_acnh_motivation_approx', '원 논문 그림 1의 눈금 판독 근삿값 · 정확한 원응답·평균값 아님, 검정에 사용하지 않음')
fig, ax = plt.subplots(figsize=(8, 3.7))
ax.barh(nish.country, nish.restriction_mean, color=[GREEN] + [BLUE] * 4)
ax.invert_yaxis()
ax.set(xlim=(0, 5), xlabel='동의 정도 (1~5점)', title='방역 행동제한이 게임 시작 계기였는가?')
for i, r in nish.iterrows():
    ax.text(r.restriction_mean + 0.06, i, f'{r.restriction_mean:.2f}', va='center')
figure(fig, '20_acnh_restriction', 'Nishimura (2023) 표 4의 정확한 공개 평균 · 경쟁/상환 행동과는 다른 문항')
display(nish, metrics['nishimura'])

esa = pd.read_csv(RAW / 'game_behavior/esa_korea_global.csv')
assert esa[['korea_pct', 'global_pct']].apply(lambda x: x.between(0, 100)).all().all()
esa['gap_pp'] = esa.korea_pct - esa.global_pct
table(esa, '22_esa_korea_global')
metrics['esa'] = {'korea_n': 1005, 'global_n': 24216, 'countries': 21, 'global_includes_korea': True, 'happiness_gap_pp': int(esa.loc[esa.metric.eq('행복감'), 'gap_pp'].iloc[0])}
fig, ax = plt.subplots(figsize=(8.5, 5.4))
y = np.arange(len(esa))
ax.barh(y - 0.18, esa.korea_pct, 0.34, label='한국', color=GREEN)
ax.barh(y + 0.18, esa.global_pct, 0.34, label='21개국 전체(한국 포함)', color=BLUE)
ax.set(yticks=y, yticklabels=esa.metric, xlim=(0, 106), xlabel='동의 응답 비율 (%)', title='한국과 세계 조사 표본: 게임의 긍정적 경험')
ax.invert_yaxis()
ax.legend(loc='upper left', bbox_to_anchor=(1.01,1), fontsize=9)
for i, r in esa.iterrows():
    ax.text(r.korea_pct + 1, i - 0.18, str(r.korea_pct), va='center', fontsize=8)
    ax.text(r.global_pct + 1, i + 0.18, str(r.global_pct), va='center', fontsize=8)
figure(fig, '21_esa_korea_global', 'ESA Power of Play 2025 pp.48–49 · 일반 게임, 공개 집계율 · 한국은 전체에 포함')
display(esa)
kang = pd.read_csv(RAW / 'cultural_neuroscience/kang_vmpfc.csv')
kang['gain_minus_loss'] = kang.gain - kang.loss
table(kang, '25_kang_published_vmpfc')
fig, ax = plt.subplots(figsize=(8, 3.8))
x = np.arange(len(kang))
w = 0.34
ax.bar(x - w / 2, kang.gain, w, label='이득 조건', color=GREEN)
ax.bar(x + w / 2, kang.loss, w, label='손실 조건', color=BLUE)
ax.axhline(0, color='gray', lw=1)
ax.set(xticks=x, xticklabels=kang.country + ' ' + kang.income, ylabel='논문 보고 모수 추정값', title='한국·미국: 상대적 및 절대적 수익의 vmPFC 반응')
ax.legend()
figure(fig, '25_korea_us_brain_published', 'Kang et al. 2013 Results/Fig.4 공개 평균 재시각화 · 원시 fMRI 재분석 아님')

# N3: thresholded group map, without individual MRI or an anatomical overlay
def load_nifti_sform(path):
    blob = gzip.decompress(path.read_bytes())
    if struct.unpack_from('<i', blob, 0)[0] != 348 or blob[344:348] != b'n+1\x00':
        raise ValueError('지원 범위는 제공된 little-endian NIfTI-1 단일 파일입니다.')
    dim = struct.unpack_from('<8h', blob, 40)
    datatype = struct.unpack_from('<h', blob, 70)[0]
    if dim[0] != 3 or datatype not in {4, 16} or struct.unpack_from('<h', blob, 254)[0] <= 0:
        raise ValueError('지원되지 않는 차원, 데이터형 또는 좌표계')
    offset, slope, intercept = struct.unpack_from('<3f', blob, 108)
    affine = np.eye(4)
    affine[:3, :] = np.array(struct.unpack_from('<12f', blob, 280)).reshape(3, 4)
    arr = np.frombuffer(blob, dtype={4: '<i2', 16: '<f4'}[datatype], count=int(np.prod(dim[1:4])), offset=int(offset)).reshape(dim[1:4], order='F').astype(float)
    if slope != 0 and np.isfinite(slope):
        arr = arr * slope + (intercept if np.isfinite(intercept) else 0)
    return (arr, affine)
brain = RAW / 'neuroscience'
vol, aff = load_nifti_sform(brain / 'map_790566.nii.gz')
peak = np.unravel_index(np.nanargmax(vol), vol.shape)
xyz = (aff @ np.r_[peak, 1])[:3]
active = int(np.count_nonzero(np.isfinite(vol) & (vol != 0)))
meta = read_json(brain / 'map_790566.json')
metrics['map'] = {'shape': list(vol.shape), 'nonzero': active, 'peak': float(vol[peak]), 'xyz': xyz.tolist(), 'name': meta['name'], 'thresholded': meta['is_thresholded']}
table(pd.DataFrame([metrics['map']]), '18_brain_map')
fig, ax = plt.subplots(figsize=(6.7, 4.5))
assert meta['number_of_subjects']==44 and meta['is_thresholded'] and 'Social (Decision > Baseline) > Monetary (Decision > Baseline)' in meta['name']
assert np.allclose(xyz,[20.5,-3.5,-18.5]) and active==1057
caption = 'NeuroVault 790566 · 연구자 제공 역치 적용 집단 통계 지도'
ax.set_facecolor('#EEEEEC')
caption += ' · 해부 배경 생략'
im = ax.imshow(np.ma.masked_less_equal(vol[:, :, peak[2]].T, 0), cmap='YlOrRd', origin='lower', alpha=0.85)
fig.colorbar(im, ax=ax, label='집단 Z 통계량')
ax.set(title=f'선택 대비 차이 (사회 - 금전) · z={xyz[2]:.1f} mm', xticks=[], yticks=[])
figure(fig, '12_brain_map', caption)
display(pd.DataFrame([metrics['map']]))

# P1-P3: published survey and education indicators
society = pd.read_csv(RAW / 'society/pisa_published.csv')
assert society[['korea_pct','oecd_pct']].apply(lambda c: c.between(0,100).all()).all()
society['gap_pp'] = society['korea_pct'] - society['oecd_pct']
table(society,'26_pisa_school_context')
for year in (2018,2022):
    part = society[society.year.eq(year)].reset_index(drop=True)
    y = np.arange(len(part))
    fig, ax = plt.subplots(figsize=(9,3.8))
    a = ax.barh(y-.18,part.korea_pct,.34,label='한국',color=GREEN)
    b = ax.barh(y+.18,part.oecd_pct,.34,label='OECD 평균',color='#A5B3BE')
    ax.bar_label(a,fmt='%.0f%%',padding=3)
    ax.bar_label(b,fmt='%.0f%%',padding=3)
    ax.set_yticks(y,part.indicator)
    ax.invert_yaxis()
    ax.set_xlim(0,110)
    ax.set_xlabel('응답 비율 (%)')
    ax.legend(loc='upper left',bbox_to_anchor=(1.01,1),frameon=False)
    ax.set_title(f'PISA {year}: 한국과 OECD 평균')
    figure(fig,f'{26 if year==2018 else 27}_pisa_{year}','출처: OECD PISA 한국 국가보고서. 공개 집계 재시각화; 서로 다른 문항.')
svo = pd.read_csv(RAW / 'society/svo_published_counts.csv')
cols = ['prosocial','individualistic','competitive','unclassified']
assert svo[cols].sum(axis=1).eq(svo.recruited).all()
svo['classified'] = svo[cols[:3]].sum(axis=1)
for col in cols:
    svo[col+'_all_pct'] = svo[col]/svo.recruited*100
for col in cols[:3]:
    svo[col+'_classified_pct'] = svo[col]/svo.classified*100
table(svo,'27_svo_country_counts')
fig, ax = plt.subplots(figsize=(8.5,3.6))
left = np.zeros(len(svo))
for col,label,color in zip(cols,['친사회형','개인 이익형','경쟁형','미분류'],[GREEN,BLUE,GOLD,'#B5B9BF']):
    v = svo[col+'_all_pct'].to_numpy()
    bars = ax.barh(svo.country,v,left=left,label=label,color=color)
    for bar,val in zip(bars,v):
        if val>=7:
            ax.text(bar.get_x()+bar.get_width()/2,bar.get_y()+bar.get_height()/2,f'{val:.1f}%',ha='center',va='center',color='white' if col!='unclassified' else '#21353C')
    left += v
ax.set_xlim(0,100)
ax.set_xlabel('전체 모집자 기준 (%)')
ax.invert_yaxis()
ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,1.2))
figure(fig,'28_svo_all_recruited','출처: Moon 외(2018) 공개 인원수. 미분류 포함. 개인별 원자료 없음.',.1)
edu = pd.read_csv(RAW / 'society/education_published.csv').sort_values('year')
assert edu.participation_pct.between(0,100).all() and edu.year.is_unique
for col in ['total_trillion_krw','participation_pct','hours_week','all_monthly_10k_krw','participants_monthly_10k_krw']:
    edu[col+'_change'] = edu[col].diff()
table(edu,'28_education_context')
fig, ax = plt.subplots(figsize=(7.5,3.5))
x = np.arange(len(edu))
a = ax.bar(x-.17,edu.all_monthly_10k_krw,.32,color=BLUE,label='전체 학생')
b = ax.bar(x+.17,edu.participants_monthly_10k_krw,.32,color=GREEN,label='참여 학생')
ax.bar_label(a,fmt='%.1f',padding=3)
ax.bar_label(b,fmt='%.1f',padding=3)
ax.set_xticks(x,edu.year.astype(str))
ax.set_ylim(0,75)
ax.set_ylabel('월평균 사교육비 (만원)')
ax.legend()
figure(fig,'29_private_education','출처: 국가데이터처·교육부 2024/2025 초중고 사교육비 조사. 집계 재시각화.')
metrics['society_context'] = {'pisa2018_cooperation_gap_pp':int(society.iloc[0].gap_pp),'pisa2018_competition_gap_pp':int(society.iloc[1].gap_pp),'svo_classified_korea':int(svo.iloc[0].classified),'svo_classified_us':int(svo.iloc[1].classified),'education_participation_change_pp':float(edu.iloc[-1].participation_pct_change)}

(OUTPUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
print("Public subset complete:", OUTPUT)
