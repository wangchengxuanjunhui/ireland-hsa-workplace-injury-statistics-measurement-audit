# -*- coding: utf-8 -*-
"""Medycyna Pracy v0.5 chain: Cover Letter v0.5 + v0.5 copies of Gate A proof builder,
verifier, renderer, and submission package builder."""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
MS = S3 / "Manuscript_draft_v0.5_MP.md"
SHA_MS = hashlib.sha256(MS.read_bytes()).hexdigest()
assert SHA_MS == "1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530", SHA_MS


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# 1. Cover Letter v0.5
cl4 = S3 / "Cover_Letter_MedycynaPracy_v0.4_IE.md"
cl5 = S3 / "Cover_Letter_MedycynaPracy_v0.5_IE.md"
txt = cl4.read_text(encoding="utf-8-sig")
pairs = [
    ("4,633 words and 29,719 characters including spaces",
     "4,655 words and 29,914 characters including spaces"),
    ("running title 35 characters", "running title 39 characters"),
    ("reported 10,437 employer reports to the HSA",
     "reported 10,437 HSA-reported non-fatal injuries"),
]
for o, n in pairs:
    assert txt.count(o) == 1, (o[:50], txt.count(o))
    txt = txt.replace(o, n)
cl5.write_text(txt, encoding="utf-8-sig", newline="\n")

tp5 = S3 / "Title_Page_MedycynaPracy_v0.5_IE.md"
hl5 = S3 / "Highlights_MedycynaPracy_v0.5_IE.md"
st5 = S3 / "STROBE_checklist_en_v5_MP.md"
sp = S3 / "Supplementary_Tables_S1_S7_IE.md"

# 2. Gate A proof builder v0.5
g = (HERE / "build_gate_a_proof_ie_v04_mp.py").read_text(encoding="utf-8")
g = g.replace("v0.4", "v0.5").replace("v04", "v05")
g = g.replace("eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6", SHA_MS)
g = g.replace("Manuscript_draft_v0.3_MP (Gate A proof)", "Manuscript_draft_v0.5_MP (Gate A proof)")
(HERE / "build_gate_a_proof_ie_v05_mp.py").write_text(g, encoding="utf-8")

# 3. Gate A verifier v0.5
v = (HERE / "verify_gate_a_proof_mp_v04.py").read_text(encoding="utf-8")
v = v.replace("v0.4", "v0.5").replace("v04", "v05")
v = v.replace("eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6", SHA_MS)
(HERE / "verify_gate_a_proof_mp_v05.py").write_text(v, encoding="utf-8")

# 4. Renderer v0.5
r = (HERE / "render_gate_a_pages_mp_v03.py").read_text(encoding="utf-8")
r = r.replace("v0.3", "v0.5").replace("v03", "v05")
(HERE / "render_gate_a_pages_mp_v05.py").write_text(r, encoding="utf-8")

# 5. Submission package builder v0.5
p = (HERE / "make_submission_package_mp_v04.py").read_text(encoding="utf-8")
p = p.replace("v0.4", "v0.5").replace("v04", "v05")
hashmap = {
    "1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530": SHA_MS,
    "52f89dcf93cc3290ecfffe5b91acd8700f9f8aef63bdff6385289a0a557237f7": sha(tp5),
    "84651addcb642b2b5f2d68c236e033af9117078df37479c7a90ffdbeebf5ea39": sha(hl5),
    "6028c165260a42901885b5b974b543eb0d0e025befcb649e803c62760c2d0365": sha(cl5),
    "5ed96efdb04046d38c45beaacb501fa29d45f9d235312f37ed70a681915db15c": sha(st5),
    "147f4b2eb559c0b4b4ccb48a972e76c7743c9890680dc9b8959d2636a6aa4bcd": sha(sp),
}
# old v0.4 manuscript hash (eca973...) was in FROZEN under v0.5 name after replace; fix to new
p = p.replace("eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6", SHA_MS)
for o, n in hashmap.items():
    if o != n:
        assert o in p, o
        p = p.replace(o, n)
# metrics
p = p.replace('"main_text_words_intro_to_conclusion": 4633', '"main_text_words_intro_to_conclusion": 4655')
p = p.replace('"main_text_chars_intro_to_conclusion": 29719', '"main_text_chars_intro_to_conclusion": 29914')
(HERE / "make_submission_package_mp_v05.py").write_text(p, encoding="utf-8")

print("COVER_LETTER_SHA", sha(cl5))
print("TITLE_PAGE_SHA", sha(tp5))
print("HIGHLIGHTS_SHA", sha(hl5))
print("STROBE_SHA", sha(st5))
print("SUPP_SHA", sha(sp))
print("MS_SHA", SHA_MS)
print("SCRIPTS_WRITTEN")
