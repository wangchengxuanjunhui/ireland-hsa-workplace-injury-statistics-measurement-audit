# -*- coding: utf-8 -*-
"""Build STROBE_checklist_en_v2_IE.md re-anchored to Manuscript_draft_v0.2_IE.md."""
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
MS = S3 / "Manuscript_draft_v0.2_IE.md"
OLD = S3 / "STROBE_checklist_en_v1_IE.md"
NEW = S3 / "STROBE_checklist_en_v2_IE.md"
REPO_URL = ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/ireland-hsa-workplace-injury-statistics-measurement-audit")

text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
aw = len(abstract.split())
assert aw == 200 and len(lines) == 403

st = OLD.read_text(encoding="utf-8")


def rep(code, old, new):
    global st
    n = st.count(old)
    assert n == 1, (code, n, old[:100])
    st = st.replace(old, new, 1)


rep(
    "header",
    "> Manuscript: Manuscript_draft_v0.1_IE.md (399 lines, SHA-256 1501bda02d8143b06706d87e264de37e219907492a1606a57a64cedab376a518). Line numbers refer to that file. Date: 31 December 2026.",
    f"> Manuscript: Manuscript_draft_v0.2_IE.md ({len(lines)} lines, SHA-256 {sha(MS)}). Line numbers refer to that file. Date: 31 December 2026.",
)
rep(
    "1b note",
    "| 1b | Informative and balanced abstract | Reported | 5 | Unstructured single-paragraph abstract of 185 words: purpose, methods, key results, conclusion |",
    "| 1b | Informative and balanced abstract | Reported | 5 | Unstructured single-paragraph abstract of 200 words: purpose, methods, key results, conclusion; the closure scope is limited to the final HSA tables with the preliminary county sum (56 of 58) named |",
)
rep(
    "6a detail",
    "| 6a | Eligibility criteria and sources of data | Reported | 25; 29; 31; 35 | 21 frozen sources: seven HSA annual reviews 2018–2019 to 2024–2025, 5 January 2026 press release, CSO QLF47, Eurostat ESAW and two ESRI reports |",
    "| 6a | Eligibility criteria and sources of data | Reported | 25; 29; 31; 35 | 21 frozen sources: seven HSA annual reviews 2018–2019 to 2024–2025, 5 January 2026 press release, six HSA webpage snapshots, CSO QLF47, three Eurostat ESAW datasets, the Eurostat ESAW 2013 summary methodology and two ESRI reports |",
)
rep(
    "8 repo citation",
    "| 8 | Data sources and details of assessment | Reported | 25; 29; 31; 35; 37; 43 | HSA annual reviews and press release, CSO QLF47 JSON-stat, Eurostat ESAW hsw_n2_01, hsw_n2_02 and hsw_n2_03, with SHA-256 freeze and Decimal recomputation |",
    "| 8 | Data sources and details of assessment | Reported | 25; 29; 31; 35; 37; 43 | HSA annual reviews and press release, CSO QLF47 JSON-stat, Eurostat ESAW hsw_n2_01, hsw_n2_02 and hsw_n2_03, with SHA-256 freeze and Decimal recomputation; the frozen manifest, panels, scripts and verification outputs are deposited in the public repository (" + REPO_URL + ") |",
)
rep(
    "9 bias rounding",
    "| 9 | Efforts to address potential sources of bias | Reported | 37; 39; 43; 61; 79; 109 | Cell-level closure, independent verification, cross-edition comparison, denominator reference-period sensitivity and explicit limitations |",
    "| 9 | Efforts to address potential sources of bias | Reported | 37; 39; 43; 61; 79; 109 | Cell-level closure, independent verification, cross-edition comparison, denominator reference-period sensitivity, a plus or minus 150 rounding sensitivity for the CSO count identities and explicit limitations |",
)
rep(
    "12e sensitivity",
    "| 12e | Sensitivity analyses | Reported | 37; 61; 71; 79; 83 | Annual-mean versus fourth-quarter denominators, all fatal and non-fatal revision comparisons, three-edition CSO comparison, three-source non-fatal comparison and external ESAW comparison |",
    "| 12e | Sensitivity analyses | Reported | 37; 61; 71; 79; 83 | Annual-mean versus fourth-quarter denominators, first-reported-to-latest fatal and non-fatal revision comparisons, three-edition CSO comparison, rounding tolerance sensitivity for CSO count identities, three-source non-fatal comparison and external ESAW comparison |",
)
rep(
    "13a repo",
    "| 13a | Numbers at each stage (participants or equivalent) | Reported | 25; 35; 37; 43; 49; 53; 57; 79; 83; 85; 89 | 21 sources, 29 panels (1,148 rows, 68,116 bytes), 200 construction assertions, 90 independent checks, 129 Table 3.3 checks, 91 CSO checks per edition |",
    "| 13a | Numbers at each stage (participants or equivalent) | Reported | 25; 35; 37; 43; 49; 53; 57; 79; 83; 85; 89; 137 | 21 sources, 29 panels (1,148 rows, 68,116 bytes), 200 construction assertions, 90 independent checks, 129 Table 3.3 checks, 91 CSO checks per edition; source manifest, panels and scripts deposited in the public repository |",
)
rep(
    "19 limitations",
    "| 19 | Limitations | Reported | 109 | Aggregate tables only, 2025 may be revised, three fatal revisions without footnote, CSO failures unexplained, 2025 denominator from QLF47, Table 3.6 discrepancy, unverified metadata definitions, literature search limits |",
    "| 19 | Limitations | Reported | 109 | Aggregate tables only, 2025 may be revised, three fatal revisions without footnote and unpublished worker status of the 2023 added death, CSO failures unexplained with the rounding caveat, 2017 omitted because coverage starts in 2018, no agency contact, 2025 denominator neither printed nor cited, Table 3.6 discrepancy, unverified metadata definitions, literature search limits |",
)
rep(
    "21 generalisability",
    "| 21 | Generalisability | Reported | 101; 109; 113 | Transferable procedure described; no generalisation to other jurisdictions without same-definition data |",
    "| 21 | Generalisability | Reported | 101; 109; 113 | Transferable audit framework but findings specific to Ireland; no generalisation to other jurisdictions without same-definition data |",
)

NEW.write_text(st, encoding="utf-8")
rows = [l for l in st.splitlines() if l.startswith("| ") and not l.startswith("| Item") and not l.startswith("|---")]
meta = {
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "manuscript": MS.name,
    "manuscript_lines": len(lines),
    "manuscript_sha256": sha(MS),
    "abstract_words": aw,
    "strobe": NEW.name,
    "strobe_sha256": sha(NEW),
    "items": len(rows),
    "reported": sum("| Reported |" in r for r in rows),
    "not_applicable": sum("| Not applicable |" in r for r in rows),
}
(HERE / "strobe_ie_v02_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "strobe_ie_v02_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("strobe v2", len(rows), "rows", meta["reported"], "reported", meta["not_applicable"], "NA", meta["strobe_sha256"])
