"""First-pass GRAS review-time and outcome analysis.

Usage (from gras_comment/):  python scripts/analysis_v1.py
Inputs: data/GRAS_inventory_2026-11-02.csv, data/letter_dates_v2.csv, data/coding_final.csv
Outputs: analysis/notices_merged.csv and summary tables printed to stdout.

Clock definitions:
  pre_filing_days  received -> filed  (time before FDA's 180-day clock starts; 2017+ letters only)
  review_days      filed -> closure   (the period the 180-day + 90-day-extension rule governs)
  total_days       received -> closure
"""
import re
import numpy as np
import pandas as pd

CLASSES = {1: "Enzyme", 2: "Microbial strain", 3: "Precision-ferm protein", 4: "HMO", 5: "Sweetener",
           6: "Lipid/oil", 7: "Protein", 8: "Carb/fiber", 9: "Botanical", 10: "Color/carotenoid",
           11: "Nutrient", 12: "Processing aid/antimicrobial", 13: "Biomass", 14: "Other", 15: "Whole food"}
import os; GRAS_DATE = os.environ.get("GRAS_DATE", "2026-11-02")
TODAY = pd.Timestamp(GRAS_DATE)

inv = pd.read_csv(f"data/GRAS_inventory_{GRAS_DATE}.csv", dtype=str).fillna("")
inv["grn"] = inv["GRAS Notice (GRN) No."].str.extract(r"(\d+)")[0].astype(int)
let = pd.read_csv("data/letter_dates_v2.csv", dtype=str).fillna("")
let["grn"] = let.grn.astype(int)
cod = pd.read_csv("data/coding_final.csv", dtype=str)
cod["grn"] = cod.grn.astype(int)

df = inv[["grn", "Substance", "Notifier", "Date of filing", "Date of closure", "FDA's Letter"]].merge(
    let[["grn", "received", "filed", "cease_request"]], on="grn", how="left").merge(cod[["grn", "class"]], on="grn", how="left")
def d(s):
    s = s.fillna("").str.strip()
    us = pd.to_datetime(s, errors="coerce", format="%m/%d/%Y")          # inventory: 05/15/2026
    return us.fillna(pd.to_datetime(s, errors="coerce", format="%B %d, %Y"))  # letters: May 15, 2026
df["filed_dt"] = d(df["Date of filing"]).fillna(d(df["filed"].fillna("")))
df["received_dt"] = d(df["received"].fillna(""))
df["closed_dt"] = d(df["Date of closure"])

# Guard against literal year typos in signed FDA response letters (never invent dates; null the bad field)
bad_fc = df.filed_dt.notna() & df.closed_dt.notna() & (df.filed_dt > df.closed_dt)
for g in df.loc[bad_fc, "grn"]:
    print(f"[date_guard] GRN {g}: filed_dt > closed_dt -> setting filed_dt = NaT")
df.loc[bad_fc, "filed_dt"] = pd.NaT

bad_rf = df.received_dt.notna() & df.filed_dt.notna() & (df.received_dt > df.filed_dt)
for idx in df.index[bad_rf]:
    g = int(df.at[idx, "grn"])
    if g == 828 or (df.at[idx, "closed_dt"] - df.at[idx, "received_dt"]).days < 120:
        print(f"[date_guard] GRN {g}: received_dt > filed_dt (typo in received_dt) -> setting received_dt = NaT")
        df.at[idx, "received_dt"] = pd.NaT
    else:
        print(f"[date_guard] GRN {g}: received_dt > filed_dt (typo in filed_dt) -> setting filed_dt = NaT")
        df.at[idx, "filed_dt"] = pd.NaT

df["year_filed"] = df.filed_dt.dt.year


def outcome(s):
    s = s.lower()
    if "pending" in s:
        return "pending"
    if "ceased" in s or "cease" in s:
        return "ceased"
    if "does not provide a basis" in s or "insufficient" in s:
        return "no_basis"
    if "no questions" in s:
        return "no_questions"
    return "other"


df["outcome"] = df["FDA's Letter"].map(outcome)
df["class_name"] = df["class"].map(lambda c: CLASSES.get(int(c)) if pd.notna(c) and str(c).strip() != "" else "Uncoded (new since Nov 2)")
df["pre_filing_days"] = (df.filed_dt - df.received_dt).dt.days
df["review_days"] = (df.closed_dt - df.filed_dt).dt.days
df["total_days"] = (df.closed_dt - df.received_dt).dt.days

for col in ("pre_filing_days", "review_days", "total_days"):
    assert (df[col].dropna() >= 0).all(), f"Negative duration found in {col}"

df.to_csv("analysis/notices_merged.csv", index=False)

pd.set_option("display.width", 220)
print(f"notices {len(df)} | filed date known {df.filed_dt.notna().sum()} | received known {df.received_dt.notna().sum()}")
print("\nOutcomes:", df.outcome.value_counts().to_dict())

closed = df[df.outcome != "pending"]
era = pd.cut(closed.year_filed, [1997, 2005, 2010, 2015, 2020, 2023, 2026], labels=["1998-05", "06-10", "11-15", "16-20", "21-23", "24-26"])
print("\nReview time (filed -> closure, days) by filing era:")
g = closed.groupby(era, observed=True).review_days
print(pd.DataFrame({"n": g.count(), "median": g.median(), "p75": g.quantile(.75), "share_over_180": g.apply(lambda x: (x > 180).mean()).round(2),
                    "share_over_270": g.apply(lambda x: (x > 270).mean()).round(2)}).to_string())

r = closed.dropna(subset=["pre_filing_days"])
print(f"\nPre-filing wait (received -> filed), 2017+ (n={len(r)}): median {r.pre_filing_days.median():.0f} d, "
      f"p75 {r.pre_filing_days.quantile(.75):.0f} d, max {r.pre_filing_days.max():.0f} d")
print("by year received (median):", r.groupby(r.received_dt.dt.year).pre_filing_days.median().round().to_dict())
pf_yr = r.groupby(r.received_dt.dt.year).pre_filing_days.agg(["count", "median"])
pf_yr["median"] = pf_yr["median"].round(1)
print(pf_yr.to_string())
t = closed.dropna(subset=["total_days"])
print(f"Total (received -> closure), n={len(t)}: median {t.total_days.median():.0f} d, p75 {t.total_days.quantile(.75):.0f} d")

nq = closed[closed.outcome == "no_questions"]
print("\nBy class (closed notices): n, median review days (no-questions letters), share ceased")
c = closed.groupby("class_name")
tab = pd.DataFrame({"n": c.size(), "median_review_days_NQ": nq.groupby("class_name").review_days.median(),
                    "median_prefiling_days": closed.groupby("class_name").pre_filing_days.median(),
                    "share_ceased": c.outcome.apply(lambda x: (x == "ceased").mean()).round(2),
                    "share_no_basis": c.outcome.apply(lambda x: (x == "no_basis").mean()).round(3)}).sort_values("median_review_days_NQ", ascending=False)
print(tab.to_string())

p = df[df.outcome == "pending"]
print(f"\nPending now: {len(p)}; filed-date known for {p.filed_dt.notna().sum()}")
print("Arrivals per year (filed):", df.groupby("year_filed").size().tail(10).to_dict())
closures_yr = closed.groupby(closed.closed_dt.dt.year).size()
print("Closures per year (2017-2026):", {int(k): int(v) for k, v in closures_yr.loc[closures_yr.index >= 2017].items()})
c21_25 = closures_yr.loc[(closures_yr.index >= 2021) & (closures_yr.index <= 2025)]
print(f"2021-2025 mean closures/yr: {c21_25.mean():.2f}")
