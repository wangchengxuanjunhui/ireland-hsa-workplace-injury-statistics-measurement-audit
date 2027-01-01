# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.6_MP.md from v0.5: Editorial System step 6 requires
exactly 6 keywords (Min 6, Max 6), lower case except proper name Ireland.
v0.5 had 5 keywords. Adds Data accuracy (MeSH D000068598) and unifies case.
v0.5 stays frozen."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
HERE = Path(__file__).resolve().parent

src = S3 / "Manuscript_draft_v0.5_MP.md"
raw = src.read_bytes()
sha05 = hashlib.sha256(raw).hexdigest()
assert sha05 == "1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530", sha05
t = raw.decode("utf-8").replace("\r\n", "\n")

old_kw = "**Keywords:** Work-related fatalities; Occupational injury statistics; Data revision; Denominator verification; Ireland"
new_kw = "**Keywords:** work-related fatalities, occupational injury statistics, data revision, denominator verification, data accuracy, Ireland"
assert t.count(old_kw) == 1, t.count(old_kw)
t = t.replace(old_kw, new_kw)

kw_line = [l for l in t.splitlines() if l.startswith("**Keywords:**")][0]
kws = [k.strip() for k in kw_line.split("**Keywords:**", 1)[1].split(",")]
assert len(kws) == 6, kws
assert kws[-1] == "Ireland", kws
for k in kws[:-1]:
    assert k == k.lower(), k
assert kws == ["work-related fatalities", "occupational injury statistics", "data revision",
               "denominator verification", "data accuracy", "Ireland"], kws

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

out = S3 / "Manuscript_draft_v0.6_MP.md"
out.write_text(t, encoding="utf-8")
sha = hashlib.sha256(out.read_bytes()).hexdigest()
clean = t.replace("**", "")
stats = {
    "manuscript": out.name,
    "source": src.name,
    "source_sha256": sha05,
    "sha256": sha,
    "bytes": out.stat().st_size,
    "lines": len(lines),
    "chars": len(clean),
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
    "keywords": kws,
    "keyword_count": len(kws),
    "edits": [{
        "tag": "KEYWORDS-step6-min6-max6",
        "old": old_kw,
        "new": new_kw,
        "delta": len(new_kw) - len(old_kw),
    }],
}
(HERE / "mp_v06_build_meta.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
limits_ok = (body_chars <= 30000 and abs_words_plain <= 300 and len(refs) <= 30 and tables <= 6 and len(kws) == 6)
(HERE / "mp_v06_limits_check.json").write_text(json.dumps({
    "all_pass": limits_ok,
    **{k: stats[k] for k in ["body_chars", "body_char_limit", "body_char_margin", "abstract_words_including_labels",
                             "abstract_word_limit", "references", "ref_limit", "numbered_tables", "table_limit",
                             "figures", "keyword_count"]}
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("SHA_V06", sha)
for k in ["bytes", "lines", "chars", "body_chars", "body_words", "body_char_margin",
          "abstract_words_including_labels", "abstract_words_excluding_labels", "references",
          "numbered_tables", "figures", "keyword_count"]:
    print(k, stats[k])
print("KEYWORDS", " | ".join(kws))
print("LIMITS_ALL_PASS", limits_ok)
