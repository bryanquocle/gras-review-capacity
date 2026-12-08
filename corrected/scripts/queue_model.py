"""GRAS review queue under the proposed mandatory-notification rule (Human Food fluid model, monthly steps).

Usage (from gras_comment/):  python scripts/queue_model.py
All inputs are aligned strictly to FDA's Human Foods Program (HFP) and FDA's PRIA (91 FR 51834).

Measured (Human Food Inventory, 2021-2025):
  - Mean closures/yr: 68.8  (70, 52, 85, 64, 73) -> BASE_CAP = 68.8
  - Mean arrivals/yr: 67.6  (estimated receipts from survival_input.csv: 61, 78, 46, 73, 80) -> BASE_FULL = 67.6
  - Current utilization ~98%: little slack to absorb additional volume.

FDA PRIA (91 FR 51834, Human Food inputs):
  - +94.1 additional full notices/yr (PRIA Table 15 Note 1, p. 29; Human Food share of 98.5 total)
  - Streamlined submissions (PRIA Table 6 p. 14 human independent conclusions x submissions/substance + 1,740 FEMA):
      Low:     942.7 * 1   + 1,740 =  2,683
      Primary: 1,885.4 * 2.5 + 1,740 =  6,454
      High:    2,828.1 * 4   + 1,740 = 13,052
  - Review effort: 63.0 hours per full notice (Table 15, p. 29) vs 11.03 hours per streamlined submission
    ("reviewed for posting", Table 11, p. 24); both priced at the identical GS-13-5 + GS-14-5 composite rate ($275.75/hr).
  - Proposed compliance window: 12 months under proposed 21 CFR 170.305 (PRIA pp. 31, 43, 47).
    (24-month and 36-month windows are PRIA Regulatory Alternatives 4 and 1.)
  - Starting backlog: 90 Human Food pending notices (PRIA Table 4, p. 12); sensitivity tested at 51 (Dec 7, 2026 Inventory).

Conservative exclusions:
  - Excludes PRIA's projected 11.6% resubmission load (+10.9 human full notices/yr and ~749 streamlined resubmissions,
    Tables 11 & 15) and stochastic arrival/service variance near capacity.

Disciplines:
  PRIORITY  Full notices reviewed ahead of streamlined submissions (streamlined uses residual capacity only).
  FIFO      One shared queue in arrival order, reflecting identical GS-13/14 reviewer pricing in PRIA Tables 11 & 15.
"""
import pandas as pd

BASE_CAP = 68.8           # mean Human Food closures/yr (2021-2025)
BASE_FULL = 67.6          # mean Human Food estimated receipts/yr (2021-2025)
EXTRA_FULL = 94.1         # PRIA Table 15 Note 1 (Human Food primary estimate)
STREAM_W = 11.03 / 63.0   # streamlined-to-full hours ratio (PRIA Tables 11 & 15)
WINDOW_M = 12             # proposed 1-year window under 21 CFR 170.305
MONTHS = 12 * 10


def run(cap_mult, n_stream, discipline="PRIORITY", backlog0=90.0, window_m=WINDOW_M):
    cap = BASE_CAP * cap_mult / 12.0
    full_in = (BASE_FULL + EXTRA_FULL) / 12.0
    stream_in = n_stream * STREAM_W / float(window_m)
    qf, qs = float(backlog0), 0.0
    rows = []
    for m in range(MONTHS):
        s_in = stream_in if m < window_m else 0.0
        qf += full_in
        qs += s_in
        if discipline == "FIFO":
            tot = qf + qs
            done = min(cap, tot)
            share = qf / tot if tot else 0.0
            qf -= done * share
            qs -= done * (1.0 - share)
            wait_full = (qf + qs) / cap
        else:
            df_ = min(cap, qf)
            qf -= df_
            qs -= min(cap - df_, qs)
            wait_full = qf / cap
        rows.append({
            "month": m + 1,
            "backlog_full_eq": qf + qs,
            "streamlined_left": qs / STREAM_W,
            "added_wait_full_months": wait_full,
        })
    return pd.DataFrame(rows)


def summary(df, window_m=WINDOW_M):
    at = lambda y: df.loc[df.month == 12 * y].iloc[0]
    clear = df.loc[df.streamlined_left < 1, "month"]
    cleared = round(clear.min() / 12.0, 1) if len(clear) and df.streamlined_left.iloc[window_m:].min() < 1 else ">10"
    res = {f"added wait yr{y} (mo)": round(at(y).added_wait_full_months, 1) for y in (1, 2, 3, 5)}
    res["backlog yr2 (full-eq)"] = round(at(2).backlog_full_eq)
    res["streamlined cleared by (yr)"] = cleared
    return res


if __name__ == "__main__":
    pd.set_option("display.width", 240)
    total_in = BASE_FULL + EXTRA_FULL
    need = total_in / BASE_CAP
    print(f"Capacity needed just to keep pace with Human Food full notices: x{need:.2f} today's throughput "
          f"({total_in:.1f}/yr vs {BASE_CAP:.1f}/yr; baseline arrivals {BASE_FULL:.1f}/yr)\n")

    out = []
    for disc in ("PRIORITY", "FIFO"):
        for n in (2683, 6454, 13052):
            for mult in (1.0, 1.5, 2.5, 3.5):
                out.append({"discipline": disc, "streamlined": n, "capacity_x": mult, **summary(run(mult, n, disc))})
    print(pd.DataFrame(out).to_string(index=False))

    print("\n--- Sensitivity: Starting backlog 51 (Dec 7, 2026 Inventory) vs 90 (PRIA Table 4) | streamlined=6,454 | 12-mo window ---")
    sens_b = []
    for disc in ("PRIORITY", "FIFO"):
        for mult in (1.0, 2.5):
            for b0 in (51.0, 90.0):
                sens_b.append({"discipline": disc, "capacity_x": mult, "backlog0": int(b0), **summary(run(mult, 6454, disc, backlog0=b0))})
    print(pd.DataFrame(sens_b).to_string(index=False))

    print("\n--- Regulatory Alternatives: Streamlined window 12m (Proposed) vs 24m (Alt 4) vs 36m (Alt 1) | FIFO | streamlined=6,454 | backlog0=90 ---")
    sens_w = []
    for wm in (12, 24, 36):
        for mult in (1.0, 2.5):
            sens_w.append({"window_mo": wm, "capacity_x": mult, **summary(run(mult, 6454, "FIFO", backlog0=90.0, window_m=wm), window_m=wm)})
    print(pd.DataFrame(sens_w).to_string(index=False))
