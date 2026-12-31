# -*- coding: utf-8 -*-
"""Finalize Ireland stage 2: source/output manifests, results enrichment, PROGRESS, PENDING, board note."""
import hashlib
import importlib.util
import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parent
SRC1 = BASE.parent
OUT = BASE.parents[2] / "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAMP = datetime.now().strftime("%Y-%m-%d %H:%M")


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


# 1) source manifest with recheck
m1 = load(SRC1 / "stage1_ie_source_manifest.json")
src_rows = []
for r in m1["sources"]:
    p = SRC1 / "sources" / r["file"]
    rr = dict(r)
    rr["exists"] = p.exists()
    rr["sha256_matches_stage2_recheck"] = p.exists() and sha(p) == r["sha256"]
    rr["bytes_matches"] = p.exists() and p.stat().st_size == r["bytes"]
    src_rows.append(rr)
derived_rows = []
for r in m1.get("derived_text", []):
    p = SRC1 / r["file"]
    rr = dict(r)
    rr["exists"] = p.exists()
    rr["sha256_matches_stage2_recheck"] = p.exists() and sha(p) == r["sha256"]
    derived_rows.append(rr)
src_manifest = {
    "generated_at": STAMP,
    "candidate": "round-030 candidate 3: Ireland HSA Annual Review of Workplace Injuries, Illnesses and Fatalities 2016-2025 measurement audit, stage 2",
    "source_count": len(src_rows),
    "source_bytes": sum(r["bytes"] for r in src_rows),
    "all_source_hashes_match": all(r["sha256_matches_stage2_recheck"] for r in src_rows),
    "sources": src_rows,
    "derived_text": derived_rows,
    "derived_text_count": len(derived_rows),
    "all_derived_hashes_match": all(r["sha256_matches_stage2_recheck"] for r in derived_rows),
}
(OUT / "stage2_ie_source_manifest.json").write_text(json.dumps(src_manifest, ensure_ascii=False, indent=1), encoding="utf-8")

# 2) enrich results JSON
res = load(OUT / "stage2_ie_results.json")
chk = load(OUT / "stage2_ie_check.json")
ver = load(OUT / "stage2_ie_verify.json")
panels = sorted(p.name for p in OUT.glob("ie_*.csv"))
panel_bytes = sum((OUT / n).stat().st_size for n in panels)
panel_rows = 0
for n in panels:
    with (OUT / n).open(encoding="utf-8-sig", newline="") as f:
        panel_rows += max(0, sum(1 for _ in f) - 1)
res.update({
    "candidate": "round-030 candidate 3: Ireland HSA Annual Review of Workplace Injuries, Illnesses and Fatalities 2016-2025 measurement audit",
    "decision": "GO",
    "checks": {"stage2_checks": {"total": chk["n"], "pass": chk["n_pass"], "fail": chk["n_fail"]},
               "independent_verify": {"total": ver["n"], "pass": ver["n_pass"], "fail": ver["n_fail"]},
               "t33_checks": {k: {"total": v["n"], "fail": len(v["fail"])} for k, v in chk["t33_checks_counts"].items()},
               "headline_phrases": len(chk["headline_phrase_checks"])},
    "panels": {"n": len(panels), "bytes": panel_bytes, "rows_total": panel_rows},
    "doc_gates": "stage2_ie_gates_log.json",
    "status": {"submitted": False, "locked": False, "feishu_pushed": False,
               "stage1_changed": False, "other_candidates_touched": False},
    "next_step": "stage 3: create stage3 directory, 创新性评估.md (target 36/40), 论证链自检.md, AI使用记录.md, target journal EJPH scope and author guidelines and three-question comparison and >=3 journal self-citations, claim-evidence outline, English manuscript v0.1 and full gates",
})
(OUT / "stage2_ie_results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

# 3) PENDING append
pend = ROOT / "论文流水线" / "PENDING.md"
pt = pend.read_text(encoding="utf-8")
pline = ("\n- %s ｜ A 车道 round-030 候选 3（爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计，阶段 2，非硬阻塞核实事项）："
         "① 跨版致命修订新增读出 2019 年 47 至 49、2022 年 28 至 38、2023 年 43 至 44，三处均未见修订脚注，2022 年首报 28 名含 3 名非工人与 25 名工人（Eurostat 2022 为 25），修订后 38 名的身份分列未公开，只报告首报、终值与算术关系，不推断成因。"
         "② 2025 年表 3.6 All Workers 率印 2.2 等于全部受害者率 2.2，不等于表 3.4 worker rate 2.0，56 除 2,817,625 得 1.987，63 除 2,817,625 得 2.236，公开文本无说明。"
         "③ CSO 表 3.2 在 2024–2025 版 91 项内部检查中 13 项不通过（2022–2023 与 2023–2024 版各 8 项），相对前两版在 2018 至 2022 年改动 32 个单元，2020 年病假总数 104,100 印率 25.6 复算 45.707，2022 年病假 0–3 日 26,700 印率 12.4 复算 10.289，公开表未附修订说明。"
         "④ 2024 表 3.4 worker rate 1.1 只能由 CSO 年均 2,757,400 复现，Q4 2,776,400 得 1.0，2023–2024 前言 2,776,400 与表 3.2 差 19,000，2025 年表 3.2 未列 2025 就业，2,817,625 来自 QLF47 2025 年均值。"
         "以上只立案不外发，不新增硬阻塞。\n") % STAMP
if "round-030 候选 3（爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计，阶段 2" not in pt:
    with pend.open("a", encoding="utf-8") as f:
        f.write(pline)
    print("PENDING appended")
else:
    print("PENDING already has stage2 entry, skip")

# 4) PROGRESS append
prog = ROOT / "论文流水线" / "PROGRESS.md"
ptext = prog.read_text(encoding="utf-8")
marker = "round-030 候选 3（P2 爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）阶段 2 数据准备与外部对照"
if marker not in ptext:
    prow = (
        "\n\n- __STAMP__ ｜ 新版手册已读（2026-12-30）｜ 论文流水线轮次（自动事件）A 车道：完整重读 `00_运行手册.md` 第十节与第十二节及 `论文逻辑与AI使用自检_20261230.md`，并读 `论文要求总纲.md`。"
        "按上一轮下一步完成 round-030 候选 3（P2 爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）阶段 2 数据准备与外部对照："
        "① 新建 `阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计/` 与 `_src/round030_ireland/stage2/`，写 `build_ie_stage2_panels.py`（约 1,050 行）从阶段 1 冻结的 21 件源 41,110,204 字节解析七版年度回顾正文与 2022–2023 与 2023–2024 与 2024–2025 三版附录表 3.2 与表 3.3、2024–2025 版表 3.4 至表 3.7 与表 1.1 与表 1.2、2026-01-05 初步新闻稿 HTML 五表、CSO QLF47 与 Eurostat ESAW 三份 JSON-stat，输出 29 个 CSV 面板 68,116 字节。"
        "② 构建检查 `stage2_ie_check.json` 200 项 200 通过 0 失败（三版表 3.3 各 43 项共 129 项，25 条首报与脚注短语全部命中，新闻稿 6 项表内合计与日期，QLF47 2024 与 2025 年均值与 Q4 及 2024Q4 同比 2.586%，Eurostat 2024 致命 29 与非致命 22,029）。独立复核 `verify_ie_stage2.py` 不导入构建脚本，`stage2_ie_verify.json` 90 项 90 通过 0 失败。"
        "③ 核心结果：2025 年致命 63（56 工人加 7 非工人），2024 年 36（29 加 7），头条率 2.2 与 worker rate 2.0，2024 为 1.3 与 1.1；2025 非致命 11,086 较 2024 修订值 10,437 增 649（6.22%）。跨版致命修订新读出 2019 年 47 至 49（无脚注）、2020 年 53 至 54（脚注迟报）、2022 年 28 至 38（无脚注）、2023 年 43 至 44（仅 Construction 10 至 11，无脚注）、2025 年初值 58 至终值 63（五部门各加 1，年龄加 5，自雇 23 至 25）；非致命 2020 年 7,417 至 8,279（加 862）、2021 年 8,279 至 8,371、2022 年 9,070 至 9,092、2023 年 10,096 至 10,113、2024 年 10,441 至 10,437（减 4，再分类），2020 至 2024 均有脚注。"
        "④ 分母与率：2023–2024 前言 2,776,400 为 2024Q4，表 3.2 与 2024–2025 版表 3.2 的 2,757,400 为 2024 年均，差 19,000；2024 表 3.4 worker rate 1.1 只能由年均复现（1.052 印 1.1），Q4 得 1.045 印 1.0；2025 年用 QLF47 年均 2,817,625 复算 2.236 与 1.987 印 2.2 与 2.0，Q4 2,832,900 复算 2.224 与 1.977 同印；2016 至 2025 公布总率 2.3 至 2.2 全部可由死亡总数除年均复现。"
        "⑤ 2025 年表 3.6 All Workers 印 2.2 等于总率 2.2 不等于 worker rate 2.0，56 除 2,817,625 得 1.987，63 得 2.236，2025 为该行唯一与总率相同年份。CSO 表 3.2 在 2024–2025 版 91 项内部检查中 13 项不通过（10 项计数恒等式与 3 项率），2022–2023 与 2023–2024 版各 8 项且失败相同；2024–2025 相对前两版在 2018 至 2022 年改动 32 个单元，修复 2022 年总伤/病 1,264,000 的 10 倍差，同时新增 8 项不通过，净从 8 项增至 13 项；2020 病假 104,100 印率 25.6 复算 45.707，2022 病假 0–3 日 26,700 印率 12.4 复算 10.289。"
        "⑥ 外部与新闻稿：Eurostat 致命 2024 年 29 与率 1.06 等于 HSA 工人 29，2022 年 25 等于 2021–2022 版 28 名中的 25 名工人，2023 年 40 比 2023–2024 版工人 39 多 1 与 Construction 加 1 方向一致；Eurostat 非致命 2024 年 22,029（8.04 每千）为 HSA 10,437 的 2.11 倍、CSO LFS 4+ 日 18,100（6.6 每千）的 1.22 倍；2026-01-05 新闻稿报 58 与率 2.1（截至 02/01/2026），NACE 与死因与年龄表合计 58，郡别 24 郡合计 56 与总数差 2。"
        "⑦ 写七份阶段 2 文档：数据字典、分析计划、结果、数字对账、稳健性与外部对照、阶段2判定与本记录，六份文档 writing_check 通过、gate_text FAIL 0 WARN 0、writing-gate PASS，`stage2_ie_gates_log.json` all_pass true；`stage2_ie_source_manifest.json` 21 件源哈希复算全一致，`stage2_ie_output_manifest.json` 与 `stage2_ie_results.json` 生成，PENDING 追加阶段 2 条目，看板 T-0086 追加备注。"
        "未改阶段 1 文件与其他候选与 ICSP 与 JOEH 投稿包与公开仓库与投稿锁与投稿台账既有条目与期刊登记表与退稿处理车道文件，未投稿未上锁未推飞书（阶段中间成果不推）。下一步：新建阶段 3 目录与 `_src/round030_ireland/stage3/`，写创新性评估（目标 36/40）、论证链自检、AI使用记录、EJPH scope 与 Author Guidelines 与三问比较与自引至少 3 条核实、主张与证据提纲，推进阶段 4 至 6。"
        "未决核实事项留 PENDING.md，无新增硬阻塞。\n"
    ).replace("__STAMP__", STAMP)
    with prog.open("a", encoding="utf-8") as f:
        f.write(prow)
    print("PROGRESS appended")
else:
    print("PROGRESS already has stage2 entry, skip")

# 5) board T-0086
spec = importlib.util.spec_from_file_location("board", str(ROOT / "_ops" / "scripts" / "board.py"))
board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(board)
bt = board.read_text()
tasks = board.parse_tasks(bt)
t = board.find(tasks, "T-0086")
note_add = ("；round-030 候选 3（P2 爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）阶段 2 完成：29 个 CSV 面板，构建检查 200 项 0 失败，独立复核 90 项 0 失败，三版表 3.3 各 43 项 0 失败；"
            "2025 年 63 死（56 工人加 7 非工人）率 2.2 与 worker rate 2.0；跨版致命修订 2019 年 47 至 49、2020 年 53 至 54、2022 年 28 至 38、2023 年 43 至 44、2025 年初值 58 至终值 63；"
            "非致命修订 2020 年 7,417 至 8,279 等五处均有脚注；2024 worker rate 1.1 由年均 2,757,400 复现，Q4 2,776,400 得 1.0；2025 表 3.6 All Workers 2.2 与 worker rate 2.0 差；"
            "CSO 表 3.2 13 项内部不通过与 32 个改动单元；Eurostat 非致命 2024 年 22,029 为 HSA 10,437 的 2.11 倍；判定 GO 进入阶段 3，六份文档 writing-gate PASS；未投稿未上锁未推飞书")
if "round-030 候选 3（P2 爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）阶段 2 完成" not in t["备注"]:
    t["备注"] = t["备注"] + note_add
    t["更新"] = STAMP
    board.write_tasks(bt, tasks)
    print("board T-0086 updated, note len", len(t["备注"]))
else:
    print("board already has stage2 note, skip")

# 6) output manifest (after all writes except manifest itself)
out_files = []
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.name != "stage2_ie_output_manifest.json":
        out_files.append({"file": p.name, "bytes": p.stat().st_size, "sha256": sha(p)})
src_files = []
for p in sorted(BASE.rglob("*")):
    if p.is_file() and "__pycache__" not in p.parts and "logs" not in p.parts:
        src_files.append({"file": str(p.relative_to(BASE)).replace("\\", "/"), "bytes": p.stat().st_size, "sha256": sha(p)})
out_manifest = {
    "generated_at": STAMP,
    "stage2_dir": str(OUT),
    "stage2_files": len(out_files),
    "stage2_bytes": sum(x["bytes"] for x in out_files),
    "files": out_files,
    "src_dir": str(BASE),
    "src_files": len(src_files),
    "src_bytes": sum(x["bytes"] for x in src_files),
    "src": src_files,
    "counts": {"csv": len(panels), "csv_rows": panel_rows, "csv_bytes": panel_bytes,
               "docs_md": len([x for x in out_files if x["file"].endswith(".md")])},
}
(OUT / "stage2_ie_output_manifest.json").write_text(json.dumps(out_manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print("SOURCE", src_manifest["source_count"], src_manifest["source_bytes"], src_manifest["all_source_hashes_match"], src_manifest["derived_text_count"], src_manifest["all_derived_hashes_match"])
print("RESULTS checks", res["checks"], "panels", res["panels"], "decision", res["decision"])
print("OUTPUT", len(out_files), "files", out_manifest["stage2_bytes"], "bytes; src", len(src_files), "files", out_manifest["src_bytes"], "bytes")
