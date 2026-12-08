"""GRAS review queue under the proposed mandatory-notification rule (fluid FIFO model, monthly steps).

Usage (from gras_comment/):  python scripts/queue_model.py
All inputs are FDA's own numbers or measured from the inventory; every assumption is listed below.

Measured (inventory, 2021-2025):  ~69 closures/yr and ~69 arrivals/yr  -> utilisation ~100% today.
FDA PRIA (91 FR 51834):  +98.5 full notices/yr; one-time streamlined submissions 6,740 (range 2,740-13,740);
                         ~63 review hours per full notice, ~11 per streamlined submission.
Assumptions (stated in the comment):
  - capacity = today's throughput x a staffing multiplier; work measured in "full-notice equivalents"
    (a streamlined submission = 11/63 = 0.175 of a full notice)
  - streamlined submissions arrive evenly over the first 24 months (compliance window not yet fixed)
  - starting backlog = 94 notices (FDA, Mar 2025); 40 is the posted-pending lower bound
  - "added wait" = queueing delay on top of today's ~9.5-month receipt-to-closure time
Disciplines:
  PRIORITY full notices first; streamlined submissions use leftover capacity only. PRIA says streamlined
           submissions are "reviewed for posting" (11.03 h each), i.e. a lighter track: this is the MAIN case.
  FIFO     one shared queue in arrival order: worst case, if the same reviewers handle both.
PRIA (checked Nov 2 2026) contains no staffing, hiring, backlog, review-time or 180-day analysis. It also says
94 FILED notices were pending in Mar 2025, while the inventory shows only 40 pending: some filed notices are
not posted, so the survival analysis may undercount slow notices.
"""
import numpy as np
import pandas as pd

BASE_CAP = 69.0          # full-notice equivalents closed per year today
BASE_FULL = 69.0         # full notices arriving per year today
EXTRA_FULL = 98.5        # PRIA
STREAM_W = 11 / 63       # work of one streamlined submission, in full-notice equivalents
WINDOW_M = 24            # months over which streamlined submissions arrive
MONTHS = 12 * 10


def run(cap_mult, n_stream, discipline="FIFO", backlog0=94.0):
    cap = BASE_CAP * cap_mult / 12
    full_in = (BASE_FULL + EXTRA_FULL) / 12
    stream_in = n_stream * STREAM_W / WINDOW_M
    qf, qs = backlog0, 0.0           # queued work (full-notice equivalents)
    rows = []
    for m in range(MONTHS):
        s_in = stream_in if m < WINDOW_M else 0.0
        qf += full_in
        qs += s_in
        if discipline == "FIFO":
            tot = qf + qs
            done = min(cap, tot)
            share = qf / tot if tot else 0
            qf -= done * share
            qs -= done * (1 - share)
            wait_full = (qf + qs) / cap      # a full notice arriving now waits behind everything
        else:
            df_ = min(cap, qf)
            qf -= df_
            qs -= min(cap - df_, qs)
            wait_full = qf / cap
        rows.append({"month": m + 1, "backlog_full_eq": qf + qs, "streamlined_left": qs / STREAM_W,
                     "added_wait_full_months": wait_full})
    return pd.DataFrame(rows)


def summary(df):
    at = lambda y: df.loc[df.month == 12 * y].iloc[0]
    clear = df.loc[df.streamlined_left < 1, "month"]
    return {f"added wait yr{y} (mo)": round(at(y).added_wait_full_months, 1) for y in (1, 2, 3, 5)} | {
        "backlog yr2 (full-eq)": round(at(2).backlog_full_eq), "streamlined cleared by (yr)":
        round(clear.min() / 12, 1) if len(clear) and df.streamlined_left.iloc[WINDOW_M:].min() < 1 else ">10"}


pd.set_option("display.width", 240)
need = (BASE_FULL + EXTRA_FULL) / BASE_CAP
print(f"Capacity needed just to keep pace with full notices: x{need:.2f} today's throughput "
      f"({BASE_FULL + EXTRA_FULL:.0f}/yr vs {BASE_CAP:.0f}/yr)\n")
out = []
for disc in ("FIFO", "PRIORITY"):
    for n in (2740, 6740, 13740):
        for mult in (1.0, 1.5, 2.5, 3.5):
            out.append({"discipline": disc, "streamlined": n, "capacity_x": mult, **summary(run(mult, n, disc))})
print(pd.DataFrame(out).to_string(index=False))
print("\nSensitivity: starting backlog 40 instead of 94 (FIFO, 6,740 streamlined, capacity x2.5):",
      summary(run(2.5, 6740, "FIFO", backlog0=40)))
