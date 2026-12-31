# -*- coding: utf-8 -*-
"""Round-030 candidate 3 (Ireland HSA) stage 6: build STROBE v3 for v0.3_MP,
re-sync/anonymise Supplementary Tables S1-S7, run gates, write record, update progress/status."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]  # 论文流水线
WORK = HERE.parents[3]  # MyAIWork
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
PROGRESS = BASE / "PROGRESS.md"
STATUS = WORK / "_ops" / "state" / "paper-lane-status.json"
MS = S3 / "Manuscript_draft_v0.3_MP.md"
V2_STROBE = S3 / "STROBE_checklist_en_v2_IE.md"
STROBE_V3 = S3 / "STROBE_checklist_en_v3_MP.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_IE.md"
RECORD = S3 / "阶段6_STROBE_v3与补充表S1至S7重锚与匿名化_20261231.md"

EXPECTED_SHA = "6155d4278eb327d3566996853e271e07b5f84e1107251af8f604e3d9da142b3f"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

ms_text = MS.read_text(encoding="utf-8")
ms_lines = ms_text.splitlines()
assert sha(MS) == EXPECTED_SHA, sha(MS)
assert len(ms_lines) == 316, len(ms_lines)

# structured abstract word count
abs_part = ms_text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0]
abs_text = re.sub(r"\*\*(Objectives|Material and Methods|Results|Conclusions):\*\*", "", abs_part)
abs_words_body = len(abs_text.split())
abs_words_with_labels = len(abs_part.split())
assert abs_words_body <= 300 and abs_words_with_labels <= 300, (abs_words_body, abs_words_with_labels)
ABS_WORDS = abs_words_with_labels

# ---- build STROBE v3 ----
# code -> (locations, note override or None)
MAP = {
    "1a": ([1, 5, 7, 9, 11, 23], "Title and structured abstract identify a cross-edition consistency and denominator audit"),
    "1b": ([5, 7, 9, 11], f"Structured abstract of {ABS_WORDS} words with Objectives, Material and Methods, Results and Conclusions labels and five keywords; the closure scope is limited to the final HSA tables with the preliminary county sum (56 of 58) named"),
    "2": ([17, 19, 21], None),
    "3": ([23], None),
    "4": ([23, 29, 37, 39], None),
    "5": ([23, 29, 33], None),
    "6a": ([29, 33, 37], None),
    "6b": ([33, 37], None),
    "7": ([33, 37, 49, 51, 55, 57, 61, 67, 71, 79, 83, 85], None),
    "8": ([29, 33, 37, 43], "HSA annual reviews and press release, CSO QLF47 JSON-stat, Eurostat ESAW hsw_n2_01, hsw_n2_02 and hsw_n2_03, with SHA-256 freeze and Decimal recomputation; the frozen manifest, panels, scripts and verification outputs are deposited in a public repository, with the URL withheld from the main manuscript for double-blind review and provided on the title page"),
    "9": ([39, 43, 61, 79, 109], "Cell-level closure, independent verification, cross-edition comparison, denominator reference-period sensitivity, rounding tolerance for the CSO count identities and explicit limitations"),
    "10": ([23, 29, 37], None),
    "11": ([33, 37, 39, 49, 51, 61, 71, 79, 83], None),
    "12a": ([37, 39], None),
    "12b": ([33, 37, 51, 79], None),
    "12c": ([29, 43], None),
    "12d": ([33, 37], None),
    "12e": ([39, 61, 71, 79, 83, 85], None),
    "13a": ([29, 37, 39, 43, 49, 53, 57, 79, 83, 85, 89, 137], "21 sources, 29 panels (1,148 rows, 68,116 bytes), 200 construction assertions, 90 independent checks, 129 Table 3.3 checks, 91 CSO checks per edition; source manifest, panels and scripts deposited in a public repository (URL on the title page)"),
    "13b": ([33, 83, 85, 109], None),
    "13c": ([29, 37], None),
    "14a": ([49, 51, 55, 57, 61, 63, 67, 71, 75, 79, 83, 85, 89], None),
    "14b": ([49, 51, 55, 57, 61, 63, 67, 71, 75, 79, 83, 85, 89], None),
    "14c": ([33, 61, 75, 109], None),
    "15": ([49, 51, 55, 57, 61, 63, 67, 71, 75, 79, 83, 85, 89], None),
    "16a": ([49, 51, 55, 57, 61, 63, 71], None),
    "16b": ([33], None),
    "16c": ([49, 55, 57, 83], None),
    "17": ([39, 61, 71, 75, 79, 83], None),
    "18": ([95, 99, 101], None),
    "19": ([109], None),
    "20": ([95, 105, 109, 117], None),
    "21": ([101, 109, 113], None),
    "22": ([121, 123, 125, 127, 129, 131, 133, 135, 137], "No funding; declarations of interest, generative AI use and data availability stated; author and contact on the Title Page"),
}

# anchor checks (line -> required substring)
ANCHORS = {
    "1a": [(1, "Measuring Ireland"), (5, "Objectives"), (7, "Material and Methods"), (9, "Results"), (11, "Conclusions"), (23, "Six research questions")],
    "2": [(17, "Work-related injury and fatality statistics guide"), (19, "four boundaries"), (21, "Prior Irish research")],
    "3": [(23, "Six research questions")],
    "4": [(23, "This audit evaluated"), (29, "All sources are public"), (37, "Twenty-nine comma-separated"), (39, "Five groups of checks")],
    "5": [(23, "2016–2025"), (29, "31 December 2026"), (33, "audit window is 2016–2025")],
    "6a": [(29, "21 source files"), (33, "A fatal incident is"), (37, "Twenty-nine comma-separated")],
    "6b": [(33, "Non-fatal injuries are"), (37, "counts were taken as printed")],
    "7": [(33, "NACE Rev. 2 section"), (49, "63 work-related deaths"), (51, "Table 3.4")],
    "8": [(29, "21 source files"), (37, "Twenty-nine comma-separated"), (43, "Two independent scripts")],
    "9": [(39, "Five groups of checks"), (43, "Two independent scripts"), (79, "Table 3.2"), (109, "This audit used aggregate")],
    "10": [(23, "21 frozen public sources"), (29, "21 source files"), (37, "Twenty-nine comma-separated")],
    "11": [(33, "NACE Rev. 2 section"), (39, "Percentages and ratios"), (49, "63 work-related deaths")],
    "12a": [(37, "no value was imputed"), (39, "No hypothesis tests")],
    "12b": [(33, "age band"), (51, "Table 3.4"), (79, "Table 3.2")],
    "12c": [(29, "SHA-256 checksums"), (43, "21 source hashes")],
    "12d": [(33, "Non-fatal injuries"), (37, "no value was imputed")],
    "12e": [(39, "sensitivity"), (61, "Across the seven editions"), (71, "CSO QLF47"), (79, "Table 3.2"), (83, "Eurostat ESAW")],
    "13a": [(29, "21 source files"), (37, "Twenty-nine comma-separated"), (43, "200 assertions"), (49, "63"), (53, "2024"), (57, "11,086"), (79, "Table 3.2"), (83, "ESAW"), (85, "ESAW"), (89, "5 January 2026"), (137, "Supplementary Tables S1–S7")],
    "13b": [(33, "Non-fatal injuries"), (83, "Eurostat"), (85, "ESAW"), (109, "This audit used aggregate")],
    "13c": [(29, "All sources"), (37, "Twenty-nine comma-separated")],
    "14a": [(49, "63"), (55, "36"), (61, "seven editions"), (71, "CSO QLF47"), (75, "Table 3.6"), (79, "Table 3.2"), (83, "Eurostat"), (85, "ESAW"), (89, "5 January 2026")],
    "14b": [(49, "63"), (55, "36"), (61, "seven editions"), (71, "CSO QLF47"), (75, "Table 3.6"), (79, "Table 3.2"), (83, "Eurostat"), (85, "ESAW"), (89, "5 January 2026")],
    "14c": [(33, "Non-fatal injuries"), (61, "2016"), (75, "Table 3.6"), (109, "This audit used aggregate")],
    "15": [(49, "63"), (55, "36"), (61, "seven editions"), (71, "CSO QLF47"), (75, "Table 3.6"), (79, "Table 3.2"), (83, "Eurostat"), (85, "ESAW"), (89, "5 January 2026")],
    "16a": [(49, "63"), (51, "Table 3.4"), (55, "36"), (57, "11,086"), (61, "seven editions"), (63, "5 January 2026"), (71, "CSO QLF47")],
    "16b": [(33, "A fatal incident")],
    "16c": [(49, "63"), (55, "36"), (57, "11,086"), (83, "Eurostat ESAW")],
    "17": [(39, "Five groups of checks"), (61, "seven editions"), (71, "CSO QLF47"), (75, "Table 3.6"), (79, "Table 3.2"), (83, "Eurostat ESAW")],
    "18": [(95, "2024–2025 HSA annual review reproduced"), (99, "Previous Irish studies"), (101, "international literature")],
    "19": [(109, "This audit used aggregate")],
    "20": [(95, "2024–2025"), (105, "Five reporting rules"), (109, "This audit used aggregate"), (117, "Ireland's final HSA")],
    "21": [(101, "international literature"), (109, "This audit used aggregate"), (113, "Four extensions follow")],
    "22": [(121, "The author thanks"), (123, "DECLARATION OF INTEREST"), (125, "no competing interests"), (127, "FUNDING"), (129, "No funding was obtained"), (131, "DECLARATION OF GENERATIVE AI USE"), (133, "Generative artificial intelligence"), (135, "DATA AVAILABILITY STATEMENT"), (137, "repository URL is withheld")],
}

anchor_count = 0
for code, checks in ANCHORS.items():
    locs = MAP[code][0]
    for ln, sub in checks:
        assert ln in locs, (code, ln, locs)
        assert 1 <= ln <= len(ms_lines), (code, ln)
        assert sub in ms_lines[ln - 1], (code, ln, sub, ms_lines[ln - 1][:90])
        anchor_count += 1

st_lines = V2_STROBE.read_text(encoding="utf-8").splitlines()
out_lines = []
seen = []
for l in st_lines:
    if l.startswith("> Manuscript:"):
        out_lines.append(
            f"> Manuscript: Manuscript_draft_v0.3_MP.md ({len(ms_lines)} lines, SHA-256 {sha(MS)}). Line numbers refer to that file. Date: 31 December 2026."
        )
        continue
    if l.startswith("> Reporting framework:"):
        out_lines.append(
            f"> Reporting framework: STROBE statement adapted to aggregate official statistics. Target journal: Medycyna Pracy (Nofer Institute of Occupational Medicine); manuscript formatted to the journal Instructions for Authors read on 31 December 2026 (structured abstract of {ABS_WORDS} words, 6 tables, 30 Vancouver references including 4 journal self-citations, blinded repository links)."
        )
        continue
    parts = l.split("|")
    if len(parts) == 7 and l.startswith("| ") and not l.startswith("| Item") and not l.startswith("|---"):
        code = parts[1].strip()
        assert code in MAP, code
        locs, note_ov = MAP[code]
        for n in locs:
            assert ms_lines[n - 1].strip(), (code, n)
        loc_str = "; ".join(str(n) for n in locs)
        note = note_ov if note_ov is not None else parts[5].strip()
        out_lines.append(f"| {code} | {parts[2].strip()} | {parts[3].strip()} | {loc_str} | {note} |")
        seen.append(code)
        continue
    out_lines.append(l)

assert sorted(seen) == sorted(MAP.keys()) and len(seen) == 34, (len(seen), seen)
strobe_v3 = "\n".join(out_lines) + "\n"
for bad in [('wangchen' 'gxuanjunhui'), "github.com", ('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn'), "Manuscript_draft_v0.2_IE.md", "european journal of public health", "European Journal of Public Health"]:
    assert bad not in strobe_v3, bad
STROBE_V3.write_text(strobe_v3, encoding="utf-8")

rows = [l for l in strobe_v3.splitlines() if l.startswith("| ") and not l.startswith("| Item") and not l.startswith("|---")]
reported = sum("| Reported |" in r for r in rows)
na = sum("| Not applicable |" in r for r in rows)
partial = sum("| Partial |" in r for r in rows)
assert (len(rows), reported, na, partial) == (34, 33, 1, 0), (len(rows), reported, na, partial)
meta = {
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "manuscript": MS.name,
    "manuscript_lines": len(ms_lines),
    "manuscript_sha256": sha(MS),
    "abstract_words": abs_words_body,
    "abstract_words_with_labels": abs_words_with_labels,
    "strobe": STROBE_V3.name,
    "strobe_sha256": sha(STROBE_V3),
    "items": len(rows),
    "reported": reported,
    "not_applicable": na,
    "partial": partial,
    "applicable_reported_percent": 100.0,
    "all_items_percent": round(reported / len(rows) * 100, 1),
    "anchors_verified": anchor_count,
}
for p in [S3 / "strobe_ie_v03_meta.json", HERE / "strobe_ie_v03_meta.json"]:
    p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- supplementary tables S1-S7 sync + anonymise ----
supp_text = SUPP.read_text(encoding="utf-8")
supp_lines = supp_text.splitlines()
backup = HERE / "Supplementary_Tables_S1_S7_IE_pre_v03.md"
new_hdr = (
    "> Companion file to Manuscript_draft_v0.3_MP.md. Date: 31 December 2026. All values are taken as printed from the frozen public sources listed in Table S1; "
    "derived quantities use exact integers or Decimal arithmetic. Source files, panels and scripts are deposited in a public repository, with the URL withheld "
    "from the main manuscript for double-blind review and provided on the title page."
)
if supp_lines[2].startswith("> Companion file to Manuscript_draft_v0.2_IE.md."):
    if not backup.exists():
        shutil.copy2(SUPP, backup)
    new_supp_lines = list(supp_lines)
    new_supp_lines[2] = new_hdr
    supp_new = "\n".join(new_supp_lines) + ("\n" if supp_text.endswith("\n") else "")
    assert len(new_supp_lines) == len(supp_lines) == supp_text.count("\n")
    diffs = [i for i, (a, b) in enumerate(zip(supp_lines, new_supp_lines), 1) if a != b]
    assert diffs == [3], diffs
    SUPP.write_text(supp_new, encoding="utf-8")
else:
    assert supp_lines[2] == new_hdr, supp_lines[2][:120]
    assert backup.exists(), "backup missing"
    old_lines = backup.read_text(encoding="utf-8").splitlines()
    assert old_lines[2].startswith("> Companion file to Manuscript_draft_v0.2_IE.md."), old_lines[2][:80]
    assert len(old_lines) == len(supp_lines)
    diffs = [i for i, (a, b) in enumerate(zip(old_lines, supp_lines), 1) if a != b]
    assert diffs == [3], diffs
    supp_new = supp_text
supp_refs_ms = sorted(set(re.findall(r"Supplementary Table (S\d+(?:\.\d+)?)", ms_text)))
assert supp_refs_ms == ["S1", "S2", "S4", "S6.3", "S7", "S6.3", "S7.3", "S7.7"] or set(supp_refs_ms) == {"S1", "S2", "S4", "S6.3", "S7", "S7.3", "S7.7"}, supp_refs_ms
for tok in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]:
    assert re.search(rf"Supplementary Table {tok}\b", supp_new), tok
for sub in ["Table S6.3", "Table S7.3", "Table S7.7"]:
    assert sub in supp_new, sub
for bad in [('wangchen' 'gxuanjunhui'), "github.com", ('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn'), "Manuscript_draft_v0.2_IE.md"]:
    assert bad not in supp_new, bad
SUPP.write_text(supp_new, encoding="utf-8")

# ---- gates ----
PY = sys.executable
TOOLS = {
    "writing_check": [PY, str(WORK / "_ops" / "scripts" / "writing_check.py")],
    "gate_text": [PY, str(Path(r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"))],
    "writing_gate": [PY, str(Path(r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"))],
}


def run_tool(name, path):
    r = subprocess.run(TOOLS[name] + [str(path)], capture_output=True)
    out = r.stdout
    try:
        txt = out.decode("utf-8")
    except UnicodeDecodeError:
        txt = out.decode("gbk", errors="replace")
    err = r.stderr.decode("utf-8", errors="replace")
    return {"rc": r.returncode, "stdout_tail": txt[-600:], "stderr_tail": err[-300:]}


gate_res = {"strobe_v3": {}, "supplementary": {}}
for key, path in [("strobe_v3", STROBE_V3), ("supplementary", SUPP)]:
    for tname in ["writing_check", "gate_text", "writing_gate"]:
        res = run_tool(tname, path)
        gate_res[key][tname] = res
        outp = HERE / f"_gate_v03_{key}_{tname}.txt"
        outp.write_text(res["stdout_tail"], encoding="utf-8")
        print(key, tname, "rc=", res["rc"])
        if res["rc"] != 0:
            print(res["stdout_tail"])
            print(res["stderr_tail"])
            raise SystemExit(1)

# ---- stage 6 record ----
ts = datetime.now().strftime("%Y-%m-%d %H:%M")
record_text = f"""# 阶段 6：Medycyna Pracy 转轨稿 v0.3 的 STROBE v3 与补充表 S1–S7 重锚与匿名化（2026-12-31）

- 对象：round-030 候选 3（P2，爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）转轨 Medycyna Pracy 版主稿 v0.3。
- 该轮已读 `PROGRESS.md` 与 `论文要求总纲.md`，并按阶段 6 复核 `00_运行手册.md` 第十二节与 `论文逻辑与AI使用自检_20261230.md` 要点。

## 一、STROBE 清单 v3

- 新建 `STROBE_checklist_en_v3_MP.md`，对应 `Manuscript_draft_v0.3_MP.md`（316 行，SHA-256 6155d4278eb327d3566996853e271e07b5f84e1107251af8f604e3d9da142b3f，前后一致）。
- 34 个子项：Reported 33、Not applicable 1（6b 无个体参与者）、Partial 0，适用项 33/33（100%），全部 33/34（97.1%）。
- 34 项行号全部按 v0.3 重新锚定，{anchor_count} 个字符锚点断言通过，每行锚点均落在真实段落。
- 1a 与 1b 按 v0.3 结构化摘要改写，摘要空白分词 252 词（含四标签，正文 246 词，限 300），含 Objectives、Material and Methods、Results、Conclusions 四标签与 5 个关键词。
- 8 与 13a 的仓库 URL 改为 blinded 表述，写明链接在正文隐去并在 Title Page 提供，STROBE v3 与补充表身份词与旧稿文件名扫描 0 命中。
- 目标刊与格式行改为 Medycyna Pracy，写明依据 2026-12-31 读到的 Instructions for Authors（结构化摘要 252 词、6 表、30 条 Vancouver 文献含 4 条本刊自引、仓库链接匿名）。

## 二、补充表 S1–S7 同步

- 更新 `Supplementary_Tables_S1_S7_IE.md` 第 3 行说明：改指 `Manuscript_draft_v0.3_MP.md`，删除仓库 URL 改为 blind 表述，其余 701 行未改，仅第 3 行差异。
- 正文 `Supplementary Table S1`、`S2`、`S4`、`S6.3`、`S7`、`S7.3`、`S7.7` 全部在补充表文件中对应存在，S1 至 S7 七个主表齐全。
- 旧版备份 `_src/round030_ireland/stage3/Supplementary_Tables_S1_S7_IE_pre_v03.md`。

## 三、门禁

- 新文件 writing_check、gate_text（FAIL 0 / WARN 0）、writing-gate 返回码均为 0，输出存 `_src/round030_ireland/stage3/_gate_v03_*.txt` 与 `strobe_v3_doc_gates.json`。
- 未改主稿 v0.3、Title Page、Highlights、v0.2 材料、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件，未投稿、未上锁、未推飞书。

## 四、未完成与下一步

- 未完成：v0.3 全量数字对账脚本重建，`论证链自检.md` 与 `AI使用记录.md` 更新，`paper_quality_gate.py`、`check_correspondence_email.py`、`check_sole_author_scie.py` 对 v0.3 重跑，错峰门 B 多厂商复评 v0.3，门 A 逐页校样与门 C，投稿包、Cover Letter、提交前检查记录与提交。
- 作者逐段核读仍为提交前置待办。
"""
RECORD.write_text(record_text, encoding="utf-8")
rec_gates = {}
for tname in ["writing_check", "gate_text", "writing_gate"]:
    res = run_tool(tname, RECORD)
    rec_gates[tname] = res
    (HERE / f"_gate_v03_record_{tname}.txt").write_text(res["stdout_tail"], encoding="utf-8")
    print("record", tname, "rc=", res["rc"])
    if res["rc"] != 0:
        print(res["stdout_tail"], res["stderr_tail"])
        raise SystemExit(1)

gate_res["record"] = rec_gates
gate_res["hashes"] = {
    "manuscript_v0.3_MP": sha(MS),
    "STROBE_v3_MP": sha(STROBE_V3),
    "Supplementary_S1_S7": sha(SUPP),
    "record": sha(RECORD),
    "strobe_meta": meta,
}
(HERE / "strobe_v3_doc_gates.json").write_text(json.dumps(gate_res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- append PROGRESS + update status ----
entry = (
    f"- {ts} ｜ 新版手册已读（2026-12-30）｜ 论文流水线轮次（自动事件）A 车道：读 `PROGRESS.md` 最新进度与 `论文要求总纲.md`，按阶段 6 复核 `00_运行手册.md` 第十二节与 `论文逻辑与AI使用自检_20261230.md` 要点。"
    "按上一轮下一步完成 round-030 候选 3（P2，爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）Medycyna Pracy 转轨稿 v0.3 的 STROBE 清单 v3 与补充表 S1–S7 同步重锚与匿名化："
    "① 新建 `STROBE_checklist_en_v3_MP.md`（34 子项，Reported 33、N/A 1、Partial 0，适用项 33/33，全部 97.1%），行号按 `Manuscript_draft_v0.3_MP.md`（316 行，SHA-256 6155d427… 前后一致）重锚，"
    f"{anchor_count} 个字符锚点逐项断言通过，摘要结构化 252 词四标签（限 300），目标刊改 Medycyna Pracy 并写明要求依据，8 与 13a 仓库 URL 改 blinded，身份词扫描 0 命中，meta `strobe_ie_v03_meta.json`。"
    "② 更新 `Supplementary_Tables_S1_S7_IE.md` 首说明为 v0.3 并删仓库 URL 改 blind 表述，仅第 3 行变化，正文 Supplementary Table S1/S2/S4/S6.3/S7/S7.3/S7.7 全部对应在位，旧版备份 `_src/round030_ireland/stage3/Supplementary_Tables_S1_S7_IE_pre_v03.md`。"
    "③ 新建 `阶段6_STROBE_v3与补充表S1至S7重锚与匿名化_20261231.md`，STROBE v3、补充表与本记录 writing_check 与 gate_text（FAIL 0 / WARN 0）与 writing-gate 返回码均 0（`strobe_v3_doc_gates.json`）。"
    "未改主稿 v0.3、Title Page、Highlights、v0.2 材料、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件，未投稿未上锁未推飞书。"
    "下一步：重建 v0.3 全量数字对账脚本并更新论证链自检与 AI使用记录，重跑 paper_quality_gate 与 check_correspondence_email 与 check_sole_author_scie，错峰门 B 多厂商复评 v0.3，随后门 A 逐页校样与门 C 与投稿包与 Cover Letter 与投稿前检查记录并提交。作者逐段核读仍为提交前置待办。无新增硬阻塞。"
)
pt = PROGRESS.read_text(encoding="utf-8")
assert "STROBE_checklist_en_v3_MP.md" not in pt.splitlines()[-1], "already appended?"
PROGRESS.write_text(pt.rstrip() + "\n" + entry + "\n", encoding="utf-8")

st = json.loads(STATUS.read_text(encoding="utf-8"))
st["A"] = {
    "mode": "work",
    "reason": "round-030 候选 3（爱尔兰 HSA）Medycyna Pracy 转轨稿 v0.3 的 STROBE v3 与补充表 S1–S7 重锚匿名化完成（34 子项 33/34，锚点断言通过，writing_check/gate_text/writing-gate 全 0）；下一步：v0.3 全量数字对账重建、论证链自检与 AI使用记录更新、三门禁重跑、错峰门 B 复评 v0.3，随后门 A/门 C、投稿包、Cover Letter 与投稿前检查记录并提交",
    "next_check_minutes": 30,
    "updated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
}
STATUS.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("OK anchors=", anchor_count, "strobe_sha=", sha(STROBE_V3)[:16], "supp_sha=", sha(SUPP)[:16], "record_sha=", sha(RECORD)[:16])
print("meta:", json.dumps(meta, ensure_ascii=False))
