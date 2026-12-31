# -*- coding: utf-8 -*-
"""Finalize Medycyna Pracy v0.4 synchronization (Title Page, STROBE, supplementary header, reconciler) and run gates."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = BASE / "论文流水线" / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
MS = S3 / "Manuscript_draft_v0.4_MP.md"
text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
sha = hashlib.sha256(MS.read_bytes()).hexdigest()
assert sha == "eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6", sha

# ---- metrics (same definitions as reconciler) ----
def seg(a, b):
    i = next(k for k, l in enumerate(lines) if l.strip() == a)
    j = next(k for k, l in enumerate(lines) if l.strip() == b)
    return "\n".join(lines[i:j])

body = seg("## INTRODUCTION", "## ACKNOWLEDGMENTS")
body_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-–/.,%]*", body))
assert len(body) == 29719 and body_words == 4633, (len(body), body_words)

# ---- Title Page v0.4 ----
tp3 = S3 / "Title_Page_MedycynaPracy_v0.3_IE.md"
tp_new = S3 / "Title_Page_MedycynaPracy_v0.4_IE.md"
tp = tp3.read_text(encoding="utf-8-sig")
old_cnt = "**Word count (body, INTRODUCTION through CONCLUSIONS):** 4597 words / 29486 characters including spaces"
new_cnt = f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words} words / {len(body)} characters including spaces"
assert old_cnt in tp
tp = tp.replace(old_cnt, new_cnt)
tp = tp.replace("v0.3", "v0.4").replace("31 December 2026", "1 January 2027")
tp_new.write_text(tp, encoding="utf-8")

# ---- STROBE v4 ----
st3 = S3 / "STROBE_checklist_en_v3_MP.md"
st_new = S3 / "STROBE_checklist_en_v4_MP.md"
st = st3.read_text(encoding="utf-8-sig")
old_hdr = "> Manuscript: Manuscript_draft_v0.3_MP.md (316 lines, SHA-256 6155d4278eb327d3566996853e271e07b5f84e1107251af8f604e3d9da142b3f). Line numbers refer to that file. Date: 31 December 2026."
new_hdr = f"> Manuscript: Manuscript_draft_v0.4_MP.md (316 lines, SHA-256 {sha}). Line numbers refer to that file. Date: 1 January 2027."
if old_hdr in st:
    st = st.replace(old_hdr, new_hdr)
else:
    assert new_hdr in st
st_new.write_text(st, encoding="utf-8")

# ---- STROBE meta v4 ----
sm = json.loads((HERE / "strobe_ie_v03_meta.json").read_text(encoding="utf-8"))
sm["generated_at"] = "2027-01-01"
sm["manuscript"] = MS.name
sm["manuscript_lines"] = len(lines)
sm["manuscript_sha256"] = sha
sm["strobe"] = st_new.name
sm["strobe_sha256"] = hashlib.sha256(st_new.read_bytes()).hexdigest()
(HERE / "strobe_ie_v04_meta.json").write_text(json.dumps(sm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- Supplementary header ----
sp = S3 / "Supplementary_Tables_S1_S7_IE.md"
spt = sp.read_text(encoding="utf-8-sig")
old_sh = "> Companion file to Manuscript_draft_v0.3_MP.md. Date: 31 December 2026."
new_sh = "> Companion file to Manuscript_draft_v0.4_MP.md. Date: 1 January 2027."
if old_sh in spt:
    spt = spt.replace(old_sh, new_sh)
else:
    assert new_sh in spt
(sp).write_text(spt, encoding="utf-8")

# ---- Build meta ----
bm = json.loads((HERE / "mp_v04_build_meta.json").read_text(encoding="utf-8"))
bm.update({"sha256": sha, "bytes": MS.stat().st_size, "chars": len(text),
           "title_page": tp_new.name, "strobe": st_new.name, "body_chars_reconciler": len(body),
           "body_words_reconciler": body_words})
(HERE / "mp_v04_build_meta.json").write_text(json.dumps(bm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- Patch reconciler ----
rc_path = HERE / "reconcile_mp_v04_numbers.py"
rc = rc_path.read_text(encoding="utf-8-sig")
pairs = [
    ("Title_Page_MedycynaPracy_v0.3_IE.md", "Title_Page_MedycynaPracy_v0.4_IE.md"),
    ("STROBE_checklist_en_v3_MP.md", "STROBE_checklist_en_v4_MP.md"),
    ('"strobe_ie_v03_meta.json"', '"strobe_ie_v04_meta.json"'),
    ('"mp_v03_build_meta.json"', '"mp_v04_build_meta.json"'),
    ('chk(g, "body chars 29486 <= 30000", len(body) == 29486 and len(body) <= 30000, len(body))',
     'chk(g, "body chars 29719 <= 30000", len(body) == 29719 and len(body) <= 30000, len(body))'),
    ('chk(g, "body words 4597", body_words == 4597, body_words)',
     'chk(g, "body words 4633", body_words == 4633, body_words)'),
    ('"Agriculture, forestry and fishing recorded 27 deaths (42.86%; agriculture 24, fishing 3)"',
     '"Agriculture, forestry and fishing recorded 27 deaths (42.86%; agriculture 24, fishing 3; 20 self-employed, 74%), construction 11"'),
    ('"falls from height (15; 23.81%) and loss of control of a machine (14; 22.22%)"',
     '"falls from height (15; 23.81%), loss of control of a machine (14; 22.22%) and loss of control of a vehicle (13; 20.63%)"'),
    ('chk(g, "strobe header v0.3 hash", "Manuscript_draft_v0.4_MP.md (316 lines, SHA-256 6155d427" in strobetext)',
     'chk(g, "strobe header v0.4 hash", "Manuscript_draft_v0.4_MP.md (316 lines, SHA-256 eca973fa" in strobetext)'),
]
for o, n in pairs:
    assert rc.count(o) >= 1, (o[:70], rc.count(o))
    rc = rc.replace(o, n)
rc_path.write_text(rc, encoding="utf-8")

# ---- F-item presence checks ----
checks = {
    "F2": "20 self-employed, 74%" in text,
    "F3": "loss of control of a vehicle (13; 20.63%)" in text,
    "F4": "first-reported 2022 worker count (25 of 28)" in text,
    "F5": all(s in text for s in ["23(1):558", "10(1):13", "1(2):000510", "2013 Oct [cited 2026 Dec 31]"]),
    "F6": "Fourth-quarter denominators for 2021–2025 are the quarter 4 values from CSO QLF47 [15]." in text,
    "F7": "removed the 2017 row" in text,
    "F8": text.count("ten-year appendix series of the 2022–2023 review") == 2,
    "F1_left_pending": "The author is responsible for the content and integrity of the manuscript." in text,
}
print("F_CHECKS", json.dumps(checks, ensure_ascii=False))
assert all(v for k, v in checks.items() if k != "F1_left_pending")

# ---- Run reconciler ----
r = subprocess.run([sys.executable, "-X", "utf8", str(rc_path)], capture_output=True, text=True, encoding="utf-8")
print("RECONCILE_RC", r.returncode)
print(r.stdout[-1200:])
if r.returncode != 0:
    print(r.stderr[-800:])
    sys.exit(r.returncode)

# ---- Doc gates on v0.4 manuscript ----
results = {}
def run(name, cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    results[name] = {"rc": p.returncode, "tail": (p.stdout or "")[-800:] + (p.stderr or "")[-400:]}
    print("GATE", name, "rc", p.returncode)
    print((p.stdout or "")[-500:])

run("writing_check_v04", [sys.executable, "-X", "utf8", str(BASE / "_ops" / "scripts" / "writing_check.py"), str(MS)])
run("gate_text_v04", [sys.executable, "-X", "utf8", r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py", str(MS)])
run("writing_gate_v04", [sys.executable, "-X", "utf8", r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py", str(MS)])
run("writing_check_record_dummy", [sys.executable, "-X", "utf8", str(BASE / "_ops" / "scripts" / "writing_check.py"), str(tp_new)])
run("paper_quality_gate", [sys.executable, "-X", "utf8", str(BASE / "_ops" / "scripts" / "paper_quality_gate.py"), str(S3)])
run("correspondence_email", [sys.executable, "-X", "utf8", str(BASE / "_ops" / "scripts" / "check_correspondence_email.py"), str(S3)])
run("sole_author", [sys.executable, "-X", "utf8", str(BASE / "_ops" / "scripts" / "check_sole_author_scie.py"), str(S3)])

(HERE / "mp_v04_doc_gates.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
