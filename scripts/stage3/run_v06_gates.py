# -*- coding: utf-8 -*-
import json, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round030_ireland\stage3")
BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = BASE/"论文流水线"/"阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
PKG = S3/"投稿包_MedycynaPracy_v0.6"
files = {
 "manuscript": S3/"Manuscript_draft_v0.6_MP.md",
 "title_page": S3/"Title_Page_MedycynaPracy_v0.6_IE.md",
 "highlights": S3/"Highlights_MedycynaPracy_v0.6_IE.md",
 "cover_letter": S3/"Cover_Letter_MedycynaPracy_v0.6_IE.md",
 "strobe_v6": S3/"STROBE_checklist_en_v6_MP.md",
 "pkg_main_docx": PKG/"Main_Manuscript_MedycynaPracy_v0.6_blinded.docx",
 "pkg_cover_docx": PKG/"Cover_Letter_MedycynaPracy_v0.6.docx",
}
res = {}
for k, f in files.items():
    row = {"file": str(f), "exists": f.exists()}
    if f.exists():
        for gname, cmd in [
          ("gate_text", [sys.executable,"-X","utf8",r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py",str(f)]),
          ("writing_check", [sys.executable,"-X","utf8",str(BASE/"_ops"/"scripts"/"writing_check.py"),str(f)]),
          ("writing_gate", [sys.executable,"-X","utf8",r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py",str(f)]),
        ]:
            p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            out = ((p.stdout or "") + (p.stderr or "")).strip()
            row[gname] = {"rc": p.returncode, "tail": out[-600:]}
            print(k, gname, "rc", p.returncode, "|", out.replace("\n"," ")[-160:])
    res[k] = row
for name, cmd in [
  ("paper_quality_gate", [sys.executable,"-X","utf8",str(BASE/"_ops"/"scripts"/"paper_quality_gate.py"),str(S3)]),
  ("correspondence_email", [sys.executable,"-X","utf8",str(BASE/"_ops"/"scripts"/"check_correspondence_email.py"),str(S3)]),
  ("sole_author", [sys.executable,"-X","utf8",str(BASE/"_ops"/"scripts"/"check_sole_author_scie.py"),str(S3)]),
]:
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    out = ((p.stdout or "") + (p.stderr or "")).strip()
    res[name] = {"rc": p.returncode, "tail": out[-500:]}
    print(name, "rc", p.returncode, "|", out.replace("\n"," ")[-200:])
(HERE/"mp_v06_gates.json").write_text(json.dumps(res, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
v = json.loads((HERE/"submission_pkg_mp_v06_verify.json").read_text(encoding="utf-8"))
print("PKG_VERIFY", {k: v[k] for k in ["frozen_unchanged","watch_v03_unchanged","blinded_docs_zero_hits","file_count","total_bytes"]})
print("RECON_EXISTS", list(S3.glob("*v06*numbers*")) or list(S3.glob("*numbers*v06*")))

