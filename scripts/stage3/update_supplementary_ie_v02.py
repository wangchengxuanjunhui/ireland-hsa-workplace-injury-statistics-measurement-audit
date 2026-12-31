# -*- coding: utf-8 -*-
"""Update Supplementary_Tables_S1_S7_IE.md for manuscript v0.2 (Gate B v1 P0-1, B4, B5, B15, B16)."""
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
SUPP = S3 / "Supplementary_Tables_S1_S7_IE.md"
BACKUP = HERE / "Supplementary_Tables_S1_S7_IE_v01_backup.md"
REPO_URL = ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/ireland-hsa-workplace-injury-statistics-measurement-audit")

if not BACKUP.exists():
    shutil.copy2(SUPP, BACKUP)
text = SUPP.read_text(encoding="utf-8")


def rep(code, old, new):
    global text
    n = text.count(old)
    assert n == 1, (code, n, old[:120])
    text = text.replace(old, new, 1)


rep(
    "header companion v0.2 and repository",
    "> Companion file to Manuscript_draft_v0.1_IE.md. Date: 31 December 2026. All values are taken as printed from the frozen public sources listed in Table S1; derived quantities use exact integers or Decimal arithmetic. Source files, panels and scripts are to be deposited in the public repository before submission.",
    "> Companion file to Manuscript_draft_v0.2_IE.md. Date: 31 December 2026. All values are taken as printed from the frozen public sources listed in Table S1; derived quantities use exact integers or Decimal arithmetic. Source files, panels and scripts are deposited in the public repository at " + REPO_URL + ".",
)

rep(
    "S1.1 ESAW methodology row",
    "| HSA_ESAW_findings.pdf | methodology_pdf | 1247528 | fa4aab7a0db42f6bf30364ddc9d9906ba5d00edabdcb2c7329eaa9f4cf883c47 | HSA European Statistics on Accidents at Work related PDF |",
    "| HSA_ESAW_findings.pdf | esaw_methodology_pdf | 1247528 | fa4aab7a0db42f6bf30364ddc9d9906ba5d00edabdcb2c7329eaa9f4cf883c47 | Eurostat ESAW summary methodology, 2013 edition (doi:10.2785/40882; fatal accident defined as death within one year of the accident; definitional background only, not used in numeric panels) |",
)

rep(
    "S1.1 note composition",
    "Note: All 21 sources were retrieved on 31 December 2026 and frozen. SHA-256 values were recomputed and matched in stage 2. The 2024–2025 annual review file is the 40-page final 2025 report (copyright 2026); the press release HTML carries the provisional release of 5 January 2026 (figures as of 2 January 2026). Webpage snapshots document the HSA statistics pages and are not used as numerical sources. Two ESRI reports were used for background and literature comparison.",
    "Note: All 21 sources (seven HSA annual reviews, one press release, six HSA webpage snapshots, one CSO QLF47 dataset, three Eurostat ESAW datasets, one Eurostat ESAW summary methodology and two ESRI research reports) were retrieved on 31 December 2026 and frozen. SHA-256 values were recomputed and matched in stage 2. The 2024–2025 annual review file is the 40-page final 2025 report (copyright 2026); the press release HTML carries the provisional release of 5 January 2026 (figures as of 2 January 2026). Webpage snapshots document the HSA statistics pages and are not used as numerical sources. The ESAW summary methodology (Eurostat, 2013) defines a fatal accident as death within one year of the accident and did not enter the numeric panels. Two ESRI reports were used for background and literature comparison.",
)

rep(
    "S6.2 note 2025 denominator and 2021 Q4",
    "Note: Rates per 100,000 workers. Annual-mean employment for 2016–2024 is from CSO Table 3.2 (2016–2017 from the 2022–2023 review; 2018–2024 from the 2024–2025 review); 2025 annual mean is from CSO QLF47. Q4 values are available for 2021–2025 from QLF47. Published worker rates are available for 2024 and 2025 only in the extracted Table 3.4 panels.",
    "Note: Rates per 100,000 workers. Annual-mean employment for 2016–2024 is from CSO Table 3.2 (2016–2017 from the 2022–2023 review; 2018–2024 from the 2024–2025 review); 2025 annual mean is from CSO QLF47 because the 2024–2025 review neither prints nor cites a 2025 employment denominator value and Table 3.2 does not list 2025 employment. Q4 values are available for 2021–2025 from QLF47; fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6). Published worker rates are available for 2024 and 2025 only in the extracted Table 3.4 panels.",
)

rep(
    "S6.3 note Table 3.6",
    "Note: In 2025 the All Workers value of 2.2 equals the headline rate of 2.2 and differs from the worker rate of 2.0. In 2017–2024 the All Workers values equal or lie below the headline rate; 2024 equals the worker rate of 1.1. Table 3.6 does not report numerators.",
    "Note: In 2025 the All Workers value of 2.2 equals the headline rate of 2.2 and differs from the worker rate of 2.0. In 2017–2024 the All Workers values equal or lie below the headline rate; 2024 equals the worker rate of 1.1. Table 3.6 does not report numerators, so the source of the 2.2 cell cannot be determined from public tables; the audit does not alter the HSA printed table.",
)

rep(
    "S7.4 rounding sensitivity note",
    "| 2024-2025 | 91 | 78 | 13 |\n\n### Table S7.5",
    "| 2024-2025 | 91 | 78 | 13 |\n\nNote: Count identities and rate checks are exact-identity audit checks on the printed table and do not prove source error. Under a rounding sensitivity for the 2024–2025 edition assuming counts are rounded to the nearest 100, three 100-person differences (2022 injury 43,100 against 43,000; 2022 illness 83,300 against 83,200; 2024 illness 69,900 against 70,000) are within a plus or minus 150 tolerance, whereas the 200-person difference for 2019 injury and the six larger count differences (1,000 to 45,700) are outside that tolerance; the three rate failures are also outside. The tolerance was not evaluated for the earlier editions.\n\n### Table S7.5",
)

SUPP.write_text(text, encoding="utf-8")
print("supplementary updated", len(text.splitlines()), "lines", SUPP.stat().st_size, "bytes")
