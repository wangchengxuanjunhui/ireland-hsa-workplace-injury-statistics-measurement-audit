# -*- coding: utf-8 -*-
"""Generate Numbers_traceability_stage3_v02_IE.md from the v0.2 reconciliation output."""
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
REC = HERE / "stage3_v02_numbers_reconciliation_ie.json"
MS = S3 / "Manuscript_draft_v0.2_IE.md"
TP = S3 / "Title_Page_EJPH_v0.2_IE.md"
STROBE = S3 / "STROBE_checklist_en_v2_IE.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_IE.md"
OUT = S3 / "Numbers_traceability_stage3_v02_IE.md"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

d = json.loads(REC.read_text(encoding="utf-8"))
g = d["groups"]
desc = {
    "structure": "Title, section order, abstract 200 words, 5 keywords, body 6,079 words, anonymisation, 403 lines, repo URL twice, no first-person, no defensive stock phrases, no placeholders",
    "abstract": "21 sources, 29 panels, 200 assertions, 90 checks, 63/56/7, 2.2/1.3, 36, 11,086, 58→63 in final review, county 56 of 58, 47→49, 53→54, 28→38, 43→44, 19,000, 13 of 91, rounding tolerance, 32 changed, 10,437/18,100/22,029",
    "table1a": "9 rows × 5 columns plus panel closure, shares, changes and rates",
    "table1b": "11 preliminary-to-final rows plus panel closure and percentage changes",
    "table2a": "19 NACE sections × 2024/2025/share/change, totals, ten-year total 457",
    "table2b": "19 NACE sections × 2024/2025 worker/non-worker/total/change/percentage, status totals and shares",
    "table3a": "Closure equations and counts for Tables 3.3–3.7, 1.1–1.2 and the preliminary release; rounding tolerance and grouped sector-row note",
    "table3b": "Ten-year deaths, annual-mean and Q4 employment, recomputed overall and worker rates, QLF means and deviations, 2021 Q4 exception",
    "table4a": "Ten-year fatal revisions, percentage changes, three-edition overlap and 129 Table 3.3 checks",
    "table4b": "Seven-year non-fatal revisions and percentage changes",
    "table4c": "Three-edition CSO Table 3.2 checks, 32 changed cells, failure breakdown, rounding tolerance rows and key cells",
    "external": "ESAW fatal/non-fatal series, 2024 values, 2022/2023/2021 values, ratios, Table 3.6 and preliminary press release",
    "narrative": "Key narrative numbers, percentages, denominators, roundings, new v0.2 qualifiers and base labels against panels",
    "references": "34 references, unique, DOI/URL and year present, Eurostat 2013 methodology and hsw_n2_03 added, 4 EJPH self-citations, all author keys cited",
    "figures": "Two captions and key tokens including latest split note, added HSA years, implied ESAW denominator and mixed bases; figure files present",
    "titlepage": "Journal, author, email, ORCID, affiliation, keywords, counts, abstract and body word counts, funding, competing interests",
    "strobe": "Hash, 34 items, 33 reported, 1 NA, anchors valid, 97.1%, v0.2 header",
    "supplementary": "S1.1 21 sources and ESAW methodology, S1.2 29 panels, S3.3 closure, S7.3 91 checks, S7.5 32 changed cells, repository URL, rounding note, S6.3 numerator note",
    "files": "All v0.1 and v0.2 stage 3 documents present",
    "gateB_v1": "P0-1, A1–A7 and B1–B17 implementation strings, qualifications and residual-phrase absence",
}
rows = []
for k, v in g.items():
    assert v["total"] == v["pass"] and v["total"] > 0, (k, v)
    rows.append(f"| {k} | {v['total']} | {v['pass']} | {desc.get(k, '')} |")

text = f"""# Numbers traceability (stage 3 v0.2): Ireland HSA workplace injury and fatality statistics measurement audit, 2016–2025

> Date: {datetime.now().strftime('%Y-%m-%d')}. Manuscript: `{MS.name}` ({len(MS.read_text(encoding='utf-8').splitlines())} lines, {MS.stat().st_size:,} bytes, SHA-256 `{sha(MS)}`). Title Page: `{TP.name}` (SHA-256 `{sha(TP)}`). STROBE: `{STROBE.name}` (SHA-256 `{sha(STROBE)}`). Supplementary: `{SUPP.name}` (SHA-256 `{sha(SUPP)}`). Reconciliation: `reconcile_ie_v02_numbers.py`, {d['total']} checks, {d['pass']} passed, {d['fail']} failed (`stage3_v02_numbers_reconciliation.json`). Sources: 21 frozen files, 41,110,204 bytes, SHA-256 in `stage1_ie_source_manifest.json`; stage 2 panels 29 CSV files, 1,148 rows, 68,116 bytes; stage 2 checks 200 passed and independent verify 90 passed. Gate B v1 P0-1, A1–A7 and B1–B17 implemented in v0.2; P0-2 (official EJPH Author Guidelines) remains an external access blocker.

## 一、By-group reconciliation summary

| Group | Checks | Passed | Content |
|---|---:|---:|---|
{chr(10).join(rows)}

## 二、Key number map

| Number in manuscript | Source / panel | Derived rule or check |
|---|---|---|
| 63 deaths 2025; 36 deaths 2024 | 2024–2025 review Table 3.3; `ie_fatal_sector_2016_2025.csv` | 19 NACE section counts sum to 63 and 36; ten-year total 457 |
| 56 workers + 7 non-workers (2025); 29 + 7 (2024) | 2024–2025 and 2023–2024 reviews Table 3.4; `ie_fatal_2025_by_sector_status.csv`, `ie_fatal_2024_by_sector_status.csv` | Worker components 30 + 25 + 1 = 56; 11 + 18 = 29 |
| 2.2 headline and 2.0 worker rate (2025); 1.3 and 1.1 (2024) | Table 3.4 printed rates | Recomputed 63/2,817,625×100,000 = 2.236; 56/2,817,625 = 1.987; 36/2,757,400 = 1.306; 29/2,757,400 = 1.052 |
| 11,086 non-fatal 2025; 10,437 revised 2024; 10,441 first-reported 2024 | 2024–2025 review Table 1.1 and 2023–2024 review Table 1.1; `ie_nonfatal_2025_by_sector.csv`, `ie_nonfatal_2024_by_sector.csv` | 19 section sums 11,086 and 10,441; +649 (+6.22%) vs revised, +645 (+6.18%) vs first-reported |
| 58 preliminary → 63 final; +5 (+8.62%) | 5 January 2026 press release and 2024–2025 review Table 3.3; `ie_prelim_vs_final_2025.csv` | Five sections +1; age 45–54 +2, 55–64 +1, 65+ +2; self-employed 23→25 |
| 2019 47→49; 2020 53→54; 2022 28→38; 2023 43→44 | Seven annual reviews; `ie_fatal_annual_revisions.csv` | +2 (4.26%), +1 (1.89%), +10 (35.71%), +1 (2.33%); 2023 change only Construction 10→11 |
| 2020 7,417→8,279; 2021 +92; 2022 +22; 2023 +17; 2024 −4 | Seven annual reviews; `ie_nonfatal_annual_revisions.csv` | +862 (11.62%), +92 (1.11%), +22 (0.24%), +17 (0.17%), −4 (−0.04%); 2020 base dual: 11.62% of 7,417 and 9.23% of 9,335 |
| 2,776,400 versus 2,757,400; 19,000 apart | CSO QLF47; `ie_cso_qlf47_quarterly_2021_2025.csv`, `ie_denominator_recheck_2016_2025.csv` | Q4 2024 = 2,776.4 thousand; annual mean 2,757.4 thousand; Q4 YoY 2.586% |
| 2,817,625 (2025 annual mean); 2,832,900 (2025 Q4) | CSO QLF47 | Quarterly sum / 4; 2025 worker rate 1.987 and total 2.236; 2025 denominator not printed or cited in review |
| 2025 Table 3.6 All Workers 2.2 versus worker rate 2.0 | 2024–2025 review Table 3.6 and Table 3.4; `ie_fatal_nationality_rates_2017_2025.csv` | 56 → 1.987, 63 → 2.236; 2025 only year All Workers equals headline rate; no numerators printed |
| 13 failed CSO checks (10 count, 3 rate); 78 passed of 91 | 2024–2025 review Table 3.2; `ie_cso_table32_internal_checks.csv`, `ie_cso_table32_checks_by_edition.csv` | 13 checks × 7 years = 91; old editions 8 failed each, identical failures |
| Rounding sensitivity: 3 within ±150, 7 outside | `ie_cso_table32_checks_by_edition.csv` | 100-person diffs: 2022 injury, 2022 illness, 2024 illness; 200-person diff: 2019 injury; six larger 1,000–45,700; 3 rate failures outside |
| 32 changed cells of 120; 2018–2022: 2/10/16/2/2 | `ie_cso_table32_edition_overlap.csv` | 20 measures × 6 overlapping years; 2023 zero; 1,264,000→126,400 |
| ESAW 22,029; CSO LFS 18,100; HSA 10,437 (2024) | Eurostat hsw_n2_01; CSO Table 3.2; HSA Table 1.1 | Ratios 2.11, 1.73 and 1.22; HSA 3.79 per 1,000; ESAW 8.04 per 1,000; ESAW implied denominator about 2.74 million (22,029/8.044) |
| ESAW fatal 49, 45, 41, 34, 41, 41, 34, 25, 40, 29 (2015–2024) | Eurostat hsw_n2_02; `ie_eurostat_fatal_2010_2024.csv` | 2024: 29 numerically equals HSA 29 worker deaths; 2022: 25 matches 25 workers; 2023: 40 vs 39 workers, added death status unpublished |
| 24 counties sum to 56 against 58 | 5 January 2026 press release; `ie_prelim_2025_county.csv` | 24 rows, no Total row, difference −2 |
| 21 frozen sources composition | `stage1_ie_source_manifest.json` | 7 annual reviews + 1 press release + 6 webpage snapshots + 1 CSO QLF47 + 3 Eurostat ESAW datasets + 1 ESAW methodology summary + 2 ESRI reports |

## 三、Corrections and adjudications carried into v0.2

- Maximum absolute deviation between published and recomputed headline rates is 0.049 (2016: recomputed 2.251 against published 2.3), after rounding to one decimal place; all ten published rates are reproduced at one-decimal precision (stage 2 files remain unchanged).
- The 2020 non-fatal revision of 862 is 11.62% of its own first-reported base of 7,417 and 9.23% of the prior year's first-reported level of 9,335; the 2024 revision of 4 is 0.04% of its own base of 10,441.
- CSO Table 3.2 exact-identity checks: 13 of 91 failed in the 2024–2025 edition (10 count identities, 3 rates); three 100-person count differences fall within a plus or minus 150 rounding tolerance if counts are rounded to the nearest 100, seven do not, and the checks are audit tests rather than proof of source error.
- Gate B v1 adjudication: P0-1 resolved in v0.2 via the public repository and Data Availability URL; P0-2 (official EJPH Author Guidelines not retrievable, HTTP 403) remains an external blocker recorded in PENDING.md; A1–A7 and B1–B17 implemented and checked in group gateB_v1; non-established claims were not adopted.

## 四、Reconciliation command

`python -X utf8 论文流水线/_src/round030_ireland/stage3/reconcile_ie_v02_numbers.py` → `TOTAL {d['total']} PASS {d['pass']} FAIL {d['fail']}`; outputs JSON in `_src/round030_ireland/stage3/stage3_v02_numbers_reconciliation_ie.json` and in the stage 3 directory as `stage3_v02_numbers_reconciliation.json`; manuscript metadata in `manuscript_ie_v02_build_meta.json`.
"""
OUT.write_text(text, encoding="utf-8")
print("traceability v0.2 written", len(text.splitlines()), "lines", OUT.stat().st_size, "bytes", sha(OUT))
