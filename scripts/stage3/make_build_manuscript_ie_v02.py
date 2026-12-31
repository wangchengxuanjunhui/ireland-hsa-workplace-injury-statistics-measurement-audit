# -*- coding: utf-8 -*-
"""Derive Manuscript_draft_v0.2_IE.md from v0.1, implementing Gate B v1 P0-1, A1-A7 and B1-B17.

Every replacement must match exactly once so that any drift fails loudly. The v0.1
manuscript is left untouched; v0.2 is written to the stage 3 directory and metadata
(word counts, hashes, change list) are written next to this script and in stage 3.
"""
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
OLD = S3 / "Manuscript_draft_v0.1_IE.md"
NEW = S3 / "Manuscript_draft_v0.2_IE.md"
TP_OLD = S3 / "Title_Page_EJPH_v0.1_IE.md"
TP_NEW = S3 / "Title_Page_EJPH_v0.2_IE.md"
REPO_URL = ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/ireland-hsa-workplace-injury-statistics-measurement-audit")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


text = OLD.read_text(encoding="utf-8")
changes = []


def rep(code, old, new):
    global text
    n = text.count(old)
    assert n == 1, (code, n, old[:120])
    text = text.replace(old, new, 1)
    changes.append({"code": code, "old_chars": len(old), "new_chars": len(new)})


# ---------------------------------------------------------------------------
# Abstract: A1 closure scope, A7 wording, B11, B17 county sum
# ---------------------------------------------------------------------------
ABS_OLD = (
    "Ireland's Health and Safety Authority (HSA) publishes annual workplace injury and fatality statistics and a preliminary fatality release each January. "
    "This audit examined the 2022–2023 to 2024–2025 annual reviews, the 5 January 2026 preliminary release, the Central Statistics Office injury and illness table and four earlier reviews, "
    "using 21 frozen public sources, 29 derived panels, 200 construction assertions and 90 independent checks. "
    "In 2025 the HSA reported 63 work-related deaths (56 workers and 7 non-workers) and a headline rate of 2.2 per 100,000 workers, against 36 deaths and 1.3 in 2024, and 11,086 non-fatal injuries reported; published tables closed at their stated totals. "
    "The preliminary release of 58 deaths was revised to 63. "
    "Cross-edition fatal revisions were 47 to 49 for 2019, 53 to 54 for 2020, 28 to 38 for 2022 and 43 to 44 for 2023. "
    "Two 2024 employment denominators, 2,776,400 (fourth quarter) and 2,757,400 (annual mean), differed by 19,000. "
    "The 2024–2025 CSO table had 13 internal inconsistencies and 32 changed cells. "
    "In 2024 three non-fatal sources reported 10,437, 18,100 and 22,029 incidents. "
    "Citations should state edition, release stage, reference period and source."
)
ABS_NEW = (
    "Ireland's Health and Safety Authority (HSA) publishes annual workplace injury and fatality statistics and a preliminary release each January. "
    "This audit examined the 2022–2023 to 2024–2025 reviews, the 5 January 2026 release, the Central Statistics Office injury and illness table and four earlier reviews, "
    "using 21 frozen sources, 29 derived panels, 200 construction assertions and 90 independent checks. "
    "In 2025 the HSA reported 63 deaths (56 workers and 7 non-workers), a headline rate of 2.2 per 100,000 workers and 11,086 non-fatal injuries, against 36 deaths and 1.3 in 2024; "
    "the final fatal and non-fatal tables closed at stated totals, while the preliminary county table summed to 56 of 58. "
    "The preliminary count of 58 deaths was revised to 63 in the final review. "
    "Cross-edition fatal revisions were 47 to 49 for 2019, 53 to 54 for 2020, 28 to 38 for 2022 and 43 to 44 for 2023. "
    "Two 2024 employment denominators, 2,776,400 (fourth quarter) and 2,757,400 (annual mean), differed by 19,000. "
    "The 2024–2025 CSO table failed 13 of 91 consistency checks (three within rounding tolerance) and changed 32 cells. "
    "In 2024 three non-fatal sources reported 10,437, 18,100 and 22,029. "
    "Citations should state edition, release stage, reference period and source."
)
rep("A1/A7/B11/B17 abstract", ABS_OLD, ABS_NEW)
assert len(ABS_NEW.split()) == 200, len(ABS_NEW.split())

# ---------------------------------------------------------------------------
# Introduction: A2 search-scoped novelty, A3 design, B14 transferability
# ---------------------------------------------------------------------------
rep(
    "A2 intro novelty",
    "These studies take published statistics as inputs or compare sources; none audits the HSA annual review for closure, cross-edition revisions, preliminary-to-final changes, denominator reference periods or the three non-fatal counts.",
    "These studies take published statistics as inputs or compare sources. In the databases searched (OpenAlex, Crossref, PubMed, Europe PMC and arXiv), no prior audit of the HSA annual review for closure, cross-edition revisions, preliminary-to-final changes, denominator reference periods or the three non-fatal counts was identified; CNKI, Scopus, Web of Science and Embase were not searched and Semantic Scholar was rate-limited (see Limitations).",
)

rep(
    "A3/B14 contributions",
    "The audit has four contributions. First, it checks closure across the fatal tables, the non-fatal tables and the preliminary release at the cell level. Second, it quantifies every fatal and non-fatal revision across seven editions and the preliminary-to-final change for 2025. Third, it identifies two employment denominators for 2024 with different reference periods, reconstructs the 2016–2025 rates and separates headline and worker rates. Fourth, it documents internal inconsistencies and cross-edition rewrites in the CSO table and places three non-fatal counts beside Eurostat ESAW. In brief, the 2025 final tables close at 63 deaths (56 workers and 7 non-workers) and 11,086 non-fatal injuries; the preliminary 58 deaths were revised to 63; fatal counts for 2019, 2022 and 2023 changed across editions without a revision footnote; the 2024 worker rate of 1.1 is reproduced only by the annual mean of 2,757,400; and the 2024 non-fatal counts span 10,437 to 22,029. The procedure uses only public aggregate documents and can be repeated on future editions; the results do not estimate true incidence, causal effects or burden.",
    "The audit has four contributions. First, it checks closure across the final HSA fatal and non-fatal tables and the preliminary release at the cell level and reports the exceptions found. Second, it quantifies first-reported-to-latest fatal and non-fatal revisions across seven editions, full-table overlap comparisons for three editions and the preliminary-to-final change for 2025. Third, it identifies two employment denominators for 2024 with different reference periods, reconstructs the 2016–2025 rates and separates headline and worker rates. Fourth, it documents 13 failed internal consistency checks and cross-edition rewrites in the CSO table and places three non-fatal counts beside Eurostat ESAW. In brief, the final 2025 tables close at 63 deaths (56 workers and 7 non-workers) and 11,086 non-fatal injuries; the preliminary count of 58 deaths was revised to 63 in the final review; fatal counts changed across editions for 2019, 2020, 2022 and 2023, with no revision footnote located for 2019, 2022 or 2023; the 2024 worker rate of 1.1 is reproduced only by the annual mean of 2,757,400; and the 2024 non-fatal counts span 10,437 to 22,029. The procedure uses only public aggregate documents and can be repeated on future editions; the audit framework is transferable to other national systems that publish counts, rates and edition archives, while the findings are specific to Ireland and do not generalise without same-definition data. The results do not estimate true incidence, causal effects or burden.",
)

# ---------------------------------------------------------------------------
# Methods: B5 21st source and hsw_n2_03; B4 definitions; A3 intermediate check;
# A7 rounding sensitivity; P0-1 repository citation
# ---------------------------------------------------------------------------
rep(
    "B5 methods source composition",
    "The preliminary fatality press release of 5 January 2026, labelled provisional figures as of 2 January 2026, was captured as an HTML file (Health and Safety Authority, 2026b). Six HSA webpage snapshots documented the publication pages. Quarterly employment data for 2021 to 2026 were taken from the CSO QLF47 JSON-stat dataset (Central Statistics Office, 2026), and fatal and non-fatal accident series for 2010–2024 were taken from Eurostat ESAW datasets hsw_n2_01, hsw_n2_02 and hsw_n2_03 (Eurostat, 2026). Two ESRI research reports provided background (Kenny et al., 2018; Russell et al., 2015) and did not enter the numerical panels. In total, 21 source files (41,110,204 bytes) were frozen on 31 December 2026 with SHA-256 checksums and listed in Supplementary Table S1. Analysis read only the frozen copies; no source was re-fetched for the numerical results.",
    "The preliminary fatality press release of 5 January 2026, labelled provisional figures as of 2 January 2026, was captured as an HTML file (Health and Safety Authority, 2026b). Six HSA webpage snapshots documented the publication pages. Quarterly employment data for 2021 to 2026 were taken from the CSO QLF47 JSON-stat dataset (Central Statistics Office, 2026), and fatal and non-fatal accident series for 2010–2024 were taken from Eurostat ESAW datasets hsw_n2_01, hsw_n2_02 and hsw_n2_03 (Eurostat, 2026). The frozen ESAW summary methodology, 2013 edition, provided definitional background on fatal accidents as deaths within one year of the accident and did not enter the numerical panels (Eurostat, 2013). Two ESRI research reports provided background (Kenny et al., 2018; Russell et al., 2015) and did not enter the numerical panels. In total, 21 source files (41,110,204 bytes) were frozen on 31 December 2026 with SHA-256 checksums and listed in Supplementary Table S1: seven annual reviews, one press release, six webpage snapshots, one CSO QLF47 dataset, three Eurostat ESAW datasets, one ESAW methodology summary and two ESRI reports. Analysis read only the frozen copies; no source was re-fetched for the numerical results.",
)

rep(
    "B4 methods definitions",
    "The frozen Eurostat and CSO JSON-stat metadata did not state reference periods or fatality-recognition definitions; these are reported as not verified.",
    "The frozen Eurostat and CSO JSON-stat metadata did not state reference periods or fatality-recognition definitions. The frozen ESAW methodology summary defines a fatal accident as death within one year of the accident; whether the HSA applies the same recognition window is not explicitly stated in the reviewed reviews, so alignment remains unverified.",
)

rep(
    "A3/A7 methods checks",
    "Cross-edition comparison paired first-reported and latest values for the 2016–2025 fatal series and the 2019–2025 non-fatal series, compared the overlapping years of three editions of Table 3.3 and compared 20 measures across nine years of CSO Table 3.2. Denominator reproduction compared printed rates with counts divided by annual-mean and fourth-quarter employment, rounded to one decimal, and compared employment from CSO QLF47 with Table 3.2. Internal checks of CSO Table 3.2 applied five count identities and eight rate recomputations (tolerance 0.05 per 1,000) to each year (13 checks per year, 91 per edition).",
    "Cross-edition comparison paired first-reported and latest values for the 2016–2025 fatal series and the 2019–2025 non-fatal series and compared the overlapping years of three editions of Table 3.3; intermediate editions were not traced cell by cell. Across nine years of CSO Table 3.2, 20 measures were compared. Denominator reproduction compared printed rates with counts divided by annual-mean and fourth-quarter employment, rounded to one decimal, and compared employment from CSO QLF47 with Table 3.2. Internal checks of CSO Table 3.2 applied five count identities and eight rate recomputations (tolerance 0.05 per 1,000) to each year (13 checks per year, 91 per edition). These are exact-identity audit checks on the printed table and are not proof of source error; a rounding sensitivity applied a plus or minus 150 tolerance to count differences under the assumption that printed counts are rounded to the nearest 100.",
)

rep(
    "P0-1 methods repo citation",
    "Analyses used Python 3.14 with PyMuPDF, BeautifulSoup, lxml, the standard library and matplotlib for figures; no random seeds were required.",
    "Analyses used Python 3.14 with PyMuPDF, BeautifulSoup, lxml, the standard library and matplotlib for figures; no random seeds were required. The frozen source manifest, 29 derived panels, construction and verification scripts with assertion logs, figure source files, verification outputs and Supplementary Tables S1–S7 are deposited in the public repository at " + REPO_URL + ".",
)

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
rep(
    "A4 results fatal revisions",
    "Across the seven editions, the fatal series for 2016–2025 showed revisions in five years (Table 4A; Figure 1B).",
    "Across the seven editions, the fatal series for 2016–2025 showed four cross-edition revisions (2019, 2020, 2022 and 2023) plus the preliminary-to-final change for 2025 (Table 4A; Figure 1B).",
)

rep(
    "A5/B3 results non-fatal",
    "The non-fatal series for 2019–2025 showed revisions in every year with a following edition (Table 4B). The 2019 value of 9,335 appeared only in the 2018–2019 review. For 2020, 7,417 became 8,279 (+862; 11.62%); for 2021, 8,279 became 8,371 (+92; 1.11%); for 2022, 9,070 became 9,092 (+22; 0.24%); and for 2023, 10,096 became 10,113 (+17; 0.17%), each with a late-reporting footnote. For 2024, 10,441 became 10,437 (−4; −0.04%), with a re-classification footnote; the 2025 value of 11,086 was a first report. The 2020 revision of 862 was about 9.23% of the 2019 first report, whereas the 2024 revision of 4 was about 0.04% of 10,441.",
    "The non-fatal series showed revisions in every year re-reported in a later edition (2020–2024; Table 4B); the 2019 value of 9,335 was reported once and not re-reported, and the 2025 value of 11,086 is a first report. For 2020, 7,417 became 8,279 (+862; 11.62%); for 2021, 8,279 became 8,371 (+92; 1.11%); for 2022, 9,070 became 9,092 (+22; 0.24%); and for 2023, 10,096 became 10,113 (+17; 0.17%), each with a late-reporting footnote. For 2024, 10,441 became 10,437 (−4; −0.04%), with a re-classification footnote. The 2020 revision of 862 was 11.62% of its own first-reported base of 7,417 and 9.23% of the prior year's first-reported level of 9,335, whereas the 2024 revision of 4 was 0.04% of its own base of 10,441; same-base revision percentages are in Table 4B.",
)

rep(
    "B13/B16 results denominator",
    "Table 3.2 does not list 2025 employment, so the 2025 denominator comes from QLF47. Across 2016–2025, all ten published headline rates were reproduced from total deaths and annual-mean employment (maximum deviation 0.049 in 2016 (2.251 against 2.3)); the first-reported 43 deaths for 2023 also give 1.602, rounding to 1.6. Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
    "The 2024–2025 review neither prints nor cites a 2025 employment denominator value, and Table 3.2 does not list 2025 employment, so the 2025 denominator is reconstructed from the QLF47 annual mean and is treated as a reproducibility boundary. Across 2016–2025, all ten published headline rates were reproduced from total deaths and annual-mean employment after rounding to one decimal place (maximum deviation 0.049 in 2016 (2.251 against 2.3)); the first-reported 43 deaths for 2023 also give 1.602, rounding to 1.6. Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
)

rep(
    "B15 results table 3.6",
    "The 2025 Irish and non-Irish worker rates were 2.5 and 1.2; the table does not report numerators. This audit treats 2.0 as the worker measure and reports the Table 3.6 All Workers cell as a printed discrepancy.",
    "The 2025 Irish and non-Irish worker rates were 2.5 and 1.2; the table does not report numerators, so the source of the 2.2 All Workers cell cannot be determined from the public tables. This audit treats 2.0 as the worker measure, reports the Table 3.6 All Workers cell as a printed discrepancy and does not alter the HSA printed table.",
)

rep(
    "A7 results rounding sensitivity",
    "The 2022–2023 and 2023–2024 editions each failed 8 of 91 checks with identical failures and did not differ in any of their 120 overlapping cells.",
    "Under a rounding sensitivity assuming counts are rounded to the nearest 100, three 100-person differences (2022 injury 43,100 against 43,000; 2022 illness 83,300 against 83,200; 2024 illness 69,900 against 70,000) are within a plus or minus 150 tolerance; the 200-person difference for 2019 injury and the six larger count differences (1,000 to 45,700) are outside that tolerance, as are the three rate failures. The exact-identity checks are audit tests on the printed table and do not establish source error. The 2022–2023 and 2023–2024 editions each failed 8 of 91 checks with identical failures and did not differ in any of their 120 overlapping cells.",
)

rep(
    "B1/B4 results ESAW",
    "The 2024 count of 29 equals the 29 HSA worker deaths and is below the 36 total deaths; the rate of 1.06 is close to the HSA worker rate of 1.1 and below the headline rate of 1.3. For 2022 the ESAW count of 25 matches the 25 HSA workers among the 28 deaths first reported. For 2023 the ESAW count of 40 exceeded the 39 workers among 43 deaths reported in the 2023–2024 edition by 1, in the same direction as the one construction death added in 2024–2025; the revised worker split is not published. For 2021 the ESAW count of 34 was below the HSA total of 38.",
    "The 2024 count of 29 numerically equals the 29 HSA worker deaths and is below the 36 total deaths; the rate of 1.06 is numerically close to the HSA worker rate of 1.1 and below the headline rate of 1.3. For 2022 the ESAW count of 25 numerically matches the 25 HSA workers among the 28 deaths first reported. For 2023 the ESAW count of 40 numerically exceeded the 39 workers among 43 deaths reported in the 2023–2024 edition by 1; the worker or non-worker status of the construction death added in 2024–2025 is not published, so the direction of the change cannot be verified, and the revised worker split is not published. For 2021 the ESAW count of 34 was below the HSA total of 38. The frozen ESAW and CSO metadata did not state reference periods or fatality-recognition definitions, so these comparisons are numerical only.",
)

rep(
    "B8 results implied ESAW denominator",
    "ESAW non-fatal counts from 2015 to 2024 were 16,681, 14,088, 22,125, 18,090, 13,252, 12,073, 16,505, 20,404, 21,960 and 22,029, with a 2024 rate of 804.4 per 100,000 (8.04 per 1,000).",
    "ESAW non-fatal counts from 2015 to 2024 were 16,681, 14,088, 22,125, 18,090, 13,252, 12,073, 16,505, 20,404, 21,960 and 22,029, with a 2024 rate of 804.4 per 100,000 (8.04 per 1,000). The 2024 rate implies a denominator of about 2.74 million (22,029/8.044 per 1,000).",
)

# ---------------------------------------------------------------------------
# Discussion: A1, A6, A7, B12, B13, B14, B1/A4 consistency
# ---------------------------------------------------------------------------
rep(
    "A1/A6/A7/B13 discussion principal",
    "Across 2016–2025, all ten published headline rates were reproduced from total deaths and annual-mean employment, and the 2025 denominator was reconstructed from CSO QLF47 (RQ4). Four findings qualify use of the numbers: the 2025 total was revised from 58 to 63 after the preliminary release, and fatal counts for 2019, 2022 and 2023 changed across editions (RQ3); the 2024 worker rate of 1.1 is reproduced only by the annual mean of 2,757,400 (RQ4); the 2024–2025 CSO Table 3.2 failed 13 internal checks and changed 32 cells (RQ5); and Eurostat ESAW fatal counts correspond to HSA worker deaths in 2022 and 2024, while three 2024 non-fatal counts range from 10,437 to 22,029 (RQ6). The published product closes on its own tables; interpretation changes with edition, release stage, denominator reference period and source.",
    "Across 2016–2025, all ten published headline rates were reproduced from total deaths and annual-mean employment after rounding to one decimal place (maximum deviation 0.049 in 2016), while fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6), and the 2025 denominator was reconstructed from CSO QLF47 (RQ4). Four findings qualify use of the numbers: the 2025 total was revised from 58 to 63 after the preliminary release, and fatal counts for 2019, 2020, 2022 and 2023 changed across editions (RQ3); the 2024 worker rate of 1.1 is reproduced only by the annual mean of 2,757,400 (RQ4); the 2024–2025 CSO Table 3.2 failed 13 of 91 internal consistency checks and changed 32 cells (RQ5); and Eurostat ESAW fatal counts correspond to HSA worker deaths in 2022 and 2024, while three 2024 non-fatal counts range from 10,437 to 22,029 (RQ6). The final HSA fatal and non-fatal tables close on their own totals; the preliminary county table summed to 56 of 58 deaths, and the CSO checks are exact-identity audit tests rather than proof of source error; interpretation changes with edition, release stage, denominator reference period and source.",
)

rep(
    "A7 discussion comparison",
    "the 13 internal failures and 32 changed cells in the 2024–2025 CSO Table 3.2 give a concrete instance in the official table without addressing clinical surveillance.",
    "the 13 of 91 failed internal consistency checks and 32 changed cells in the 2024–2025 CSO Table 3.2 give a concrete instance in the official table without addressing clinical surveillance.",
)

rep(
    "B12 discussion rate wording",
    "the 2024 HSA worker rate of 1.1 versus 1.0 under the annual mean and fourth quarter illustrates that sensitivity within one country.",
    "the 2024 HSA worker rate of 1.1 under the annual mean versus 1.0 under the fourth quarter illustrates that sensitivity within one country.",
)

rep(
    "A6/B13 discussion implications",
    "For 2025, the preliminary release gave 58 deaths and a rate of 2.1, while the final review gave 63 deaths and 2.2; first-reported fatal counts of 47 and 28 for 2019 and 2022 became 49 and 38, and 43 for 2023 became 44.",
    "For 2025, the preliminary release gave 58 deaths and a rate of 2.1, while the final review gave 63 deaths and 2.2; first-reported fatal counts of 47, 53 and 28 for 2019, 2020 and 2022 became 49, 54 and 38, and 43 for 2023 became 44.",
)

rep(
    "B13/B16 discussion implications denominator",
    "The 2025 denominator of 2,817,625 is the QLF47 annual mean and is not printed in Table 3.2.",
    "The 2024–2025 review neither prints nor cites a 2025 employment denominator value; the 2025 denominator of 2,817,625 is the QLF47 annual mean and is not printed in Table 3.2. Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
)

# ---------------------------------------------------------------------------
# Limitations: A7, B5, B15, B16, B14, A4/A5 wording
# ---------------------------------------------------------------------------
rep(
    "A7/B15/B16/B1 limitations",
    "The fatal revisions for 2019, 2022 and 2023 have no revision footnote in the reviewed editions, and the worker and non-worker split of the 10 deaths added to 2022 is not published. The 13 internal failures, the 32 changed cells and the removal of the 2017 row in CSO Table 3.2 are not explained in the reviews, and the audit reports them as printed without attributing causes. The 2025 employment denominator comes from CSO QLF47 rather than Table 3.2, and the 2025 Table 3.6 All Workers value of 2.2 differs from the worker rate of 2.0 without a published explanation. The Eurostat ESAW and CSO JSON-stat metadata did not state reference periods or fatality-recognition definitions, so those definitions were not verified.",
    "The fatal revisions for 2019, 2022 and 2023 have no revision footnote in the reviewed editions, the worker and non-worker split of the 10 deaths added to 2022 is not published, and the worker or non-worker status of the construction death added to 2023 is not published. The 13 of 91 failed internal consistency checks (three count differences within a plus or minus 150 rounding tolerance if counts are rounded to the nearest 100), the 32 changed cells and the removal of the 2017 row in CSO Table 3.2 are not explained in the reviews; the 2024–2025 edition of Table 3.2 covers 2018–2024 and therefore omits 2017, and the audit reports the results as printed without attributing causes. No HSA or CSO staff were contacted for explanation. The 2024–2025 review neither prints nor cites a 2025 employment denominator value, so the 2025 denominator is reconstructed from CSO QLF47 rather than Table 3.2 and is treated as a reproducibility boundary, and the 2025 Table 3.6 All Workers value of 2.2 differs from the worker rate of 2.0 without a published explanation. The Eurostat ESAW and CSO JSON-stat metadata did not state reference periods or fatality-recognition definitions; the frozen ESAW methodology defines a fatal accident as death within one year of the accident, whereas the reviewed HSA reviews do not state the recognition window, so those definitions were not verified.",
)

rep(
    "B14 limitations generalisability",
    "All results are descriptive measurements of published statistics and do not estimate true incidence, causal effects or burden.",
    "The audit framework is transferable to other national systems that publish counts, rates and edition archives; the findings are specific to Ireland and do not generalise without same-definition data. All results are descriptive measurements of published statistics and do not estimate true incidence, causal effects or burden.",
)

rep(
    "B14 future directions",
    "Third, the audit procedure can be applied to future HSA reviews and to other national injury statistics that publish counts, rates and edition archives, allowing comparison of reproducibility practices.",
    "Third, the audit procedure can be applied to future HSA reviews and to other national injury statistics that publish counts, rates and edition archives, allowing comparison of reproducibility practices; the framework is transferable, while the findings are specific to Ireland and require same-definition data for comparison.",
)

# ---------------------------------------------------------------------------
# Conclusions: A1, A6, A7, B2
# ---------------------------------------------------------------------------
rep(
    "A1/A6/A7/B2 conclusions",
    "Ireland's official work-related injury and fatality statistics for 2024–2025 closed at the published totals: 63 deaths in 2025 (56 workers and 7 non-workers), a headline rate of 2.2 and a worker rate of 2.0 per 100,000 workers, and 11,086 non-fatal injuries reported, with 2016–2025 headline rates reproduced from annual-mean employment. Responsible use depends on four boundaries identified in this audit: the preliminary 58 deaths were revised to 63 in the final review; fatal counts for 2019 and 2022 were revised from 47 to 49 and from 28 to 38 across editions; the 2024 denominators of 2,776,400 (fourth quarter) and 2,757,400 (annual mean) produce worker rates of 1.0 and 1.1; and 2024 non-fatal counts ranged from 10,437 (HSA) to 18,100 (CSO) and 22,029 (Eurostat). The 2024–2025 CSO table contained 13 internal inconsistencies and 32 changed cells. Citation should name the edition, release stage, denominator reference period and source.",
    "Ireland's final HSA work-related injury and fatality tables for 2024–2025 closed at the published totals: 63 deaths in 2025 (56 workers and 7 non-workers), a headline rate of 2.2 and a worker rate of 2.0 per 100,000 workers, and 11,086 non-fatal injuries reported, with 2016–2025 headline rates reproduced from annual-mean employment after rounding to one decimal place. Two exceptions were recorded: the preliminary county table summed to 56 of 58 deaths, and the 2024–2025 CSO table failed 13 of 91 internal consistency checks (three within a rounding tolerance) and changed 32 cells. Attention to at least four boundaries identified in this audit is required for responsible use: the preliminary count of 58 deaths was revised to 63 in the final review; fatal counts were revised across editions for 2019 (47 to 49), 2020 (53 to 54), 2022 (28 to 38) and 2023 (43 to 44); the 2024 denominators of 2,776,400 (fourth quarter) and 2,757,400 (annual mean) produce worker rates of 1.0 and 1.1; and 2024 non-fatal counts ranged from 10,437 (HSA) to 18,100 (CSO) and 22,029 (Eurostat). Citation should name the edition, release stage, denominator reference period and source.",
)

# ---------------------------------------------------------------------------
# B10 AI disclosure, P0-1 data availability
# ---------------------------------------------------------------------------
rep(
    "B10 AI disclosure",
    "Generative artificial intelligence tools (DeepSeek models accessed through an automated research workflow) were used to assist with literature searching, drafting analysis code and drafting text. All numerical results were computed and verified against the frozen source documents by reproducible scripts. The author is responsible for the content and integrity of the manuscript.",
    "Generative artificial intelligence tools were used to assist with literature searching, drafting analysis code, drafting text and internal adversarial review. DeepSeek models (deepseek-v4-pro and deepseek-flash through an automated research workflow) assisted with drafting and review; five independent model reviews in the internal audit (DeepSeek deepseek-v4-pro, Zhipu GLM-5.3, ByteDance Seed-OSS-36B-Instruct, inclusionAI Ling-flash-2.0 and Alibaba Qwen3.6-35B-A3B, the last four accessed through SiliconFlow) reviewed an earlier version and did not enter the manuscript. All numerical results were computed and verified against the frozen source documents by deterministic reproducible scripts; generative AI did not perform numerical computation or verification. The author is responsible for the content and integrity of the manuscript.",
)

rep(
    "P0-1 data availability",
    "All source documents are publicly available from the Health and Safety Authority, the Central Statistics Office and Eurostat at the web addresses cited in the references. The derived CSV panels, data dictionary, verification outputs, figures and supplementary tables are available from the corresponding author on reasonable request; no individual-level or restricted data were used.",
    "All source documents are publicly available from the Health and Safety Authority, the Central Statistics Office and Eurostat at the web addresses cited in the references. The frozen source manifest, 29 derived CSV panels, data dictionary, construction and verification scripts with assertion logs, figure source data, verification outputs and Supplementary Tables S1–S7 are openly available in a public repository at " + REPO_URL + ". The Supplementary Material contains Tables S1–S7. No individual-level or restricted data were used.",
)

# ---------------------------------------------------------------------------
# References: B5 Eurostat 2013 methodology and hsw_n2_03
# ---------------------------------------------------------------------------
rep(
    "B5 eurostat references",
    "Eurostat. (2026). Accidents at work statistics: Number of accidents at work by economic activity, severity and sex (hsw_n2_01) and fatal accidents at work by economic activity (hsw_n2_02) [Data sets]. https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_01/default/table",
    "Eurostat. (2013). European statistics on accidents at work (ESAW): Summary methodology, 2013 edition. Publications Office of the European Union. https://doi.org/10.2785/40882\n\nEurostat. (2026). Accidents at work statistics: Number of accidents at work by economic activity, severity and sex (hsw_n2_01), fatal accidents at work by economic activity (hsw_n2_02) and non-fatal accidents at work by economic activity and age (hsw_n2_03) [Data sets]. https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_01/default/table; https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_02/default/table; https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_03/default/table",
)

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------
rep(
    "A7 table 3A row",
    "| CSO Table 3.2, 2024–2025 edition | 91 checks | 78 passed; 13 failed | 13 failures (10 count identities, 3 rates) |",
    "| CSO Table 3.2, 2024–2025 edition | 91 checks | 78 passed; 13 failed | 13 failed checks (10 count identities: 3 within plus or minus 150 rounding tolerance, 7 outside; 3 rates) |",
)
rep(
    "A7/B7 table 3A note",
    "Note: Closure was tested with exact integer equality. The CSO Table 3.2 row reports internal checks of the source table (2018–2024, 13 checks per year) and 13 failed checks are reported in the Results and Supplementary Table S7. Table 3.3 closure checks cover 43 checks per edition in each of the three editions (129 in total).",
    "Note: Closure was tested with exact integer equality. The CSO Table 3.2 row reports exact-identity internal checks of the source table (2018–2024, 13 checks per year); 13 failed checks are reported in the Results and Supplementary Table S7, and three 100-person count differences fall within a plus or minus 150 rounding tolerance if counts are rounded to the nearest 100. These checks are audit tests on the printed table and do not prove source error. Table 3.3 closure checks cover 43 checks per edition in each of the three editions (129 in total). Table 3.4 prints 10 sector rows in 2025 and 7 in 2024 because some NACE sections are grouped in that table; all printed rows and the total closed.",
)
rep(
    "B13 table 3B note",
    "Recomputed rates are counts divided by employment multiplied by 100,000 and shown to three decimals. n.a. = not available in the extracted table for that year.",
    "Recomputed rates are counts divided by employment multiplied by 100,000 and shown to three decimals. n.a. = not available in the extracted table for that year. Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
)
rep(
    "A4 table 4A note",
    "Note: First-reported values are from the annual review text or appendix table of the edition named, and latest values are from the 2024–2025 review Table 3.3 (Health and Safety Authority, 2026a) or the 5 January 2026 press release (Health and Safety Authority, 2026b). Revision is latest minus first reported; revision percentage uses the first-reported value as base. n.a. = not applicable where no earlier value was reported. Full details in Supplementary Table S4.",
    "Note: First-reported values are from the annual review text or appendix table of the edition named, and latest values are from the 2024–2025 review Table 3.3 (Health and Safety Authority, 2026a) or the 5 January 2026 press release (Health and Safety Authority, 2026b). The 2019, 2020, 2022 and 2023 rows are cross-edition revisions; the 2025 row is the preliminary-to-final change rather than a cross-edition revision. Revision is latest minus first reported; revision percentage uses the first-reported value as base. n.a. = not applicable where no earlier value was reported. Full details in Supplementary Table S4.",
)
rep(
    "A7 table 4C rows",
    "| Failed rate checks | 1 | 1 | 3 |\n| Changed cells vs previous edition | n.a. | 0 of 120 | 32 of 120 |",
    "| Failed rate checks | 1 | 1 | 3 |\n| Count failures within 150 rounding tolerance | n.a. | n.a. | 3 |\n| Count failures outside rounding tolerance | n.a. | n.a. | 7 |\n| Changed cells vs previous edition | n.a. | 0 of 120 | 32 of 120 |",
)
rep(
    "A7 table 4C note",
    "Note: Count identities are five checks per year (components sum to total; total injury or illness equals injury plus illness); rate checks recompute printed rates from counts and employment with a tolerance of 0.05 per 1,000. Changed cells compare 20 measures across the overlapping years of each edition with the previous edition. The 2024–2025 edition failed 13 of 91 checks (10 count identities, 3 rate checks); the 2022–2023 and 2023–2024 editions failed the same 8 checks. Full cell-level results are in Supplementary Table S7.",
    "Note: Count identities are five checks per year (components sum to total; total injury or illness equals injury plus illness); rate checks recompute printed rates from counts and employment with a tolerance of 0.05 per 1,000. Changed cells compare 20 measures across the overlapping years of each edition with the previous edition. The 2024–2025 edition failed 13 of 91 checks (10 count identities, 3 rate checks); the 2022–2023 and 2023–2024 editions failed the same 8 checks. Count failures are exact-identity tests on the printed table and do not prove source error. Under a rounding sensitivity for the 2024–2025 edition assuming counts are rounded to the nearest 100, three 100-person differences fall within a plus or minus 150 tolerance and the remaining seven count differences do not; the tolerance was not evaluated for the earlier editions. Full cell-level results are in Supplementary Table S7.",
)

# ---------------------------------------------------------------------------
# Figure captions
# ---------------------------------------------------------------------------
rep(
    "B6 figure 1 caption",
    "Bars for 2024 and 2025 are stacked into workers and non-workers using Table 3.4; the worker and non-worker split is not published for 2016–2023 in the reviewed editions.",
    "Bars for 2024 and 2025 are stacked into workers and non-workers using Table 3.4; the latest worker and non-worker split is not published for 2016–2023 in the reviewed editions, although the 2022 first report published 25 workers and 3 non-workers and the 2023–2024 edition reported 39 workers among 43 deaths.",
)
rep(
    "B6 figure 1 data citations",
    "Data are from Health and Safety Authority (2024, 2025, 2026a, 2026b).",
    "Data are from Health and Safety Authority (2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b).",
)
rep(
    "B8 figure 2 caption",
    "labels give counts, rate per 1,000 in employment (HSA rate calculated using the 2024 annual-mean employment of 2,757,400; CSO and ESAW rates as published) and the ratio to the HSA count. Data are from Health and Safety Authority (2026a), Central Statistics Office (2026) and Eurostat (2026).",
    "labels give counts, rate per 1,000 in employment (HSA rate calculated using the 2024 annual-mean employment of 2,757,400; CSO and ESAW rates as published) and the ratio to the HSA count. The ESAW rate of 8.04 per 1,000 implies a denominator of about 2.74 million (22,029/8.044), so the three rates use mixed bases. Data are from Health and Safety Authority (2026a), Central Statistics Office (2026) and Eurostat (2026).",
)

NEW.write_text(text, encoding="utf-8")
lines = text.splitlines()
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
kw_line = next(l for l in lines if l.startswith("**Keywords:**"))
kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(";") if k.strip()]
body_block = text.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
body_noh = " ".join(l for l in body_block.splitlines() if not l.startswith("#"))
body_words = len(body_noh.split())
ref_block = text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0]
refs = [r.strip() for r in ref_block.strip().split("\n\n") if r.strip()]

# Title Page v0.2
tp = TP_OLD.read_text(encoding="utf-8")
old_w = "**Word count (body, INTRODUCTION through CONCLUSIONS):** 5319"
new_w = f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}"
assert tp.count(old_w) == 1
tp = tp.replace(old_w, new_w)
old_a = "**Abstract word count:** 185"
new_a = f"**Abstract word count:** {len(abstract.split())}"
assert tp.count(old_a) == 1
tp = tp.replace(old_a, new_a)
TP_NEW.write_text(tp, encoding="utf-8")

meta = {
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "source_v01": {"file": OLD.name, "lines": len(OLD.read_text(encoding="utf-8").splitlines()), "bytes": OLD.stat().st_size, "sha256": sha(OLD)},
    "manuscript": NEW.name,
    "manuscript_lines": len(lines),
    "manuscript_bytes": NEW.stat().st_size,
    "manuscript_sha256": sha(NEW),
    "title_page": TP_NEW.name,
    "title_page_sha256": sha(TP_NEW),
    "abstract_words": len(abstract.split()),
    "body_words_intro_to_conclusion": body_words,
    "keywords": kw,
    "references": len(refs),
    "repo_url": REPO_URL,
    "changes": changes,
    "gateB_v1_codes_implemented": [
        "P0-1", "A1", "A2", "A3", "A4", "A5", "A6", "A7",
        "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10",
        "B11", "B12", "B13", "B14", "B15", "B16", "B17",
    ],
    "note": "B9 (STROBE re-anchor) and B17 (abstract county clause) are handled in companion files; P0-2 (EJPH Author Guidelines) remains an external blocker.",
}
(HERE / "manuscript_ie_v02_build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "manuscript_ie_v02_build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("manuscript v0.2 lines", len(lines), "bytes", NEW.stat().st_size, "sha256", meta["manuscript_sha256"])
print("abstract words", len(abstract.split()), "body words", body_words, "refs", len(refs), "changes", len(changes))
