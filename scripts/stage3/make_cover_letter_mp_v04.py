# -*- coding: utf-8 -*-
"""Prepare Medycyna Pracy v0.4 ancillary docs: Cover Letter (counts synced to v0.4)
and Highlights (unchanged content, versioned filename for the v0.4 package)."""
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
STAGE3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")

cl3 = STAGE3 / "Cover_Letter_MedycynaPracy_v0.3_IE.md"
cl4 = STAGE3 / "Cover_Letter_MedycynaPracy_v0.4_IE.md"
txt = cl3.read_text(encoding="utf-8-sig")

pairs = [
    ("31 December 2026", "1 January 2027"),
    ("4,597 words and 29,486 characters including spaces",
     "4,633 words and 29,719 characters including spaces"),
    ("from 43 to 44 for 2023. Two 2024 employment denominators",
     "from 43 to 44 for 2023. In the final 2025 sector table, agriculture, forestry and fishing "
     "accounted for 27 deaths (42.86%), including 20 self-employed workers (74%), and loss of "
     "control of a vehicle accounted for 13 deaths (20.63%). Two 2024 employment denominators"),
]
for old, new in pairs:
    assert txt.count(old) == 1, (old, txt.count(old))
    txt = txt.replace(old, new)
cl4.write_text(txt, encoding="utf-8-sig", newline="\n")

hl3 = STAGE3 / "Highlights_MedycynaPracy_v0.3_IE.md"
hl4 = STAGE3 / "Highlights_MedycynaPracy_v0.4_IE.md"
hl4.write_text(hl3.read_text(encoding="utf-8-sig"), encoding="utf-8-sig", newline="\n")

meta = {}
for p in (cl4, hl4):
    meta[p.name] = {"bytes": p.stat().st_size,
                    "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
print(json.dumps(meta, ensure_ascii=False, indent=2))
(HERE / "mp_v04_ancillary_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
