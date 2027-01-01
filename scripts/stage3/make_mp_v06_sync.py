# -*- coding: utf-8 -*-
"""Medycyna Pracy v0.6 ancillary sync: Title Page, STROBE v6, Supplementary header,
Cover Letter, Highlights, strobe meta, and reconciler v0.6 (6 keywords)."""
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")

MS = S3 / "Manuscript_draft_v0.6_MP.md"
sha = hashlib.sha256(MS.read_bytes()).hexdigest()
assert sha == "a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79", sha
lines = MS.read_text(encoding="utf-8").splitlines()
assert len(lines) == 317, len(lines)
print("MS", MS.name, "sha", sha, "lines", len(lines))


def sha_of(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# 1. Title Page v0.6 (6 lowercase keywords, semicolon-separated)
tp5 = S3 / "Title_Page_MedycynaPracy_v0.5_IE.md"
tp = tp5.read_text(encoding="utf-8-sig")
old_kw = "**Keywords:** Work-related fatalities; Occupational injury statistics; Data revision; Denominator verification; Ireland"
new_kw = "**Keywords:** work-related fatalities; occupational injury statistics; data revision; denominator verification; data accuracy; Ireland"
assert tp.count(old_kw) == 1, tp.count(old_kw)
tp = tp.replace(old_kw, new_kw)
tp6 = S3 / "Title_Page_MedycynaPracy_v0.6_IE.md"
tp6.write_text(tp, encoding="utf-8")

# 2. STROBE v6
st5 = S3 / "STROBE_checklist_en_v5_MP.md"
st = st5.read_text(encoding="utf-8-sig")
old_hdr = "> Manuscript: Manuscript_draft_v0.5_MP.md (317 lines, SHA-256 1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530). Line numbers refer to that file. Date: 1 January 2027."
new_hdr = f"> Manuscript: Manuscript_draft_v0.6_MP.md ({len(lines)} lines, SHA-256 {sha}). Line numbers refer to that file. Date: 1 January 2027."
assert st.count(old_hdr) == 1, st.count(old_hdr)
st = st.replace(old_hdr, new_hdr)
assert st.count("five keywords") == 1, st.count("five keywords")
st = st.replace("five keywords", "six keywords")
st6 = S3 / "STROBE_checklist_en_v6_MP.md"
st6.write_text(st, encoding="utf-8")

# 3. STROBE meta v6
sm = json.loads((HERE / "strobe_ie_v05_meta.json").read_text(encoding="utf-8"))
sm["manuscript"] = MS.name
sm["manuscript_lines"] = len(lines)
sm["manuscript_sha256"] = sha
sm["strobe"] = st6.name
sm["strobe_sha256"] = sha_of(st6)
(HERE / "strobe_ie_v06_meta.json").write_text(json.dumps(sm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 4. Supplementary header in place -> v0.6
sp = S3 / "Supplementary_Tables_S1_S7_IE.md"
spt = sp.read_text(encoding="utf-8-sig")
old_sh = "> Companion file to Manuscript_draft_v0.5_MP.md. Date: 1 January 2027."
new_sh = "> Companion file to Manuscript_draft_v0.6_MP.md. Date: 1 January 2027."
assert spt.count(old_sh) == 1, spt.count(old_sh)
sp.write_text(spt.replace(old_sh, new_sh), encoding="utf-8")

# 5. Cover Letter v0.6 and Highlights v0.6
cl5 = S3 / "Cover_Letter_MedycynaPracy_v0.5_IE.md"
cl6 = S3 / "Cover_Letter_MedycynaPracy_v0.6_IE.md"
cl6.write_text(cl5.read_text(encoding="utf-8-sig"), encoding="utf-8-sig", newline="\n")

hl5 = S3 / "Highlights_MedycynaPracy_v0.5_IE.md"
hl6 = S3 / "Highlights_MedycynaPracy_v0.6_IE.md"
hl6.write_text(hl5.read_text(encoding="utf-8-sig"), encoding="utf-8-sig", newline="\n")

# 6. Reconciler v0.6
rc = (HERE / "reconcile_mp_v05_numbers.py").read_text(encoding="utf-8")
repl = [
    ('MS = S3 / "Manuscript_draft_v0.5_MP.md"', 'MS = S3 / "Manuscript_draft_v0.6_MP.md"'),
    ('TP = S3 / "Title_Page_MedycynaPracy_v0.5_IE.md"', 'TP = S3 / "Title_Page_MedycynaPracy_v0.6_IE.md"'),
    ('HL = S3 / "Highlights_MedycynaPracy_v0.5_IE.md"', 'HL = S3 / "Highlights_MedycynaPracy_v0.6_IE.md"'),
    ('STROBE = S3 / "STROBE_checklist_en_v5_MP.md"', 'STROBE = S3 / "STROBE_checklist_en_v6_MP.md"'),
    ('strobe_ie_v05_meta.json', 'strobe_ie_v06_meta.json'),
    ('mp_v05_build_meta.json', 'mp_v06_build_meta.json'),
    ('kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(";") if k.strip()]',
     'kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(",") if k.strip()]'),
    ('chk(g, "keyword count 5", len(kw) == 5, kw)', 'chk(g, "keyword count 6", len(kw) == 6, kw)'),
    ('chk(g, "strobe header v0.5 hash", "Manuscript_draft_v0.5_MP.md (317 lines, SHA-256 1e458d11" in strobetext)',
     'chk(g, "strobe header v0.6 hash", "Manuscript_draft_v0.6_MP.md (317 lines, SHA-256 a16da980" in strobetext)'),
    ('chk(g, "supp companion v0.3", "Companion file to Manuscript_draft_v0.5_MP.md" in supptext)',
     'chk(g, "supp companion v0.6", "Companion file to Manuscript_draft_v0.6_MP.md" in supptext)'),
    ('for f in ["Manuscript_draft_v0.5_MP.md", "Title_Page_MedycynaPracy_v0.5_IE.md", "Highlights_MedycynaPracy_v0.5_IE.md", "STROBE_checklist_en_v5_MP.md", "Supplementary_Tables_S1_S7_IE.md", "Manuscript_draft_v0.2_IE.md", "Title_Page_EJPH_v0.2_IE.md", "STROBE_checklist_en_v2_IE.md"]:',
     'for f in ["Manuscript_draft_v0.6_MP.md", "Title_Page_MedycynaPracy_v0.6_IE.md", "Highlights_MedycynaPracy_v0.6_IE.md", "STROBE_checklist_en_v6_MP.md", "Supplementary_Tables_S1_S7_IE.md", "Manuscript_draft_v0.2_IE.md", "Title_Page_EJPH_v0.2_IE.md", "STROBE_checklist_en_v2_IE.md"]:'),
    ('"generated_at": "2026-12-31"', '"generated_at": "2027-01-01"'),
    ('stage3_v05_numbers_reconciliation_mp.json', 'stage3_v06_numbers_reconciliation_mp.json'),
    ('stage3_v05_numbers_reconciliation.json', 'stage3_v06_numbers_reconciliation.json'),
]
for o, n in repl:
    assert o in rc, o[:80]
    rc = rc.replace(o, n)
rcp = HERE / "reconcile_mp_v06_numbers.py"
rcp.write_text(rc, encoding="utf-8")
print("WROTE", tp6.name, st6.name, cl6.name, hl6.name, rcp.name)
print("TITLE_PAGE_SHA", sha_of(tp6))
print("STROBE_SHA", sha_of(st6))
print("COVER_LETTER_SHA", sha_of(cl6))
print("HIGHLIGHTS_SHA", sha_of(hl6))
print("SUPP_SHA", sha_of(sp))
