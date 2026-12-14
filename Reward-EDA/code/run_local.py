from pathlib import Path
import json
import gzip
import struct
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from IPython.display import display
ROOT = Path(__file__).resolve().parents[1] / '_private'
RAW = ROOT / 'data/raw'
if not RAW.exists():
    raise FileNotFoundError('Reward-EDA 폴더에서 실행하세요.')
OUTPUT = ROOT / 'rerun'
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
FREQUENCY = {'1. Everyday': 6, '2. Almost everyday': 5, '3. Every week': 4, '4. Almost every week': 3, '5. Every month': 2, '6. Less than every month': 1}
FEELINGS = ['fast_goal', 'boredom', 'success', 'fun', 'enjoyment', 'happiness']
metrics = {}
VALIDATED_SURVEY = ROOT / '② 동물의 숲 글로벌 이용자 행동 데이터' / 'data_640_validated.csv'
SELECTED_SURVEY = RAW / 'survey' / 'vuong_selected_source.csv'
SURVEY_INPUT = VALIDATED_SURVEY if VALIDATED_SURVEY.is_file() else SELECTED_SURVEY
skipped = {}

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def table(frame, name, folder=TABLES):
    frame.to_csv(folder / (name + '.csv'), index=False, encoding='utf-8-sig', float_format='%.9g')

def figure(fig, name, caption, bottom=0.07):
    fig.tight_layout(rect=(0, bottom, 1, 1))
    fig.text(0.025, 0.022, caption, fontsize=8.5, color='#43545B')
    fig.savefig(FIGURES / (name + '.png'), dpi=175, facecolor='white')
    plt.close(fig)

def spearman_bootstrap(pair, seed):
    rng = np.random.default_rng(seed)
    samples = pair[rng.integers(len(pair), size=(5000, len(pair)))]
    ranked_x = pd.DataFrame(samples[:, :, 0]).rank(axis=1).to_numpy()
    ranked_y = pd.DataFrame(samples[:, :, 1]).rank(axis=1).to_numpy()
    xx = ranked_x - ranked_x.mean(axis=1, keepdims=True)
    yy = ranked_y - ranked_y.mean(axis=1, keepdims=True)
    draws = (xx * yy).sum(axis=1) / np.sqrt((xx ** 2).sum(axis=1) * (yy ** 2).sum(axis=1))
    return np.quantile(draws, [0.025, 0.975])

def paired_summary(delta, seed):
    rng = np.random.default_rng(seed)
    observed = delta.mean()
    diffs = rng.choice(delta, size=(25000, len(delta)), replace=True)
    resamples = diffs.mean(axis=1)
    flips = (rng.choice([-1, 1], size=(25000, len(delta))) * delta).mean(axis=1)
    lo, hi = np.quantile(resamples, [0.025, 0.975])
    p = ((np.abs(flips) >= abs(observed) - 1e-12).sum() + 1) / (len(flips) + 1)
    dz = observed / delta.std(ddof=1)
    limits = np.quantile(diffs.mean(axis=1)/diffs.std(axis=1,ddof=1), [.025,.975])
    return {'dz':float(dz),'dz_low':float(limits[0]),'dz_high':float(limits[1]),'mean_delta': float(observed), 'lower95': float(lo), 'upper95': float(hi), 'p': float(p)}

labels = {'fish': '물고기', 'bugs': '곤충', 'sea': '해산물', 'fossils': '화석', 'art': '미술품', 'houseware': '가구', 'misc': '소품', 'wallmounted': '벽걸이'}
rows = []
for kind, label in labels.items():
    for key, values in read_json(RAW / 'acnh' / f'{kind}.json').items():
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

turnips = pd.read_csv(RAW / 'turnips.csv')
turnips['date'] = pd.to_datetime(turnips.date, errors='coerce')
turnips['price'] = pd.to_numeric(turnips.price, errors='coerce')
turnips = turnips.dropna(subset=['date', 'price']).copy()
turnips['week'] = turnips.date - pd.to_timedelta((turnips.date.dt.day_of_week + 1) % 7, unit='D')
buy = turnips.loc[turnips.date.dt.day_of_week.eq(6)].groupby('week').price.agg(buy='first', buy_count='size')
sell = turnips.loc[~turnips.date.dt.day_of_week.eq(6)].groupby('week').price.agg(sell_count='size', min_sell='min', max_sell='max')
weekly = buy.join(sell, how='outer').reset_index()
weekly['complete'] = weekly.buy_count.eq(1) & weekly.sell_count.eq(12)
weekly['best_margin'] = weekly.max_sell - weekly.buy
complete = weekly.loc[weekly.complete].copy()
loss_weeks = int(complete.best_margin.lt(0).sum())
loans = pd.read_csv(RAW / 'loans.csv')
loans['누적대출_벨'] = loans['대출금_벨'].cumsum()
table(weekly, '04_turnip_weekly')
table(loans, '05_loans')
metrics['turnips'] = {'records': len(turnips), 'weeks': len(weekly), 'complete_weeks': len(complete), 'loss_weeks': loss_weeks, 'loan_total': int(loans['대출금_벨'].sum())}
display(weekly.head(), pd.DataFrame([metrics['turnips']]))
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(complete.week, complete.buy, label='일요일 매입가', color=GOLD)
ax.plot(complete.week, complete.max_sell, label='주간 최고 매도가', color=GREEN)
ax.legend(loc='upper left',bbox_to_anchor=(1.01,1),fontsize=9)
ax.set(ylabel='벨/개', title='한 섬의 완전 관측 주간 무 가격')
figure(fig, '03_turnips', 'Miller 가격 일지의 CSV 변환본 · 최고가를 사전에 알 수 없음')
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(['최고가도 매입가 미만', '그 외'], [loss_weeks, len(complete) - loss_weeks], color=[GOLD, GREEN])
ax.set(ylabel='주 수', title='주간 최고 매도가와 매입가 비교')
figure(fig, '04_turnip_loss', '완전 관측 주만 비교 · 실제 개인 손실률이 아님')
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(loans['단계'], loans['누적대출_벨']/10000, 'o-', color=GREEN)
ax.tick_params(axis='x', rotation=25)
ax.set(ylabel='누적 대출금 (만 벨)', title='주택 대출 단계')
figure(fig, '05_loans', 'Nookipedia 주택 대출표 전사본 · 실제 이용자 상환 이력 아님', bottom=0.17)

nish = pd.read_csv(RAW / 'published/nishimura_country.csv')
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

esa = pd.read_csv(RAW / 'published/esa_korea_global.csv')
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

if SURVEY_INPUT.is_file():
    def survey_analysis():
        codebook = pd.read_csv(RAW / 'survey' / 'codebook.csv')
        validated = SURVEY_INPUT == VALIDATED_SURVEY
        source_field = 'validated_column' if validated else 'source_column'
        columns = dict(zip(codebook[source_field], codebook['output_column']))
        encoding = 'latin-1' if validated else 'utf-8-sig'
        raw = pd.read_csv(SURVEY_INPUT, usecols=list(columns), encoding=encoding)
        source = raw.rename(columns=columns)
        cleaned = pd.DataFrame(index=source.index)
        for name in FEELINGS:
            if validated:
                scores = pd.to_numeric(source[name], errors='coerce')
                cleaned[name] = scores.where(scores.isin([1, 2, 3, 4, 5]))
            else:
                cleaned[name] = source[name].astype('string').str.strip().str.lower().map(EXPERIENCE)
        cleaned['play_frequency'] = source.play_frequency.astype('string').str.strip().map(FREQUENCY)
        for name in ['tree_sale', 'fish_bug_sale', 'museum_donation']:
            numbers = pd.to_numeric(source[name], errors='coerce')
            cleaned[name] = numbers.where(numbers.isin([1, 2, 3, 4]))
        table(cleaned, '02_survey_responses', PROCESSED)
        descriptors = cleaned.describe().T.rename_axis('item').reset_index()
        descriptors['missing_after'] = len(raw) - descriptors['count']
        table(descriptors, '05_survey_describe')
        counts = cleaned.melt(var_name='item', value_name='score').dropna().value_counts().rename('n').reset_index()
        table(counts.sort_values(['item', 'score']), '06_survey_responses')
        rows = []
        for i, name in enumerate(('boredom', 'success', 'fun', 'enjoyment', 'happiness', 'play_frequency')):
            paired = cleaned[['fast_goal', name]].dropna()
            rho = paired.rank().corr().iloc[0, 1]
            lo, hi = spearman_bootstrap(paired.to_numpy(), 20261210 + i)
            rows.append(dict(target=name, n=len(paired), rho=rho, lower95=lo, upper95=hi))
        corrs = pd.DataFrame(rows)
        table(corrs, '07_fast_goal_correlations')
        graph = corrs.iloc[:5].iloc[::-1]
        fig, ax = plt.subplots(figsize=(7.5, 3.5))
        ax.axvline(0, color='#809293', linewidth=1)
        ax.errorbar(graph.rho, np.arange(len(graph)), xerr=[graph.rho - graph.lower95, graph.upper95 - graph.rho], fmt='o', color=GREEN, capsize=4)
        ax.set(yticks=np.arange(len(graph)), yticklabels=['행복', '즐거움', '재미', '성공감', '지루함'], xlim=(-0.15, 0.55), xlabel='스피어만 순위상관', title='목표를 빨리 이뤘다는 느낌과 게임 경험')
        figure(fig, '06_survey_correlations', 'Vuong 외 공개 설문 · 각 관계 유효 n=640 · 응답자 재표집 95% 구간')
        freq = counts[counts.item.isin(['tree_sale', 'fish_bug_sale', 'museum_donation'])]
        dist = freq.pivot(index='item', columns='score', values='n').fillna(0)
        dist = dist.reindex(['tree_sale', 'fish_bug_sale', 'museum_donation'])
        dist.index = ['나무 팔기', '물고기·곤충 팔기', '박물관 기증']
        fig, ax = plt.subplots(figsize=(7.5, 3.1))
        dist.div(dist.sum(axis=1), axis=0).mul(100).plot.barh(stacked=True, color=['#DDEAE8', '#9FC7C4', BLUE, GREEN], ax=ax, width=0.62)
        ax.set(title='판매와 기증의 자기보고 빈도', xlabel='응답 비중 (%)', ylabel='', xlim=(0, 100))
        legend = ax.legend(['1 전혀 안 함', '2 드물게', '3 가끔', '4 자주'], loc='lower center', bbox_to_anchor=(0.57, 0.1), bbox_transform=fig.transFigure, ncol=4, frameon=False, fontsize=8)
        legend.set_in_layout(False)
        figure(fig, '07_survey_frequency', 'Vuong 외 공개 설문 · 문항별 유효 응답 n=640 · 활동 횟수의 실측값 없음', bottom=0.23)
        return {'source_file': SURVEY_INPUT.relative_to(ROOT).as_posix(), 'n': len(raw), 'columns': len(raw.columns), 'missing': cleaned.isna().sum().to_dict(), 'correlations': rows, 'activity_means': cleaned[['tree_sale', 'fish_bug_sale', 'museum_donation']].mean().to_dict(), 'activity_often': cleaned[['tree_sale', 'fish_bug_sale', 'museum_donation']].eq(4).sum().to_dict()}
    metrics['survey'] = survey_analysis()
    display(pd.read_csv(TABLES / '07_fast_goal_correlations.csv'))
else:
    skipped['survey'] = '640명 검증본과 선택 응답 파일을 찾지 못해 설문 분석을 건너뛰었습니다.'

if SURVEY_INPUT.is_file():
    scores = pd.read_csv(PROCESSED / '02_survey_responses.csv')
    psych = scores[['fun', 'enjoyment', 'happiness']].dropna()
    ct = pd.crosstab(psych.fun, psych.enjoyment).reindex(index=range(1, 6), columns=range(1, 6), fill_value=0)
    cor = psych.corr(method='spearman')
    comparison = pd.DataFrame({'response': ['same', 'fun_higher', 'enjoyment_higher'], 'n': [(psych.fun == psych.enjoyment).sum(), (psych.fun > psych.enjoyment).sum(), (psych.fun < psych.enjoyment).sum()]})
    comparison['percent'] = comparison.n / len(psych) * 100
    pair = scores[['fast_goal', 'fun', 'enjoyment']].dropna().to_numpy()
    rng = np.random.default_rng(20261213)
    boot = pair[rng.integers(len(pair), size=(5000, len(pair)))]
    a, b, c = [pd.DataFrame(boot[:, :, i]).rank(axis=1).to_numpy() for i in range(3)]

    def rowcorr(a, b):
        a = a - a.mean(axis=1, keepdims=True)
        b = b - b.mean(axis=1, keepdims=True)
        return (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    deltas = rowcorr(a, c) - rowcorr(a, b)
    observed = scores[['fast_goal', 'fun', 'enjoyment']].corr(method='spearman').loc['fast_goal']
    metrics['psych'] = {'n': len(psych), 'same': int(comparison.n.iloc[0]), 'fun_higher': int(comparison.n.iloc[1]), 'enjoyment_higher': int(comparison.n.iloc[2]), 'rho_fun_enjoy': float(cor.loc['fun', 'enjoyment']), 'delta_rho': float(observed.enjoyment - observed.fun), 'delta_ci': np.quantile(deltas, [0.025, 0.975]).tolist()}
    table(ct.reset_index(), '15_fun_enjoyment_crosstab')
    table(cor.reset_index(), '16_psych_correlations')
    table(comparison, '17_fun_enjoyment_comparison')
    display(ct, cor, comparison, pd.DataFrame([metrics['psych']]))
    fig, ax = plt.subplots(figsize=(6, 4))
    im = ax.imshow(ct, cmap='Greens')
    ax.set(xticks=range(5), yticks=range(5), xticklabels=range(1, 6), yticklabels=range(1, 6), xlabel='즐거움', ylabel='재미', title='재미와 즐거움 응답 교차표')
    for i in range(5):
        for j in range(5):
            ax.text(j, i, int(ct.iloc[i, j]), ha='center', va='center', color='white' if ct.iloc[i, j] > 150 else 'black')
    figure(fig, '08_fun_enjoyment', '640명 공개 설문 · 같은 점수와 다른 점수는 응답 차이일 뿐 개념 독립성 증명 아님')
    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(cor, vmin=0, vmax=1, cmap='Greens')
    ax.set(xticks=range(3), yticks=range(3), xticklabels=['재미', '즐거움', '행복'], yticklabels=['재미', '즐거움', '행복'], title='심리 문항 간 순위상관')
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f'{cor.iloc[i, j]:.3f}', ha='center', va='center', color='white' if cor.iloc[i, j] > 0.8 else 'black')
    figure(fig, '09_psych_heatmap', 'Vuong 외 공개 설문 · 문항 간 유사성 확인')

discount = pd.read_csv(RAW / 'country_discount.csv')
assert discount.Residence.is_unique and len(discount) == 61
assert discount['mean'].between(0, 19).all() and discount.n.gt(0).all()
kr = discount.loc[discount.Residence.eq('South_Korea')].iloc[0]
other = discount.loc[discount.Residence.ne('South_Korea')].copy()
other_valid = other.dropna(subset=['present_bias_share'])
summary = pd.DataFrame([{'group': '대한민국', 'n': int(kr.n), 'countries': 1, 'mean': kr['mean'], 'equal_country_mean': kr['mean'], 'present_bias_n': int(kr.present_bias_n), 'present_bias_share': kr.present_bias_share}, {'group': '해외 60개국', 'n': int(other.n.sum()), 'countries': len(other), 'mean': np.average(other['mean'], weights=other.n), 'equal_country_mean': other['mean'].mean(), 'present_bias_n': int(other_valid.present_bias_n.sum()), 'present_bias_share': np.average(other_valid.present_bias_share, weights=other_valid.present_bias_n)}])
metrics['discount'] = {'countries': len(discount), 'n': int(discount.n.sum()), 'paper_n': 13629, 'korea_n': int(kr.n), 'other_n': int(other.n.sum()), 'korea_mean': float(kr['mean']), 'other_weighted': float(summary.iloc[1]['mean']), 'other_equal': float(other['mean'].mean()), 'gap': float(kr['mean'] - summary.iloc[1]['mean']), 'korea_present_bias': float(kr.present_bias_share), 'other_present_bias': float(summary.iloc[1].present_bias_share), 'other_present_n': int(summary.iloc[1].present_bias_n)}
table(summary, '23_korea_vs_rest_discount')
table(discount.sort_values('mean'), '24_all_countries_discount')
fig, ax = plt.subplots(figsize=(8, 3.7))
ax.barh(summary.group, summary['mean'], color=[GREEN, BLUE])
ax.invert_yaxis()
for i, r in summary.iterrows():
    ax.text(r['mean'] + 0.15, i, f"{r['mean']:.2f} (n={r.n:,})", va='center')
ax.set(xlim=(0, 19), xlabel='시간할인 점수 (0~19)', title='한국 거주와 기타 60개국: 응답자 수 가중 평균')
figure(fig, '22_korea_vs_rest_discount', 'Ruggeri 개인 응답의 거주국별 집계 · 한국 제외 비교, 인구 가중 또는 게임 성향 아님')
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(other['mean'], bins=np.linspace(6.5, 15, 15), color=BLUE, alpha=0.8, label='해외 60개국의 평균 분포')
ax.axvline(kr['mean'], color=GREEN, lw=3, label=f"한국 {kr['mean']:.2f}")
ax.axvline(other['mean'].mean(), color=GOLD, ls='--', lw=2, label=f"해외 국가 동일 가중 {other['mean'].mean():.2f}")
ax.set(xlabel='국가별 평균 점수', ylabel='국가 수', title='한국은 해외 분포에서 어디에 위치하는가?')
ax.legend(fontsize=9)
figure(fig, '23_discount_distribution', '61개국 집계표 · 해외 분포에서 한국을 별도 표시')
fig, ax = plt.subplots(figsize=(9, 3.5))
d = discount.sort_values('mean').reset_index(drop=True)
x = np.arange(len(d))
ax.scatter(x, d['mean'], s=18, color=BLUE)
k = int(d.index[d.Residence.eq('South_Korea')][0])
ax.scatter(k, d.loc[k, 'mean'], s=90, color=GREEN, zorder=3)
ax.annotate('대한민국', (k, d.loc[k, 'mean']), xytext=(k + 3, d.loc[k, 'mean'] - 1.4), arrowprops={'arrowstyle': '->', 'color': GREEN})
ax.axhline(summary.iloc[1]['mean'], ls='--', color=GOLD, label='해외 응답자 가중 평균')
ax.set(xlabel='61개국 (표본 평균 오름차순)', ylabel='시간할인 점수', title='모든 조사국 평균과 한국')
ax.legend(fontsize=9)
figure(fig, '24_all_country_discount', '국가별 평균의 분포를 보여주는 순서이며 국민 성향 순위나 인구 추정치가 아님')
display(summary)

kang = pd.read_csv(RAW / 'published/kang_vmpfc.csv')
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
display(kang)

def reward_analysis():
    root = RAW / 'reward'
    manifest = read_json(root / 'snapshot.json')
    files = sorted(root.glob('sub-*/func/*_events.tsv'))
    if len(files) != manifest['file_count']:
        raise ValueError(f"Incomplete events: {len(files)} of {manifest['file_count']}")
    audit, decisions = ([], [])
    for path in files:
        subject = path.relative_to(root).parts[0]
        task = path.name.split('_task-')[1].split('_')[0]
        events = pd.read_csv(path, sep='\t')
        if events.empty:
            audit.append({'participant': subject, 'task': task, 'rows': 0, 'decision': 0, 'valid': 0, 'empty': True})
            continue
        selected = events.loc[events.trial_type.eq('decision'), ['onset', 'duration', 'rt', 'resp']].copy()
        selected['rt'] = pd.to_numeric(selected.rt, errors='coerce')
        selected['duration'] = pd.to_numeric(selected.duration, errors='coerce')
        response = selected.resp.astype('string').str.strip().str.lower()
        keep = response.isin(['left', 'right']) & selected.rt.gt(0) & selected.rt.le(selected.duration)
        audit.append({'participant': subject, 'task': task, 'rows': len(events), 'decision': len(selected), 'valid': int(keep.sum()), 'empty': events.empty})
        if keep.any():
            decisions.append(selected.loc[keep].assign(participant=subject, task=task))
    audited = pd.DataFrame(audit)
    table(audited, '08_event_audit')
    table(pd.DataFrame(columns=['file', 'error']), '08_event_failures')
    data = pd.concat(decisions, ignore_index=True)
    table(data, '03_valid_reward_events', PROCESSED)
    paired = data.groupby(['participant', 'task']).rt.median().unstack().dropna()
    paired['social_minus_money'] = paired.socialdoors - paired.doors
    table(paired.reset_index(), '09_paired_rt')
    rt = paired_summary(paired.social_minus_money.to_numpy(), 4920)
    fig, axes = plt.subplots(1, 2, figsize=(8.1, 3.6))
    axes[0].bar(['금전','사회'],paired[['doors','socialdoors']].mean(),color=[GREEN,BLUE])
    axes[0].bar_label(axes[0].containers[0],fmt='%.3f')
    axes[0].set(ylim=(0,2.3),ylabel='반응시간 (초)',title='개인별 중앙값의 평균')
    axes[1].hist(paired.social_minus_money, bins=15, color=GREEN)
    axes[1].axvline(0, linestyle='--', color='#54686A')
    axes[1].set(title='선택 시간의 개인 내 차이 분포', xlabel='사회 - 금전 (초)', ylabel='참가자 수')
    axes[1].yaxis.get_major_locator().set_params(integer=True)
    figure(fig, '10_reward_reaction', f'OpenNeuro ds004920 v1.1.3 · 대응 n={len(paired)} · 선택 단계 · 점수는 선호도와 구분')
    result = {'files': len(files), 'empty': int(audited['empty'].sum()), 'all_rows': int(audited.rows.sum()), 'per_task': audited.groupby('task')[['decision', 'valid']].sum().to_dict('index'), 'task_people': data.groupby('task').participant.nunique().to_dict(), 'n': len(paired), 'money': paired.doors.mean(), 'social': paired.socialdoors.mean(), **rt}
    return result
metrics['rt'] = reward_analysis()
display(pd.DataFrame([metrics['rt']]))

def roi_analysis():
    path = RAW / 'brain' / 'zstat-data.csv'
    values = pd.read_csv(path)
    pairs = values.pivot(index='sub', columns='task', values='zstat').dropna()
    pairs['social_minus_money'] = pairs.socialdoors - pairs.doors
    table(pairs.reset_index().drop(columns='sub'), '10_author_roi_pairs')
    rt_ids = set(pd.read_csv(TABLES/'09_paired_rt.csv').participant)
    overlap = len(set(pairs.index) & rt_ids)
    assert overlap == len(pairs) == 44 and len(rt_ids)==57
    stats = paired_summary(pairs.social_minus_money.to_numpy(), 4920)
    fig, ax = plt.subplots(figsize=(7.5, 3.3))
    ax.hist(pairs.social_minus_money, bins=14, color=BLUE)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.axvline(0, color='#5D6E72', linestyle='--')
    ax.axvline(stats['mean_delta'], color=GOLD, linewidth=2.5)
    ax.set(title='복측선조체 ROI · 피드백 관련 통계의 과제 차이', xlabel='사회 - 금전 (저자 제공 Z의 차이)', ylabel='대응 참가자 수')
    figure(fig, '11_reward_roi', f'DVS-Lab 공개 분석표 · 대응 n={len(pairs)} · RT 57명에 포함 · 금색은 평균 차이')
    return {'rt_overlap': overlap, 'raw': len(values), 'n': len(pairs), 'money': pairs.doors.mean(), 'social': pairs.socialdoors.mean(), **stats}
metrics['roi'] = roi_analysis()
display(pd.DataFrame([metrics['roi']]))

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
brain = RAW / 'brain'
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
background_file = brain / 'mni152_t1.nii.gz'
caption = 'NeuroVault 790566 · 연구자 제공 역치 적용 집단 통계 지도'
if background_file.is_file():
    anatomy, aff_bg = load_nifti_sform(background_file)
    nz = np.argwhere(vol!=0)
    world = np.c_[nz,np.ones(len(nz))] @ aff.T
    indices = np.rint(world @ np.linalg.inv(aff_bg).T).astype(int)
    ok = ((indices[:,:3]>=0)&(indices[:,:3]<anatomy.shape)).all(axis=1)
    assert ok.all() and (anatomy[tuple(indices[:,:3].T)]>0).all()
    error_mm = np.linalg.norm((indices @ aff_bg.T-world)[:,:3],axis=1).max()
    metrics['alignment'] = dict(inside=int(ok.sum()),max_grid_mm=float(error_mm))
    xy = np.indices(vol.shape[:2]).reshape(2, -1).T
    locations = np.column_stack([xy, np.full(len(xy), peak[2]), np.ones(len(xy))])
    vox = np.rint((locations @ (np.linalg.inv(aff_bg) @ aff).T)[:, :3]).astype(int)
    inside = ((vox >= 0) & (vox < np.array(anatomy.shape))).all(axis=1)
    background = np.zeros(len(vox))
    background[inside] = anatomy[tuple(vox[inside].T)]
    # Template alignment is checked locally. No template pixels in public images.
else:

    skipped['anatomical_background'] = '집단 Z지도와 수치 계산에는 영향이 없습니다.'
ax.set_facecolor('#EEEEEC')
caption += ' · 해부 배경 생략'
im = ax.imshow(np.ma.masked_less_equal(vol[:, :, peak[2]].T, 0), cmap='YlOrRd', origin='lower', alpha=0.85)
fig.colorbar(im, ax=ax, label='집단 Z 통계량')
ax.set(title=f'선택 대비 차이 (사회 - 금전) · z={xyz[2]:.1f} mm', xticks=[], yticks=[])
figure(fig, '12_brain_map', caption)
display(pd.DataFrame([metrics['map']]))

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
display(society,svo,edu)


(OUTPUT / 'metrics.json').write_text(json.dumps(metrics, ensure_ascii=False, indent=2, default=lambda x: x.item() if hasattr(x, 'item') else str(x)), encoding='utf-8')
print('표:', len(list(TABLES.glob('*.csv'))), '그래프:', len(list(FIGURES.glob('*.png'))))
(OUTPUT / 'input_status.json').write_text(json.dumps(skipped, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for message in skipped.values():
    print(message)
