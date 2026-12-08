# Re-run on fresh inventory, Dec 7 2026
Inventory: data/GRAS_inventory_2026-12-07.csv (FDA "last updated 12/4/2026"; raw .xls kept; cp1252 -> utf-8, header lines stripped).
Run: `GRAS_DATE=2026-12-07` + scripts in order collect_letters -> parse_letters -> analysis_v1 -> survival_v1 -> queue_model. Nov 2 outputs backed up in analysis_2026-11-02\ and data\letter_dates*_2026-11-02.csv.
Changes since Nov 2: 15 new notices (GRN 1361-1375, all pending, UNCODED - class "Uncoded (new since Nov 2)"); 4 closed (1338, 1348, 1350, 1354; all letters parsed); pending 40 -> 51.
Comment numbers changed: 1,360->1,375 notices; 642->646 letters; median receipt->response 289->288 d; pending in Inventory 40->51; precision-ferm proteins 23/184/30% -> 24/178/29%; sweeteners 151/162 -> 154/161.
Unchanged: pre-filing medians (22-35; 2020-26 range 84-204; 2022 = 204), 2021-23 review 256 d / 42% >270, 1% of 2025 closed within 180 d vs 29% (2017), 69/yr, x2.4, queue table (inputs fixed).


## 2026-12-07 (post-audit revision)
- `CODEBOOK_DRAFT.md`: updated line 48 to reflect the 15-class taxonomy (Class 15 added Nov 2, 2026).
- `scripts/parse_letters.py`: excluded `"amendment"` and `"supplement"` clauses from the notice receipt-date regex (`received` count: 542 -> 540; fixed false amendment dates on ceased notices GRN 912 and GRN 1007).
- `scripts/analysis_v1.py`: added chronological guards for 4 signed FDA response letters with literal year typos (GRN 828 invalid `received_dt`; GRN 850, 1043, 1205 invalid `filed_dt`); asserted zero negative durations in `pre_filing_days`, `review_days`, and `total_days`. Re-run outputs: 2021-2023 `filed -> closure` median 254 d (41% > 270 d); 2024-2026 closed-only median 159 d (2% > 270 d); 2021-2025 mean closures 68.8/yr; 2019 pre-filing median 58 d (n=53).
- `scripts/survival_v1.py`: re-run (`received -> closure`, GRN 671+, n=705, 51 pending, 166 GRN-estimated receipt dates): overall KM median 288 d (13% by 180 d, 44% by 270 d); 2025 cohort KM median 314 d (1% by 180 d vs 29% in 2017); 2021-2025 mean estimated arrivals 67.6/yr.
- `scripts/queue_model.py`: aligned strictly to Human Food (HFP) PRIA inputs (`BASE_CAP=68.8`, `BASE_FULL=67.6`, `EXTRA_FULL=94.1` -> 161.7/yr = 2.35x; streamlined 6,454 [2,683-13,052] over the proposed 12-month window under `21 CFR 170.305`; `backlog0=90` with `51` sensitivity; Regulatory Alternatives 4 [24-mo] and 1 [36-mo] window sensitivities). Priority added wait at 1.0x: yr1 31.9 mo (2.7 yr), yr5 96.7 mo (8.1 yr). FIFO added wait at 1.0x (12-mo window): yr1 229.0 mo (19.1 yr), yr5 293.8 mo (24.5 yr).
