# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on Ireland stage-2 markdown docs."""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"))
LOGS = os.path.join(BASE, "logs")
os.makedirs(LOGS, exist_ok=True)
WC = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WG = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

res = {"docs": {}, "all_pass": True}
for fn in sorted(f for f in os.listdir(OUT) if f.endswith(".md")):
    p = os.path.join(OUT, fn)
    stem = fn[:-3]
    rec = {}
    for name, cmd in [
        ("writing_check", [sys.executable, WC, p]),
        ("gate_text", [sys.executable, GT, p]),
        ("writing_gate", [sys.executable, WG, p]),
    ]:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        logp = os.path.join(LOGS, f"{name}_{stem}.log")
        with open(logp, "w", encoding="utf-8") as f:
            f.write((r.stdout or "") + ("\n[STDERR]\n" + r.stderr if r.stderr else ""))
        text = (r.stdout or "") + "\n" + (r.stderr or "")
        if name == "writing_check":
            ok = r.returncode == 0
        elif name == "gate_text":
            ok = "FAIL 0" in text and "WARN 0" in text
        else:
            verdict = ""
            for ln in text.splitlines():
                if "判定:" in ln:
                    verdict = ln
                    break
            ok = ("PASS" in verdict) and ("FAIL" not in verdict)
        rec[name] = {"ok": ok, "returncode": r.returncode, "log": logp,
                     "excerpt": text[-600:]}
        if not ok:
            res["all_pass"] = False
    res["docs"][fn] = rec
with open(os.path.join(OUT, "stage2_ie_gates_log.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("all_pass", res["all_pass"])
for fn, rec in res["docs"].items():
    print(fn[:44], {k: v["ok"] for k, v in rec.items()})
    for k, v in rec.items():
        if not v["ok"]:
            print("   ", k, v["excerpt"][-300:])
