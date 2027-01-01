# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.5_MP.md from v0.4 incorporating the 6 adjudicated
Gate B v0.4 revision candidates (F2, F3, F4, F5, F6, F7). v0.4 stays frozen."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
HERE = Path(__file__).resolve().parent

src = S3 / "Manuscript_draft_v0.4_MP.md"
raw = src.read_bytes()
sha04 = hashlib.sha256(raw).hexdigest()
assert sha04 == "eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6", sha04
t = raw.decode("utf-8").replace("\r\n", "\n")
reps = []


def rep(old, new, tag, count=1):
    global t
    n = t.count(old)
    assert n == count, (tag, n, old[:100])
    t = t.replace(old, new)
    reps.append({"tag": tag, "old": old, "new": new, "delta": (len(new) - len(old)) * count})


# F2: HSA-reported non-fatal injuries (includes employer, self-employed and non-worker reports)
rep("employer reports to the HSA (10,437 in 2024)",
    "HSA-reported non-fatal injuries (10,437 in 2024; employer, self-employed and non-worker reports)",
    "F2-L19-first-use-with-definition")
rep("Non-fatal injuries are employer-, self-employed- and non-worker-reported injuries tabulated",
    "Non-fatal injuries are those reported to the HSA by employers, self-employed persons and non-workers, tabulated",
    "F2-Methods-definition")
rep("different reporting routes (employer reports, household self-report and harmonised transmission)",
    "different reporting routes (HSA-reported non-fatal injuries, household self-report and harmonised transmission)",
    "F2-L85-routes")
rep("10,437 employer reports,", "10,437 HSA-reported non-fatal injuries,",
    "F2-L105-rule4")
rep("HSA employer-reported injuries (10,437, 2024–2025 review Table 1.1)",
    "HSA-reported non-fatal injuries (10,437, 2024–2025 review Table 1.1)",
    "F2-L316-figure-caption")

# F3: add 2024 Table 3.3 closure row so Table 3 supports the L49 statement
rep("| Table 3.3, 19 NACE sections, 2025 | 63 | 63 | Closed (19/19 sections; ten-year total 457) |",
    "| Table 3.3, 19 NACE sections, 2024 | 36 | 36 | Closed (19/19 sections) |\n"
    "| Table 3.3, 19 NACE sections, 2025 | 63 | 63 | Closed (19/19 sections; ten-year total 457) |",
    "F3-Table3-2024-row")

# F4: summation exceptions
rep("Two exceptions were recorded:",
    "Two summation exceptions were recorded:",
    "F4-L117-summation")

# F5: CSO Table 3.2 nine-year window and edition sources
rep("Across nine years of CSO Table 3.2, 20 measures were compared.",
    "Across nine years (2016–2024) of CSO Table 3.2 (2016–2017 from the 2022–2023 review; 2018–2024 from the 2024–2025 review), 20 measures were compared.",
    "F5-L39-nine-years-two-editions")

# F6: Table 5 2016 and 2017 rows
rep("| 2016 | 2022–2023 appendix (first appearance) | not reported earlier | 48 |",
    "| 2016 | 2022–2023 appendix (first appearance) | n.a. (first published in 2022–2023 appendix) | 48 |",
    "F6-Table5-2016-row")
rep("| 2017 | 2022–2023 appendix (first appearance) | not reported earlier | 48 |",
    "| 2017 | 2022–2023 appendix (first appearance) | n.a. (first published in 2022–2023 appendix) | 48 |",
    "F6-Table5-2017-row")

# F7: journal name instead of self-reference
rep("available in the target journal [14]", "available in Medycyna Pracy [14]",
    "F7-L99-journal-name")

lines = t.splitlines()


def seg(a, b):
    i = next(k for k, l in enumerate(lines) if l.strip() == a)
    j = next(k for k, l in enumerate(lines) if l.strip() == b)
    return "\n".join(lines[i:j])


body = seg("## INTRODUCTION", "## ACKNOWLEDGMENTS")
body_chars = len(body)
body_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-–/.,%]*", body))
abs_i = next(i for i, l in enumerate(lines) if l.strip() == "## ABSTRACT")
kw_i = next(i for i, l in enumerate(lines) if l.startswith("**Keywords:**"))
abs_txt = "\n".join(lines[abs_i + 1:kw_i])
abs_words_plain = len(abs_txt.replace("**", "").split())
abs_words_nolabel = abs_words_plain
for lab in ["Objectives:", "Material and Methods:", "Results:", "Conclusions:"]:
    if lab in abs_txt:
        abs_words_nolabel -= len(lab.split())
refs = [l for l in lines if re.match(r"^\d+\. ", l)]
tables = len(re.findall(r"^### Table \d", t, re.M))
figs = len(re.findall(r"^Figure \d", t, re.M))

out = S3 / "Manuscript_draft_v0.5_MP.md"
out.write_text(t, encoding="utf-8")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
stats = {
    "manuscript": out.name,
    "source": src.name,
    "source_sha256": sha04,
    "sha256": sha,
    "bytes": out.stat().st_size,
    "lines": len(lines),
    "body_chars": body_chars,
    "body_words": body_words,
    "body_char_limit": 30000,
    "body_char_margin": 30000 - body_chars,
    "abstract_words_including_labels": abs_words_plain,
    "abstract_words_excluding_labels": abs_words_nolabel,
    "abstract_word_limit": 300,
    "references": len(refs),
    "ref_limit": 30,
    "numbered_tables": tables,
    "table_limit": 6,
    "figures": figs,
    "edits": reps,
}
(HERE / "mp_v05_build_meta.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
limits_ok = (body_chars <= 30000 and abs_words_plain <= 300 and len(refs) <= 30 and tables <= 6)
(HERE / "mp_v05_limits_check.json").write_text(json.dumps({
    "all_pass": limits_ok,
    **{k: stats[k] for k in ["body_chars", "body_char_limit", "body_char_margin", "abstract_words_including_labels",
                             "abstract_word_limit", "references", "ref_limit", "numbered_tables", "table_limit", "figures"]}
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("SHA_V05", sha)
for k in ["bytes", "lines", "body_chars", "body_words", "body_char_margin", "abstract_words_including_labels",
          "references", "numbered_tables", "figures"]:
    print(k, stats[k])
print("LIMITS_ALL_PASS", limits_ok)
for r in reps:
    print("EDIT", r["tag"], r["delta"])
