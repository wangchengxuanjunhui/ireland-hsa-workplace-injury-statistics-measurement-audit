# -*- coding: utf-8 -*-
"""Append v0.4 package progress entry and update lane A status."""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
HERE = Path(__file__).resolve().parent
PROGRESS = ROOT / "论文流水线" / "PROGRESS.md"
LANE = ROOT / "_ops" / "state" / "paper-lane-status.json"

entry = (HERE / "_progress_entry_v04_package.md").read_text(encoding="utf-8").strip()
prog = PROGRESS.read_text(encoding="utf-8")
if not prog.endswith("\n"):
    prog += "\n"
PROGRESS.write_text(prog + "\n" + entry + "\n", encoding="utf-8")

now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
state = json.loads(LANE.read_text(encoding="utf-8"))
state["A"] = {
    "mode": "work",
    "reason": "Medycyna Pracy v0.4 Cover Letter 同步与投稿包重建完成（16 文件 3,022,198 字节，盲审四件身份词 0 命中，写作与机械门禁全过，通讯邮箱与单一作者 PASS，v0.4 主稿与 v0.3 文件未改）；可立即执行：v0.4 门 A 校样逐页目检与门 C、v0.4 提交前检查记录；门B v0.4 还差第 3 家不同厂商（SiliconFlow 401 与本地 Ollama 失败已记 T-0181，不无限重试）；作者逐段核读 F1 为提交前置",
    "next_check_minutes": 30,
    "updated_at": now,
}
LANE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")

gates = {
    "checked_at": now,
    "cover_letter_v04": {"writing_check": "PASS", "gate_text": {"FAIL": 0, "WARN": 0},
                         "writing_gate": {"exit": 0, "ai_rate": 10.0, "defensive_hits": 0, "ai_phrase_hits": 0}},
    "package_main_docx_gate_text": {"FAIL": 0, "WARN": 0},
    "package_cover_docx_gate_text": {"FAIL": 0, "WARN": 0},
    "record_md": {"writing_check": "PASS", "gate_text": {"FAIL": 0, "WARN": 0},
                  "writing_gate": {"exit": 0, "ai_rate": 53.2, "defensive_hits": 0, "ai_phrase_hits": 0}},
    "check_correspondence_email": "PASS (18 files, Title Page v0.4 included)",
    "check_sole_author_scie": "PASS (投稿包_MedycynaPracy_v0.4, 6 DOCX)",
}
(HERE / "mp_v04_package_record_doc_gates.json").write_text(json.dumps(gates, ensure_ascii=False, indent=2), encoding="utf-8")
print("PROGRESS_APPENDED", len(entry))
print("LANE_A", state["A"]["mode"], state["A"]["updated_at"])
