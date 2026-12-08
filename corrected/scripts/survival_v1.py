"""Kaplan-Meier time from receipt to closure, counting still-pending notices as censored.

Usage (from gras_comment/):  python scripts/survival_v1.py
Input: analysis/notices_merged.csv (from analysis_v1.py). Notices since 2017 only (letters give receipt dates).
Pending notices and ceased-evaluation letters carry no receipt date; it is interpolated from GRN order
(GRNs are assigned at receipt: Spearman 0.999 with known receipt dates; leave-one-out error median 8 d, p90 58 d).
GRNs above the last dated one are extrapolated at the recent arrival rate. They are censored at DATA_DATE.
"""
import numpy as np
import pandas as pd

import os
DATA_DATE = pd.Timestamp(os.environ.get("GRAS_DATE", "2026-11-02"))
df = pd.read_csv("analysis/notices_merged.csv", parse_dates=["received_dt", "filed_dt", "closed_dt"])
known = df.dropna(subset=["received_dt"]).sort_values("grn")
g, t = known.grn.values, known.received_dt.values.astype("int64")
recent = known.tail(60)
per_grn = (recent.received_dt.max() - recent.received_dt.min()) / (recent.grn.max() - recent.grn.min())


def est_received(grn):
    if grn <= g.max():
        return pd.Timestamp(int(np.interp(grn, g, t)))
    return known.received_dt.max() + per_grn * (grn - g.max())


pend = df.outcome == "pending"
miss = df.received_dt.isna() & (df.grn >= known.grn.min())  # pending + ceased letters (no receipt date printed)
df.loc[miss, "received_dt"] = df.loc[miss, "grn"].map(est_received)
df["received_estimated"] = miss
s = df[(df.grn >= known.grn.min()) & df.received_dt.notna()].copy()
s["event"] = ~pend.loc[s.index]
s["time"] = np.where(s.event, (s.closed_dt - s.received_dt).dt.days, (DATA_DATE - s.received_dt).dt.days)
s = s[s.time >= 0]


def km(time, event):
    """Kaplan-Meier survival curve as a Series indexed by day."""
    d = pd.DataFrame({"t": time, "e": event}).sort_values("t")
    at_risk, surv, out = len(d), 1.0, {}
    for tt, grp in d.groupby("t"):
        ev = grp.e.sum()
        if ev:
            surv *= 1 - ev / at_risk
            out[tt] = surv
        at_risk -= len(grp)
    return pd.Series(out)


def stats(sub):
    c = km(sub.time.values, sub.event.values)
    at = lambda day: c[c.index <= day].iloc[-1] if (c.index <= day).any() else 1.0
    med = c[c <= 0.5].index.min() if (c <= 0.5).any() else np.nan
    return {"n": len(sub), "pending": int((~sub.event).sum()), "median_days_KM": med,
            "closed_by_180d": f"{1 - at(180):.0%}", "closed_by_270d": f"{1 - at(270):.0%}",
            "closed_by_365d": f"{1 - at(365):.0%}", "closed_by_545d": f"{1 - at(545):.0%}"}


pd.set_option("display.width", 220)
print(f"Receipt -> closure, notices from GRN {known.grn.min()} on (received {known.received_dt.min():%b %Y}+), "
      f"censored at {DATA_DATE:%b %d %Y}; {int(pend.sum())} pending; receipt estimated from GRN order for {int(miss.sum())}\n")
rows = {"all": stats(s), "all, dated only": stats(s[~s.received_estimated])}
for y, sub in s.groupby(s.received_dt.dt.year):
    rows[int(y)] = stats(sub)
print(pd.DataFrame(rows).T.to_string())
p = s[~s.event]
print(f"\nPending notices: est. received {p.received_dt.min():%b %Y} to {p.received_dt.max():%b %Y}; "
      f"waiting so far median {p.time.median():.0f} d, max {p.time.max():.0f} d; "
      f"{(p.time > 365).sum()} have waited over a year")
s.to_csv("analysis/survival_input.csv", index=False)
