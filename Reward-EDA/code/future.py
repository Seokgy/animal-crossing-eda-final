from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display

root=Path(__file__).resolve().parents[1]/"_private"
source = root / "data" / "raw" / "society"
files = sorted(source.glob("*61개국*.csv")) + sorted(source.glob("ruggeri_individual.csv"))
assert files, f"Input CSV not found: {source}"
out = root / "results" / "future_reward_advanced"
out.mkdir(parents=True, exist_ok=True)
metrics = ["presbias", "absolmag", "gainloss", "delayspeed", "subaddit"]
cols = ["Residence", "score", *metrics]
raw = pd.read_csv(files[0], usecols=cols, low_memory=False)
data = raw.copy()
data["Residence"] = data["Residence"].astype("string").str.strip().replace("", pd.NA)
for c in ["score", *metrics]:
    data[c] = pd.to_numeric(data[c], errors="coerce")
data["score"] = data["score"].where(data["score"].between(0, 19))
for c in metrics:
    data[c] = data[c].where(data[c].isin([0, 1]))
audit = pd.DataFrame({"valid": data.notna().sum(), "missing_or_invalid": data.isna().sum()})
audit.to_csv(out / "01_data_quality.csv", encoding="utf-8-sig")
print("Input rows:", len(raw))
display(audit)


score = data.dropna(subset=["Residence", "score"]).copy()
country = score.groupby("Residence")["score"].agg(n="size", mean="mean", median="median", sd="std", q1=lambda s: s.quantile(.25), q3=lambda s: s.quantile(.75)).sort_values("mean")
country["rank_low_to_high"] = country["mean"].rank(method="min").astype(int)
country.to_csv(out / "02_country_summary.csv", encoding="utf-8-sig")
focus = ["South_Korea", "Japan", "United_States", "United_Kingdom", "France", "Germany", "China"]
assert set(focus).issubset(country.index)
kr = score.loc[score.Residence.eq("South_Korea"), "score"]
other = score.loc[~score.Residence.eq("South_Korea"), "score"]
other_means = country.drop(index="South_Korea")["mean"]
comparison = pd.DataFrame({"n": [len(kr), len(other), len(other_means)], "mean": [kr.mean(), other.mean(), other_means.mean()], "unit": ["respondent", "respondent", "country"]}, index=["South_Korea", "Other_pooled", "Other_equal_country"])
comparison.to_csv(out / "03_korea_comparison.csv", encoding="utf-8-sig")
display(country.loc[focus])
display(comparison)


counts = []
for name, group in data.dropna(subset=["Residence"]).groupby("Residence"):
    for c in metrics:
        x = group[c].dropna()
        counts.append((name, c, len(x), int(x.sum()), x.mean()))
rates = pd.DataFrame(counts, columns=["country", "metric", "n_valid", "n_flagged", "rate"])
rates.to_csv(out / "04_anomaly_rates.csv", index=False, encoding="utf-8-sig")
kr_rates = rates[rates.country.eq("South_Korea")].set_index("metric")
other_rates = rates[~rates.country.eq("South_Korea")].groupby("metric")["rate"].mean()
rate_compare = pd.DataFrame({"Korea_n": kr_rates.n_valid, "Korea_rate": kr_rates.rate, "Other_equal_country_rate": other_rates}).loc[metrics]
rate_compare.to_csv(out / "05_anomaly_comparison.csv", encoding="utf-8-sig")
display(rate_compare)


overall = score.score.mean()
group_mean = score.groupby("Residence")["score"].transform("mean")
within = ((score.score - group_mean)**2).sum()
between = ((group_mean - overall)**2).sum()
variance = pd.DataFrame({"component": ["Within countries", "Between countries"], "share": [within/(within+between), between/(within+between)]})
variance.to_csv(out / "06_variance_decomposition.csv", index=False, encoding="utf-8-sig")
corr_cols = ["score", *metrics]
corr = data[corr_cols].corr(method="spearman")
valid = data[corr_cols].notna().astype(int)
pair_n = valid.T @ valid
corr.to_csv(out / "07_spearman.csv", encoding="utf-8-sig")
pair_n.to_csv(out / "08_correlation_pair_n.csv", encoding="utf-8-sig")
display(variance)
display(corr.round(3))


plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False, "axes.unicode_minus":False})
from matplotlib import font_manager
fonts={f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family']=next(f for f in ('Malgun Gothic','Noto Sans CJK KR','AppleGothic','NanumGothic') if f in fonts)
fig, ax = plt.subplots(figsize=(11, 17))
ax.barh(country.index.str.replace("_", " "), country["mean"], color=["#18796D" if x == "South_Korea" else "#9BB4C5" for x in country.index])
ax.invert_yaxis()
ax.axvline(other_means.mean(), color="#A5673F", linestyle="--", label="기타 60개국 동일 가중 평균")
ax.set(xlim=(0, 19), xlabel="평균 시간할인 점수 (0~19점)", title="61개국 시간할인 점수 · 낮을수록 지연 이득과 이른 손실 선택")
ax.tick_params(axis="y", labelsize=8)
ax.legend(loc="lower right",bbox_to_anchor=(1.0,-.05))
fig.tight_layout()
fig.savefig(out / "01_country_ranking.png", dpi=170)

plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5))
ax.boxplot([score.loc[score.Residence.eq(c), "score"] for c in focus], patch_artist=True, showfliers=False, boxprops={"facecolor":"#B3CBD6"})
ax.set_xticks(range(1, len(focus)+1), [c.replace("_", " ") for c in focus], rotation=20, ha="right")
ax.set(ylim=(-.5, 19.5), ylabel="시간할인 점수", title="거주국별 분포 · 중앙값과 사분위수, 이상점 생략")
fig.tight_layout()
fig.savefig(out / "02_score_distributions.png", dpi=170)

plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.8))
bins = np.arange(-.5, 20.5, 1)
ax.hist(other, bins=bins, weights=np.ones(len(other))/len(other)*100, histtype="step", linewidth=2, color="#527B99", label="기타 60개국 응답자")
ax.hist(kr, bins=bins, weights=np.ones(len(kr))/len(kr)*100, alpha=.55, color="#18796D", label="한국 거주")
ax.set(xlabel="시간할인 점수", ylabel="응답자 비율 (%)", title="한국 거주 응답자와 기타 응답자의 시간할인 점수", xticks=range(0,20,2))
ax.legend()
fig.tight_layout()
fig.savefig(out / "03_korea_histogram.png", dpi=170)

plt.close(fig)


labels = ["현재편향", "금액 효과", "이득·손실", "지연·앞당김", "하위가산성"]
fig, ax = plt.subplots(figsize=(9, 4.8))
x = np.arange(len(metrics))
ax.bar(x-.18, rate_compare.Korea_rate*100, .36, color="#18796D", label="한국 거주")
ax.bar(x+.18, rate_compare.Other_equal_country_rate*100, .36, color="#9BB4C5", label="기타 60개국 동일 가중 평균")
ax.set_xticks(x, labels, rotation=15, ha="right")
ax.set(ylabel="유효 응답 중 해당 비율 (%)", title="다섯 가지 시간 선택 지표", ylim=(0,100))
ax.legend()
fig.tight_layout()
fig.savefig(out / "04_anomaly_rates.png", dpi=170)

plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)), ["점수",*labels], rotation=35, ha="right")
ax.set_yticks(range(len(corr)), ["점수",*labels])
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j,i,f"{corr.iloc[i,j]:.2f}",ha="center",va="center",color="white" if abs(corr.iloc[i,j])>.65 else "black")
fig.colorbar(im, ax=ax, label="스피어만 순위상관")
ax.set_title("지표별 순위상관 · 유효 쌍 기준")
fig.tight_layout()
fig.savefig(out / "05_spearman_heatmap.png", dpi=170)

plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 3.1))
left = 0
for label, v, color in zip(variance.component, variance.share, ["#18796D", "#A5673F"]):
    ax.barh([0], [v*100], left=left, color=color, label={"Within countries":"국가 내","Between countries":"국가 간"}[label])
    ax.text(left+v*50, 0, f"{v*100:.1f}%", ha="center", va="center", color="white", fontweight="bold")
    left += v*100
ax.set(xlim=(0,100), yticks=[], xlabel="관측된 전체 제곱편차 중 비중 (%)", title="시간할인 점수 변동의 분해")
ax.legend(loc="upper center", bbox_to_anchor=(.5,-.35), ncol=2)
fig.tight_layout()
fig.savefig(out / "06_variance_components.png", dpi=170)

plt.close(fig)
print("Saved:", out)
