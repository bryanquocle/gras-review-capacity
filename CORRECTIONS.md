# Corrections after filing

The comment filed on December 8, 2026 used the scripts in [`as_filed/`](as_filed/). A code audit later on December 7, 2026 made four changes, now in [`corrected/`](corrected/). None of them changes a finding or a recommendation. The filed comment is unchanged; this file records the differences.

## What changed in the code

1. **Receipt-date regex** (`parse_letters.py`): Clauses about an *amendment* or *supplement* are no longer read as the notice's receipt date. This removed false receipt dates for GRN 912 and GRN 1007. Receipt dates recovered: 542 → 539 after the date guards below.
2. **Date guards** (`analysis_v1.py`): Four signed FDA letters contain a literal year typo, which produced impossible orderings (GRN 828 receipt date; GRN 850, 1043 and 1205 filing dates). Those dates are now set to missing, and the script asserts that no duration is negative.
3. **Queue inputs** (`queue_model.py`): Inputs are restricted to human food in the PRIA: 94.1 additional full notices per year (not 98.5), a starting backlog of 90 (not 94), throughput of 68.8 closures per year and 67.6 arrivals per year (2021–2025 means).
4. **Streamlined submission window** (`queue_model.py`): The base case uses the proposed rule's 12-month window under 21 CFR 170.305 (not 24 months). The 24- and 36-month windows of the PRIA's Regulatory Alternatives 4 and 1 are run as sensitivities.

## Numbers that moved

| Quantity | As filed | Corrected |
| --- | --- | --- |
| Receipt dates recovered from letters | 542 | 539 |
| Median filing-to-response time, notices filed 2021–2023 | 256 days | 254 days |
| Share of those over 270 days | 42% | 41% |
| Throughput needed to keep pace | 2.43× (168 vs 69 per year) | 2.35× (161.7 vs 68.8 per year) |
| Added wait, capacity 1.0×, full notices first: year 1 / year 5 | 2.8 / 8.5 years | 2.7 / 8.1 years |
| Added wait, capacity 1.5×, full notices first: year 1 / year 5 | 1.5 / 4.0 years | 1.4 / 3.7 years |
| Added wait, capacity 2.5×, full notices first: year 1 / year 5 | 6.2 / 4.8 months | 5.6 / 2.7 months |
| Added wait, capacity 3.5×, full notices first: year 1 / year 5 | 1.0 / 0 months | 0.5 / 0 months |
| Added wait, capacity 1.0×, order of receipt, central streamlined estimate: year 1 | 11.3 years (6,740 over 24 months) | 19.1 years (6,454 over 12 months); 10.9 years over 24 months |

## Numbers that did not move

Notices analyzed (1,375), letters (646), receipt-to-filing medians by year (22–35 days in 2016–2018; 84–204 days in 2020–2026; 204 days in 2022), median receipt-to-response time (288 days), share of 2025 and 2017 notices closed within 180 days of receipt (1% and 29%), closures per year (about 69), pending notices in the Inventory (51) and every value in the comment's ingredient-class table. Outside that table, the lipid/oil median review time moved from 178.5 to 178.0 days, and two classes' median pre-filing waits moved (lipid/oil 61.5 → 66.5 days; sweeteners 83 → 85 days).

## Wording

The filed comment describes the 256-day median as applying to notices *received* in 2021–2023. It is the median for notices *filed* in 2021–2023, as computed in `analysis_v1.py`.
