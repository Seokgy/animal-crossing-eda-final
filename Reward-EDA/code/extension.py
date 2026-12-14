from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pyreadr

root = Path(__file__).resolve().parents[1] / "_private"
raw = root / "data/raw"
out = root / "results/extension"
out.mkdir(parents=True, exist_ok=True)
private = root / "rerun/extension"
private.mkdir(parents=True, exist_ok=True)
fonts = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(f for f in ["Malgun Gothic","AppleGothic","Noto Sans CJK KR","NanumGothic"] if f in fonts)
plt.rcParams.update({"axes.unicode_minus":False, "axes.spines.top":False, "axes.spines.right":False})
rng = np.random.default_rng(20261214)

def save(df, name, folder=out):
    df.to_csv(folder / (name + ".csv"), index=False, encoding="utf-8-sig")

def plot(name):
    plt.tight_layout()
    plt.savefig(out / (name + ".png"), dpi=155, bbox_inches="tight")
    plt.close()

def rankcorr(x):
    ranked = pd.DataFrame(x).rank().to_numpy()
    return np.corrcoef(ranked, rowvar=False)

def correlation(data, x, y, controls=()):
    a = data[[x,y,*controls]].dropna().to_numpy(float)
    def stat(z):
        r = rankcorr(z)
        if not controls:
            return r[0,1]
        p = np.linalg.inv(r)
        return -p[0,1] / np.sqrt(p[0,0]*p[1,1])
    draws = [stat(a[rng.integers(len(a),size=len(a))]) for _ in range(1000)]
    return [x,y,",".join(controls),len(a),stat(a),*np.quantile(draws,[.025,.975])]

headers = ["x","y","control","n","rho","lo","hi"]
def forest(data, labels, title, name, xlabel="스피어만 순위상관과 95% 구간"):
    fig, ax = plt.subplots(figsize=(9.8, max(3.4, .42*len(labels)+1.8)))
    ax.axvline(0, color="#879694", lw=1)
    ax.errorbar(data.rho,range(len(labels)),xerr=[data.rho-data.lo,data.hi-data.rho],fmt="o",color="#086c65",capsize=4)
    ax.set(yticks=range(len(labels)),yticklabels=labels,title=title,xlabel=xlabel)
    ax.invert_yaxis()
    plot(name)

folder = next(raw.glob("*옥스퍼드*"))
survey = pyreadr.read_r(str(folder / "formr.rds"))[None]
logs = pd.read_csv(next(folder.glob("telem*.txt")),sep="\t",dtype={"hashed_id":"string"})
assert set(logs.application_id_hex)=={"01006f8002326000"}
audit = {"survey_rows":len(survey),"session_rows":len(logs),"unique_ids":logs.hashed_id.nunique(),"duplicate_rows":logs.duplicated().sum()}
survey = survey.loc[survey.code.notna() & ~survey.code.duplicated(False)].copy()
survey["created"] = pd.to_datetime(survey.created,utc=True)
audit["unique_survey_rows"] = len(survey)
for col in ["enjoyment_attention","enjoymen_boring"]:
    survey[col] = 8 - survey[col]
for name, prefix in [("enjoyment","enjoymen"),("competence","competence_"),("autonomy","autonomy_")]:
    items=survey.filter(regex="^"+prefix)
    survey[name] = items.where(items.isin(range(1,8))).mean(axis=1)
for source, name in [("lc_recorded_at","start"),("nc_recorded_at","end")]:
    times = pd.to_datetime(logs[source], format="%m/%d/%Y %H:%M", errors="coerce")
    logs[name] = times.dt.tz_localize("America/Los_Angeles",ambiguous="NaT",nonexistent="NaT").dt.tz_convert("UTC")
logs["hours"] = logs.duration/3600
audit["all_equal"] = logs.start.eq(logs.end).sum()
audit["all_reversed"] = logs.start.gt(logs.end).sum()
audit["unparsed_or_dst"] = logs[["start","end"]].isna().any(axis=1).sum()
audit["duration_over_24h"] = (logs.hours>24).sum()
all_sessions = logs.drop_duplicates().loc[lambda x: x.hours.gt(0) & x.hashed_id.notna()].copy()
all_sessions["end_day"] = all_sessions.end.dt.tz_convert("America/Los_Angeles").dt.normalize()
all_users = all_sessions.groupby("hashed_id").agg(hours=("hours","sum"), sessions=("hours","size"), active_end_days=("end_day","nunique"), first=("end_day","min"), last=("end_day","max"))
all_users["span_end_days"] = (all_users["last"].dt.tz_localize(None)-all_users["first"].dt.tz_localize(None)).dt.days+1
all_users = all_users.drop(columns=["first","last"])
save(all_users.reset_index(drop=True),"oxford_person_full",private)
save(all_users.describe().T.reset_index(),"01_full_summary")
clean = logs.drop_duplicates().dropna(subset=["hashed_id","start","end"]).query("hours > 0").copy()
audit["clean_rows"] = len(clean)
fields = ["code","created","enjoyment","competence","autonomy"]
joined = clean.merge(survey[fields],left_on="hashed_id",right_on="code",validate="many_to_one")
audit["matched_ids"] = joined.hashed_id.nunique()
window = joined.loc[(joined.start>=joined.created-pd.Timedelta(days=14)) & (joined.start<joined.created) & (joined.end<joined.created)].copy()
window["day"] = window.start.dt.tz_convert("America/Los_Angeles").dt.date
audit["in_window_rows"]=len(window)
audit.update(window_equal=int((window.start==window.end).sum()),
             window_reversed=int((window.start>window.end).sum()),
             window_increasing=int((window.start<window.end).sum()),
             window_end_before_lower=int((window.end<window.created-pd.Timedelta(days=14)).sum()),
             window_over_24h=int((window.hours>24).sum()))
assert audit["window_equal"]+audit["window_reversed"]+audit["window_increasing"]==len(window)
def players(frame):
    user = frame.groupby("hashed_id").agg(hours=("hours","sum"),sessions=("hours","size"),active_days=("day","nunique"),first=("day","min"),last=("day","max"),enjoyment=("enjoyment","first"),competence=("competence","first"),autonomy=("autonomy","first"))
    user["span_days"] = (pd.to_datetime(user["last"])-pd.to_datetime(user["first"])).dt.days+1
    user["peak_day_share"] = frame.groupby(["hashed_id","day"]).hours.sum().groupby(level=0).max()/user.hours
    return user
people = players(window)
audit["window_users"] = len(people)
audit["users_over_336h"] = people.hours.gt(336).sum()
people = people.loc[people.hours<=336].copy()
people["pattern"]=np.select([people.active_days.ge(7),people.peak_day_share.ge(.5)],["7일 이상","6일 이하·하루 절반 이상"],default="6일 이하·분산")
save(people.drop(columns=["first","last"]).reset_index(drop=True),"oxford_person_14d",private)
save(people.groupby("pattern").agg(n=("hours","size"),median_h=("hours","median"),active_days=("active_days","median"),median_sessions=("sessions","median"),median_span=("span_days","median"),mean_enjoyment=("enjoyment","mean"),valid_enjoyment=("enjoyment","count")).reset_index(),"01_patterns")
save(people.select_dtypes("number").describe().T.reset_index(),"01_user_summary")
save(pd.DataFrame([audit]),"01_quality")
for freq in ["D","W","M"]:
    periods=pd.to_datetime(window.day).dt.to_period(freq).astype(str)
    agg=window.groupby(periods).agg(hours=("hours","sum"),sessions=("hours","size"),users=("hashed_id","nunique")).reset_index()
    save(agg,"01_calendar_"+freq)
    if freq=="D":
        fig,ax=plt.subplots(figsize=(9,3.6))
        ax.plot(agg.day,agg.hours,color="#146b64",marker="o")
        ax.set(title="설문 전 14일에 포함된 세션의 날짜별 총시간",ylabel="시간 합계",xlabel="미국 태평양 현지 시작일 · 날짜별 관찰 인원 상이")
        ax.set_xticks(range(0,len(agg),3),agg.day.iloc[::3],rotation=25)
        plot("01_calendar")
strict_rows=window.loc[(window.start<window.end)&(window.hours<=24)]
strict=players(strict_rows)
reverse_rows=window.loc[window.start<=window.end]
no_reverse=players(reverse_rows)
assert audit["users_over_336h"]==0
sizes={"main":(len(window),len(people)),"strict":(len(strict_rows),len(strict)),"no_reverse":(len(reverse_rows),len(no_reverse))}
# Use a separate stream for the middle condition to preserve existing bootstrap draws.

results=[]
for variant,frame in [("main",people),("strict",strict)]:
    for y in fields[2:]:
        results.append([variant,*correlation(frame,"hours",y)])
old_rng=rng
rng=np.random.default_rng(20261215)
for y in fields[2:]:
    results.append(["no_reverse",*correlation(no_reverse,"hours",y)])
rng=old_rng
effects=pd.DataFrame(results,columns=["sample",*headers])
for i,k in enumerate(["sessions","ids"]):
    effects[k]=effects["sample"].map(lambda x:sizes[x][i])
save(effects,"01_time_psych")
view=effects.iloc[[0,6,3,1,7,4,2,8,5]]
labels=[f"{term} · {cond}  (n={n:,})" for (term,cond),n in zip([(term,cond) for term in ["즐거움","유능감","자율성"] for cond in ["기본","역전만 제외","엄격"]],view.n)]
forest(view,labels,"설문 전 14일 이용시간과 심리 응답","01_time_psych","순위상관 ρ와 95% 구간 · 엄격 기준은 시작 < 종료, 길이 24시간 이하")
print(audit,effects.to_string(index=False))

book = pd.read_csv(raw/"survey/codebook.csv")
mapping = dict(zip(book.validated_column,book.output_column))
ac = pd.read_csv(next(root.glob("②*/*validated.csv")),encoding="latin-1",usecols=list(mapping)).rename(columns=mapping)
ac["play_frequency"]=7-pd.to_numeric(ac.play_frequency.str.extract(r"^([1-6])\.")[0],errors="coerce")
assert len(ac)==640
items=["fast_goal","fun","enjoyment","success","happiness","boredom"]
ac[items]=ac[items].where(ac[items].isin(range(1,6)))
pairs=ac[["fun","enjoyment"]].dropna()
tab=pd.crosstab(pairs.fun,pairs.enjoyment).reindex(index=range(1,6),columns=range(1,6),fill_value=0)
save(tab.reset_index(),"02_cross")
save(pd.DataFrame({name:ac[name].value_counts().sort_index() for name in items}).rename_axis("score").reset_index(),"02_distribution")
delta=pairs.enjoyment-pairs.fun
expected=(tab.sum(axis=0).to_numpy()@tab.sum(axis=1).to_numpy())/len(pairs)**2
agreement={"n":len(pairs),"same":delta.eq(0).sum(),"enjoyment_higher":delta.gt(0).sum(),"fun_higher":delta.lt(0).sum(),"kappa":(delta.eq(0).mean()-expected)/(1-expected),"mean_difference":delta.mean(),"mean_abs_difference":delta.abs().mean()}
save(pd.DataFrame([agreement]),"02_agreement")
rows=[]
for target in items[1:]:
    for controls in [(),("play_frequency",)]:
        rows.append(correlation(ac,"fast_goal",target,controls))
rows.append(correlation(ac,"fun","enjoyment"))
effects=pd.DataFrame(rows,columns=headers)
save(effects,"02_goal")
forest(effects,[label+suffix for label in ["재미","즐거움","성공감","행복감","지루함"] for suffix in [" · 전체"," · 빈도 통제"]]+["재미와 즐거움 간"],"목표에 빨리 도달했다는 느낌과 게임 경험","02_goal")
def gap(z):
    r=rankcorr(z)
    if z.shape[1]==3:
        return r[0,2]-r[0,1]
    adjusted=r[:3,:3]-np.outer(r[:3,3],r[:3,3])
    scale=np.sqrt(np.diag(adjusted))
    corr=adjusted/np.outer(scale,scale)
    return corr[0,2]-corr[0,1]
contrasts=[]
for extra in [[],["play_frequency"]]:
    x=ac[["fast_goal","fun","enjoyment",*extra]].dropna().to_numpy()
    draws=[gap(x[rng.integers(len(x),size=len(x))]) for _ in range(3000)]
    contrasts.append(["frequency" if extra else "raw",len(x),gap(x),*np.quantile(draws,[.025,.975])])
save(pd.DataFrame(contrasts,columns=["control","n","delta_rho","lo","hi"]),"02_difference")
print(agreement,contrasts,effects.to_string(index=False))

original=pd.read_csv(next(raw.glob("society/*61개국*.csv")),low_memory=False)
assert original.ResponseId.is_unique
d=original.loc[original.score.between(0,19)].copy()
d["korea"]=d.Residence.eq("South_Korea").astype(int)
d["income_value"]=pd.to_numeric(d.income,errors="coerce")
d["income_rank"]=d.groupby("Residence").income_value.rank(pct=True)
d["age10"]=(d.Age-30)/10
groups=d.groupby("Residence").score
summary=groups.agg(["size","mean","median","std"]).reset_index()
save(summary,"03_country")
save(pd.crosstab(d.Residence,d.score).reset_index(),"03_scores")
center=groups.transform("mean")
within=((d.score-center)**2).sum()/((d.score-d.score.mean())**2).sum()
save(pd.DataFrame([dict(raw=len(original),valid=len(d),published=13629,invalid=len(original)-len(d),within=within,between=1-within,income_missing=d.income_rank.isna().sum())]),"03_quality")
def compare(frame,label):
    a=frame.loc[frame.korea.eq(1),"score"].to_numpy()
    b=frame.loc[frame.korea.eq(0),"score"].to_numpy()
    sd=np.sqrt(((len(a)-1)*a.var(ddof=1)+(len(b)-1)*b.var(ddof=1))/(len(a)+len(b)-2))
    boot=[rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean() for _ in range(2000)]
    return [label,len(a),len(b),a.mean(),b.mean(),(a.mean()-b.mean())/sd,a.mean()-b.mean(),*np.quantile(boot,[.025,.975])]
comparisons=pd.DataFrame([compare(d.loc[groups.transform("size")>=m],m) for m in [1,50,75]],columns=["min_country_n","korea_n","other_n","korea","other","cohen_d","rho","lo","hi"])
save(comparisons.rename(columns={"rho":"gap"}),"03_bootstrap")
models=[]
for label,cols in [("raw",["korea"]),("age_gender",["korea","age10"]),("age_gender_income",["korea","age10","income_rank"])]:
    sub=d.dropna(subset=cols)
    design=sub[cols].copy()
    if label!="raw":
        design=design.join(pd.get_dummies(sub.Gender,prefix="gender",drop_first=True,dtype=float))
    design.insert(0,"intercept",1.)
    x=design.to_numpy(float)
    y=sub.score.to_numpy(float)
    bread=np.linalg.inv(x.T@x)
    beta=bread@x.T@y
    lever=((x@bread)*x).sum(axis=1)
    influence=(x@bread)*((y-x@beta)/(1-lever))[:,None]
    se=np.sqrt((influence**2).sum(axis=0))
    for term,v,s in zip(design.columns,beta,se):
        models.append([label,term,len(y),v,s,v-1.96*s,v+1.96*s])
model=pd.DataFrame(models,columns=["model","term","n","beta","se_HC3","lo","hi"])
save(model,"03_model")
kr=model.loc[model.term=="korea"].rename(columns={"beta":"rho"})
forest(kr,["통제 전","연령·성별","연령·성별·거주국 내 소득 순위"],"시간할인 점수 차이 · 한국 거주 응답자와 그 외 응답자","03_model","한국 거주 지표 회귀계수 (점) · HC3 95% 구간")
rates=[]
for name in ["presbias","absolmag","gainloss","delayspeed","subaddit"]:
    for key,subset in original.groupby(original.Residence.eq("South_Korea")):
        valid=subset.loc[subset[name].isin([0,1]),name]
        rates.append([name,"KR" if key else "other",len(valid),valid.sum(),valid.mean()])
save(pd.DataFrame(rates,columns=["indicator","group","n","cases","rate"]),"03_anomalies")
print(comparisons.to_string(index=False),kr.to_string(index=False),within)


