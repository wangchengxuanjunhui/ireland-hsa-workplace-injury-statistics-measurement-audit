# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.4_MP.md from v0.3 incorporating Gate B v0.3 F2-F8 (F1 author verification remains pending)."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
HERE = Path(__file__).resolve().parent

v03 = (S3 / "Manuscript_draft_v0.3_MP.md").read_text(encoding="utf-8-sig")
supp = (S3 / "Supplementary_Tables_S1_S7_IE.md").read_text(encoding="utf-8-sig")
t = v03
reps = []


def rep(old, new, tag):
    global t
    n = t.count(old)
    assert n == 1, (tag, n, old[:90])
    t = t.replace(old, new)
    reps.append({"tag": tag, "old": old, "new": new, "delta": len(new) - len(old)})


# F2: add agricultural self-employed cell to Results (source: ie_fatal_2025_by_sector_status.csv, Agriculture self_employed=20, total=27)
rep("Agriculture, forestry and fishing recorded 27 deaths (42.86%; agriculture 24, fishing 3), construction 11",
    "Agriculture, forestry and fishing recorded 27 deaths (42.86%; agriculture 24, fishing 3; 20 self-employed, 74%), construction 11",
    "F2-Results-self-employed-agri")
# F3: report full trigger row incl. loss of control of vehicle 13 (Table 3.7 / Supplementary Table S2.7)
rep("led by falls from height (15; 23.81%) and loss of control of a machine (14; 22.22%).",
    "led by falls from height (15; 23.81%), loss of control of a machine (14; 22.22%) and loss of control of a vehicle (13; 20.63%).",
    "F3-Results-vehicle-trigger")
# F4: qualify 2022 ESAW correspondence as first-reported (25 of 28)
rep("and Eurostat ESAW fatal counts correspond to HSA worker deaths in 2022 and 2024, while three 2024 non-fatal counts range from 10,437 to 22,029 (RQ6).",
    "and Eurostat ESAW fatal counts numerically matched HSA worker deaths in 2024 (29) and the first-reported 2022 worker count (25 of 28), while three 2024 non-fatal counts ranged from 10,437 to 22,029 (RQ6).",
    "F4-Discussion-first-reported-2022")
# F7: 2017 row removal reported in Results (CSO subsection)
has2017 = ("2017" in supp.split("### Table S7", 1)[-1])
sentence = " The 2024–2025 edition also removed the 2017 row that had appeared in earlier editions" + (" (Supplementary Table S7)." if has2017 else ".")
rep("raising the total from 8 to 13.",
    "raising the total from 8 to 13." + sentence,
    "F7-Results-2017-row-removal")
# F8: clarify Table 5 note wording (two cells)
assert t.count("First appears in the 2014–2023 appendix series") == 2
t = t.replace("First appears in the 2014–2023 appendix series",
              "First appears in the ten-year appendix series of the 2022–2023 review")
reps.append({"tag": "F8a-F8b", "old": "First appears in the 2014–2023 appendix series", "new": "First appears in the ten-year appendix series of the 2022–2023 review", "delta": 0})
# F6: Table 4 note source of Q4 denominators
rep("Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
    "Fourth-quarter denominators for 2021–2025 are the quarter 4 values from CSO QLF47 [15]. Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6).",
    "F6-Table4-Q4-source")
# F5: complete reference fields
rep("1. Wiatrowski W. Using workplace safety and health data for injury prevention. Mon Labor Rev. 2013. doi:10.21916/mlr.2013.34",
    "1. Wiatrowski W. Using workplace safety and health data for injury prevention. Mon Labor Rev [Internet]. 2013 Oct [cited 2026 Dec 31]. Available from: https://www.bls.gov/opub/mlr/2013/article/using-workplace-safety-data-for-prevention.htm. doi:10.21916/mlr.2013.34",
    "F5-ref1")
rep("BMC Public Health. 2023;23(1). doi:10.1186/s12889-023-15487-0",
    "BMC Public Health. 2023;23(1):558. doi:10.1186/s12889-023-15487-0",
    "F5-ref21")
rep("Inj Epidemiol. 2023;10(1). doi:10.1186/s40621-023-00423-y",
    "Inj Epidemiol. 2023;10(1):13. doi:10.1186/s40621-023-00423-y",
    "F5-ref22")
rep("Acad J Health Sci Res. 2024;1(2). doi:10.33552/ajhsr.2024.01.000510",
    "Acad J Health Sci Res. 2024;1(2):000510. doi:10.33552/ajhsr.2024.01.000510",
    "F5-ref28")

out = S3 / "Manuscript_draft_v0.4_MP.md"
out.write_text(t, encoding="utf-8")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
lines = t.splitlines()
intro = next(i for i, l in enumerate(lines) if l.strip() == "## INTRODUCTION")
concl = next(i for i, l in enumerate(lines) if l.strip() == "## CONCLUSIONS")
body = "\n".join(lines[intro:concl])
abs_i = next(i for i, l in enumerate(lines) if l.strip() == "## ABSTRACT")
kw_i = next(i for i, l in enumerate(lines) if l.startswith("**Keywords:**"))
abs_txt = "\n".join(lines[abs_i + 1:kw_i])
abs_clean = re.sub(r"\*\*[^*]+\*\*", "", abs_txt)
abs_words = len(abs_clean.split())
refs = [l for l in lines if re.match(r"^\d+\. ", l)]
stats = {
    "manuscript": out.name,
    "sha256": sha,
    "bytes": out.stat().st_size,
    "lines": len(lines),
    "body_chars": len(body),
    "body_words": len(body.split()),
    "abstract_words_including_labels": abs_words,
    "abstract_words_excluding_labels": abs_words - 4,
    "references": len(refs),
    "numbered_tables": len(re.findall(r"^### Table \d", t, re.M)),
    "figures": len(re.findall(r"^Figure \d", t, re.M)),
    "has2017_in_supp_S7": has2017,
    "body_char_limit": 30000,
    "body_char_margin": 30000 - len(body),
    "abstract_word_limit": 300,
    "ref_limit": 30,
    "table_limit": 6,
    "edits": reps,
}
(HERE / "mp_v04_build_meta.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
limits_ok = (len(body) <= 30000 and abs_words <= 300 and len(refs) <= 30 and len(re.findall(r"^### Table \d", t, re.M)) <= 6)
(HERE / "mp_v04_limits_check.json").write_text(json.dumps({"all_pass": limits_ok, **{k: stats[k] for k in ["body_chars","body_char_limit","abstract_words_including_labels","abstract_word_limit","references","ref_limit","numbered_tables","table_limit","figures"]}}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("SHA", sha)
for k in ["bytes","lines","body_chars","body_words","abstract_words_including_labels","references","numbered_tables","figures","has2017_in_supp_S7","body_char_margin"]:
    print(k, stats[k])
print("LIMITS_ALL_PASS", limits_ok)
for r in reps:
    print("EDIT", r["tag"], r["delta"])
