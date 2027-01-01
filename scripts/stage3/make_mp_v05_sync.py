# -*- coding: utf-8 -*-
"""Create Medycyna Pracy v0.5 ancillary files (Title Page, STROBE v5, Supplementary header),
strobe meta v5, and a v0.5 copy of the number reconciler; then dry-run the reconciler."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")

MS = S3 / "Manuscript_draft_v0.5_MP.md"
sha = hashlib.sha256(MS.read_bytes()).hexdigest()
lines = MS.read_text(encoding="utf-8").splitlines()
print("MS", MS.name, "sha", sha, "lines", len(lines))

# Title Page v0.5
tp4 = S3 / "Title_Page_MedycynaPracy_v0.4_IE.md"
tp = tp4.read_text(encoding="utf-8-sig")
assert "4633 words / 29719 characters including spaces" in tp
tp = tp.replace("4633 words / 29719 characters including spaces",
                "4655 words / 29914 characters including spaces")
tp5 = S3 / "Title_Page_MedycynaPracy_v0.5_IE.md"
tp5.write_text(tp, encoding="utf-8")

# STROBE v5
st4 = S3 / "STROBE_checklist_en_v4_MP.md"
st = st4.read_text(encoding="utf-8-sig")
old_hdr = "> Manuscript: Manuscript_draft_v0.4_MP.md (316 lines, SHA-256 eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6). Line numbers refer to that file. Date: 1 January 2027."
new_hdr = f"> Manuscript: Manuscript_draft_v0.5_MP.md ({len(lines)} lines, SHA-256 {sha}). Line numbers refer to that file. Date: 1 January 2027."
assert old_hdr in st
st = st.replace(old_hdr, new_hdr)
st5 = S3 / "STROBE_checklist_en_v5_MP.md"
st5.write_text(st, encoding="utf-8")

# STROBE meta v5
sm = json.loads((HERE / "strobe_ie_v04_meta.json").read_text(encoding="utf-8"))
sm["manuscript"] = MS.name
sm["manuscript_lines"] = len(lines)
sm["manuscript_sha256"] = sha
sm["strobe"] = st5.name
sm["strobe_sha256"] = hashlib.sha256(st5.read_bytes()).hexdigest()
(HERE / "strobe_ie_v05_meta.json").write_text(json.dumps(sm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Supplementary header
sp = S3 / "Supplementary_Tables_S1_S7_IE.md"
spt = sp.read_text(encoding="utf-8-sig")
old_sh = "> Companion file to Manuscript_draft_v0.4_MP.md. Date: 1 January 2027."
new_sh = "> Companion file to Manuscript_draft_v0.5_MP.md. Date: 1 January 2027."
if old_sh in spt:
    spt = spt.replace(old_sh, new_sh)
    sp.write_text(spt, encoding="utf-8")
else:
    print("WARN supplementary header not found; head:", spt.splitlines()[:3])

# Highlights v0.5 copy
hl4 = S3 / "Highlights_MedycynaPracy_v0.4_IE.md"
hl5 = S3 / "Highlights_MedycynaPracy_v0.5_IE.md"
hl5.write_text(hl4.read_text(encoding="utf-8-sig"), encoding="utf-8-sig", newline="\n")

# Reconciler v0.5 copy
rc = (HERE / "reconcile_mp_v04_numbers.py").read_text(encoding="utf-8")
pairs = [
    ("Manuscript_draft_v0.4_MP.md", "Manuscript_draft_v0.5_MP.md"),
    ("Title_Page_MedycynaPracy_v0.4_IE.md", "Title_Page_MedycynaPracy_v0.5_IE.md"),
    ("Highlights_MedycynaPracy_v0.3_IE.md", "Highlights_MedycynaPracy_v0.5_IE.md"),
    ("STROBE_checklist_en_v4_MP.md", "STROBE_checklist_en_v5_MP.md"),
    ("strobe_ie_v04_meta.json", "strobe_ie_v05_meta.json"),
    ("mp_v04_build_meta.json", "mp_v05_build_meta.json"),
    ('"body chars 29719 <= 30000", len(body) == 29719', '"body chars 29914 <= 30000", len(body) == 29914'),
    ('"body words 4633", body_words == 4633', '"body words 4655", body_words == 4655'),
    ('"strobe meta lines 316", strobe_meta["manuscript_lines"] == 316', '"strobe meta lines 317", strobe_meta["manuscript_lines"] == 317'),
    ('"strobe header v0.4 hash", "Manuscript_draft_v0.5_MP.md (316 lines, SHA-256 eca973fa"',
     '"strobe header v0.5 hash", "Manuscript_draft_v0.5_MP.md (317 lines, SHA-256 1e458d11"'),
    ("v0.4", "v0.5"),
]
for o, n in pairs:
    rc = rc.replace(o, n)
rcp = HERE / "reconcile_mp_v05_numbers.py"
rcp.write_text(rc, encoding="utf-8")
print("WROTE", tp5.name, st5.name, hl5.name, rcp.name)
