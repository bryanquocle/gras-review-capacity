# GRAS review capacity: data and code behind a public comment to FDA

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24984523.svg)](https://doi.org/10.5281/zenodo.24984523)

This repository holds the data, code and outputs behind a public comment on FDA's proposed rule making GRAS notification mandatory (Docket [FDA-2025-N-3262](https://www.regulations.gov/docket/FDA-2025-N-3262), 91 FR 51834, August 11, 2026). The comment was filed on December 8, 2026.

The comment supports mandatory notification and asks whether FDA's notice review program has the capacity to meet the rule's timelines at the inflow FDA itself projects.

**Author:** Bryan Quoc Le, Ph.D., Mendocino Food Consulting LLC
**Plain-language summary:** [How Long Will FDA Take on Your GRAS Notice?](https://tools.mendocinofoodconsulting.com/gras-timeline/whitepaper/)
**Archive and DOI:** [doi:10.5281/zenodo.24984523](https://doi.org/10.5281/zenodo.24984523) (all versions; v1.0.0 is [10.5281/zenodo.24984524](https://doi.org/10.5281/zenodo.24984524)). The archive includes the 644 FDA letter PDFs.

## Findings as filed

| Finding | Value |
| --- | --- |
| Notices analyzed (GRAS Notice Inventory, human food, exported Dec 7, 2026) | 1,375 |
| FDA response letters with recovered receipt and filing dates | 646 |
| Median receipt-to-filing wait, notices received 2016–2018 | 22–35 days |
| Median receipt-to-filing wait, notices received 2020–2026 | 84–204 days |
| Median receipt-to-response time (Kaplan–Meier, GRN 671 onward) | 288 days |
| Notices received in 2025 / 2017 closed within 180 days of receipt | 1% / 29% |
| Median filing-to-response time, notices filed 2021–2023 | 256 days (42% over 270 days) |
| Notices received and closed per year, 2021–2025 | about 69 |
| Throughput needed to keep pace with PRIA-projected inflow (69 + 98.5 per year) | about 2.4× today's |
| Added wait for a new full notice, capacity unchanged, full notices reviewed first | 2.8 years (year 1), 8.5 years (year 5) |
| Same, all submissions reviewed in order of receipt (6,740 streamlined, 24-month window) | more than 11 years (year 1) |

The comment itself is in [`comment/`](comment/). The numbers above come from [`as_filed/`](as_filed/).

## Two versions of the code

| Folder | What it is |
| --- | --- |
| [`as_filed/`](as_filed/) | The exact scripts and outputs that produced the filed comment (December 7, 2026). |
| [`corrected/`](corrected/) | The same scripts after an audit later on December 7: date-typo guards for four FDA letters, a stricter receipt-date regex and queue inputs restricted to human food in the PRIA. |

The corrections move several numbers slightly and change none of the findings or recommendations. They are listed side by side in [`CORRECTIONS.md`](CORRECTIONS.md). Cite the corrected values for new work.

## Reproduce

Requires Python 3.9+ with `pandas`, `numpy` and `pdfplumber` (`pip install -r requirements.txt`).

```
python reproduce.py            # rebuilds both versions from the shipped letter dates
python reproduce.py --parse    # also re-extracts dates from the 644 FDA letter PDFs
```

Outputs land in `build/<version>/outputs/` and should match `<version>/outputs/` (verified on December 8, 2026; the only difference is a trailing blank line). The letter PDFs (159 MB) are not in this repository. They are in the Zenodo archive, or can be downloaded from FDA with `collect_letters.py`.

## Data

| File | Contents |
| --- | --- |
| `data/GRAS_inventory_2026-12-07.csv` | FDA GRAS Notice Inventory, human food, exported December 7, 2026 (FDA "last updated 12/4/2026") |
| `data/GRAS_inventory_2026-11-02.csv` | The earlier export used for ingredient coding |
| `data/letter_dates.csv` | Letter URLs and status for notices without an Inventory filing date |
| `<version>/data/letter_dates_v2.csv` | Receipt, filing and cease-request dates parsed from FDA letters |
| `data/CODEBOOK.md` | The 15-class ingredient codebook |
| `data/coding_input.csv`, `coding_passA.csv`, `coding_passB.csv` | Coding input and two independent coding passes (class κ = 0.95) |
| `data/handcheck_150_random_plus_disagreements.csv` | Manual check of 150 random notices plus all pass disagreements (κ = 0.92 on the random 150) |
| `data/class15_overrides.csv`, `route_resolutions_2026-11-28.csv` | Documented overrides applied at merge |
| `data/coding_final.csv` | Final ingredient class for every notice |
| `data/FDA_PRIA_GRAS_proposed_rule.pdf` | FDA's Preliminary Regulatory Impact Analysis for the proposed rule |

## Limitations

Receipt dates for pending and cease-to-evaluate notices are estimated from GRN order (Spearman ρ = 0.999 against known dates; median absolute error 8 days). The 2026 cohort is too recent to assess fully. Queue-model results are scenarios, not forecasts, and the model does not represent changes in notice complexity. Ingredient classes were assigned with AI-assisted coding and a manual check by the author.

## License

Code: MIT ([`LICENSE`](LICENSE)). Data and text: see [`LICENSE-DATA.md`](LICENSE-DATA.md).

## Citation

See [`CITATION.cff`](CITATION.cff).
