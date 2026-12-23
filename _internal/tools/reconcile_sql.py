"""Compare each result as a multiset. MySQL rounds aggregate ratios to four decimals."""
import pandas as pd
import numpy as np
from pathlib import Path

d = pd.read_csv("data/bank_cleaned.csv")
d["age_days"] = pd.cut(d.pdays, [-1,90,180,99999], labels=["0-90","91-180","181+"])
A, W, N = d.campaign.sum(), d.subscribed.sum(), len(d)
seen = set()


def check(i, rows, keys=1):
    actual = pd.read_csv(Path("_internal/evidence/sql") / f"Q{i:02}.csv")
    expected = pd.DataFrame(rows, columns=actual.columns)
    def ordered(frame):
        return frame.sort_values(list(frame.columns[:keys])).reset_index(drop=True)
    pd.testing.assert_frame_equal(ordered(actual), ordered(expected), check_dtype=False,
                                  atol=.000101, rtol=0)
    seen.add(i)


def group(i, key, fn, data=d, accept=lambda g: True):
    items = []
    for k,g in data.groupby(key, observed=True):
        if accept(g):
            items.append([*(k if isinstance(k,tuple) else (k,)), *fn(g)])
    check(i,items,2 if isinstance(key,list) else 1)


def rate(g):
    return g.subscribed.mean()


def wins(g):
    return g.subscribed.sum()


def volume(g):
    return g.campaign.sum()


def extra(g):
    return (g.campaign-5).clip(lower=0).sum()


check(1, [[N,A,W,N-W,W/N]])
check(2, [[A/N,A/W]])
group(3,"campaign",lambda g:[len(g),volume(g)])
group(4,"frequency",lambda g:[volume(g)],d[d.y=="no"])
group(5,"frequency",lambda g:[volume(g),100*volume(g)/A])
group(6,"job",lambda g:[wins(g),len(g)])
group(7,"education",lambda g:[len(g),rate(g)])
group(8,["age_group","frequency"],lambda g:[len(g),len(g)/(d.frequency==g.frequency.iloc[0]).sum()])
group(9,"loan_status",lambda g:[len(g),wins(g)],d[d.balance<0])
group(10,"balance_group",lambda g:[rate(g)-W/N])
group(11,"month",lambda g:[len(g),rate(g)],accept=lambda g:len(g)>N/12)
seg, caps, steps, responses = [], [], [], []
for prior,part in [("all",d), ("none",d[d.previous==0]), ("prior",d[d.previous>0])]:
    last = None
    for k in range(3,8):
        g = part[part.campaign>k]
        e = volume(g)-k*len(g)
        w = wins(g)
        net = e/2-25*w
        if prior=="all":
            caps.append([k,len(g),w,e,e/A])
            steps.append([k,e,len(g) if k<7 else np.nan])
            responses.append([k,len(g),rate(g)])
        else:
            seg.append([prior,k,len(g),w,e,25*w,net,2*e/w,net-last if last is not None else np.nan])
        last = net
check(12,seg,2)
group(13,"month",lambda g:[len(g),(g.contact=="unknown").sum()])
rank = d.groupby(["frequency","contact"]).subscribed.agg(["mean","size"])
rank["pos"] = rank.groupby(level=0)["mean"].rank(method="dense",ascending=False)
check(14,rank.reset_index().values.tolist(),2)
group(15,"y",lambda g:[len(g)],d[d.duration==0])
group(16,"history",lambda g:[len(g),wins(g),rate(g)])
u=d[(d.previous>0)&(d.poutcome=="unknown")]
check(17,[[len(u),wins(u)]])
group(18,"age_days",lambda g:[len(g),rate(g)])
group(19,"history",lambda g:[volume(g),g.previous.mean()],d[d.previous>0])
group(20,"contact",lambda g:[len(g),rate(g)],d[d.history=="success"])
group(21,"frequency",lambda g:[wins(g),wins(g)/W])
check(22,[[d.campaign.median()]])
group(23,"campaign",lambda g:[len(g),rate(g)],accept=lambda g:len(g)>=100)
group(24,"contact",lambda g:[extra(g),extra(g)/volume(g)])
group(25,"loan_status",lambda g:[len(g),(g.campaign>5).mean()])
check(26,caps)
check(27,steps)
group(28,"month",lambda g:[extra(g)])
group(29,"history",lambda g:[wins(g),extra(g)],d[d.campaign>5])
check(30,responses)
assert seen==set(range(1,31))
print("Python matched all 30 result sets")
