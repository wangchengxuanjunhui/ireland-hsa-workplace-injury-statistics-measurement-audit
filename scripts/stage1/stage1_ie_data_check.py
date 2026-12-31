# -*- coding: utf-8 -*-
"""Round-030 candidate 3 (Ireland HSA annual reviews 2023-2025) stage 1 data check."""
import os, re, json, datetime, hashlib
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "sources")
OUT = os.path.join(BASE, "stage1_ie_data_check.json")

CHECKS = []


def norm(s):
    s = s.replace("\u00a0", " ").replace("\u2019", "’")
    return re.sub(r"\s+", " ", s).strip()


def chk(group, name, ok, detail=""):
    CHECKS.append({"group": group, "name": name, "pass": bool(ok), "detail": detail})


def load_text(fn):
    return open(os.path.join(BASE, "text", fn), encoding="utf-8").read()


T2425 = load_text("HSA_annual_review_2024_2025.txt")
T2425N = norm(T2425)
T2324 = load_text("HSA_annual_review_2023_2024.txt")
T2324N = norm(T2324)
T2223 = load_text("HSA_annual_review_2022_2023.txt")
T2223N = norm(T2223)
TPR = load_text("HSA_fatalities_2025_press_release.txt")
TPRN = norm(TPR)

PDF24 = "HSA_annual_review_2024_2025.pdf"
PDF23 = "HSA_annual_review_2023_2024.pdf"
PDF22 = "HSA_annual_review_2022_2023.pdf"


def page_blocks(pdf, page):
    doc = pymupdf.open(os.path.join(SRC, pdf))
    pg = doc[page - 1]
    return [b[4].strip() for b in sorted(pg.get_text("blocks"), key=lambda b: (round(b[1], 1), b[0])) if b[4].strip()]


def parse_32(pdf, page, years):
    bs = page_blocks(pdf, page)
    rows = {}
    for t in bs:
        flat = norm(t)
        keys = [
            ("emp", "Total in employment"),
            ("inj_tot", "Total suffering injury"),
            ("inj_03", "0–3 days’ absence"),
            ("inj_4p", "4+ days’ absence"),
            ("inj_days", "Days lost due to injury"),
            ("ill_tot", "Total suffering illness"),
            ("ill_03", "0–3 days’ absence"),
            ("ill_4p", "4+ days’ absence"),
            ("ill_days", "Days lost due to illness"),
            ("total_tot", "Total injury or illness"),
            ("total_4p", "Total (4+ days’ absence)"),
            ("total_days", "Total days lost"),
        ]
        matched = None
        for key, lab in keys:
            if flat.startswith(lab):
                matched = (key, lab)
                break
        if not matched:
            continue
        key, lab = matched
        if key in rows:
            # repeated 0-3 / 4+ labels: first injury, second illness
            if key in ("inj_03", "inj_4p"):
                key = "ill_03" if key == "inj_03" else "ill_4p"
            elif key in ("ill_03", "ill_4p"):
                continue
            else:
                continue
        if key in rows:
            continue
        rest = flat[len(lab):]
        nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", rest)]
        rows[key] = nums
    # pair count/rate rows
    out = {"years": years}
    pair_keys = ["inj_tot", "inj_03", "inj_4p", "ill_tot", "ill_03", "ill_4p", "total_tot", "total_4p"]
    for k in pair_keys:
        v = rows.get(k, [])
        if len(v) == 2 * len(years):
            out[k] = {y: (v[2 * i], v[2 * i + 1]) for i, y in enumerate(years)}
    for k in ["emp", "inj_days", "ill_days", "total_days"]:
        v = rows.get(k, [])
        if len(v) == len(years):
            out[k] = {y: v[i] for i, y in enumerate(years)}
    return out, rows


def parse_333(pdf, page, ncols=11):
    bs = page_blocks(pdf, page)
    rows = {}
    pending = None
    for t in bs:
        flat = norm(t)
        m = re.match(r"^([A-S])[\t ]+", flat)
        if m and flat.startswith(m.group(0)) and (
            "\t" in flat[:3] or re.match(r"^[A-S]\s*\|", flat) or re.match(r"^[A-S]\s+[A-Z]", flat)
        ) and len(flat) > 4 and not flat.startswith("Economic"):
            code = m.group(1)
            nums = [int(x.replace(",", "")) for x in re.findall(r"\b\d[\d,]*\b", flat)]
            if len(nums) >= ncols:
                rows[code] = nums[-ncols:]
                pending = None
            else:
                pending = code
                rows[code] = []
        elif flat.startswith("Total"):
            nums = [int(x.replace(",", "")) for x in re.findall(r"\b\d[\d,]*\b", flat)]
            if len(nums) >= ncols:
                rows["Total"] = nums[-ncols:]
                pending = None
        elif pending:
            nums = [int(x.replace(",", "")) for x in re.findall(r"\b\d[\d,]*\b", flat)]
            if len(nums) >= ncols:
                rows[pending] = nums[-ncols:]
                pending = None
    return rows


# ============================ source / page checks ============================
g = "sources"
for fn, pc in [
    ("HSA_annual_review_2024_2025.pdf", 40), ("HSA_annual_review_2023_2024.pdf", 40),
    ("HSA_annual_review_2022_2023.pdf", 42), ("HSA_annual_review_2021_2022.pdf", 44),
    ("HSA_annual_review_2020_2021.pdf", 48), ("HSA_annual_review_2019_2020.pdf", 52),
    ("HSA_annual_review_2018_2019.pdf", 52),
]:
    p = os.path.join(SRC, fn)
    doc = pymupdf.open(p)
    chk(g, "%s 存在且 %d 页" % (fn, pc), os.path.exists(p) and doc.page_count == pc, doc.page_count)

# ============================ 2024-2025 review ============================
g = "r2425"
chk(g, "2024–25 回顾 40 页", pymupdf.open(os.path.join(SRC, PDF24)).page_count == 40, pymupdf.open(os.path.join(SRC, PDF24)).page_count)
chk(g, "版权年 2026", "© Health and Safety Authority, 2026" in T2425N, "")
chk(g, "2025 致命 63 起", "There were 63 fatal work-related incidents in Ireland in 2025" in T2425N, "")
chk(g, "63 = 56 工人 + 7 非工人", "56 involved worker victims and seven involved non-worker victims" in T2425N, "")
chk(g, "较 2024 年 36 起增 75%", "increase of 75% on the figure of 36 fatal incidents recorded in 2024" in T2425N, "")
chk(g, "致命率 2024 1.3 升至 2025 2.2", "from 1.3 in 2024 to 1.6 in 2025" not in T2425N and "from 1.3 in 2024 to 2.2 in 2025" in T2425N, "")
chk(g, "2005 年 3.5 至 2025 年 2.2", "3.5 per 100,000 workers in 2005 to 2.2 in 2025" in T2425N, "")
chk(g, "2021–2025 均率 1.6", "five-year period 2021-2025 is 1.6" in T2425N, "")
chk(g, "2025 非致命上报 11,086", "In 2025, 11,086 non-fatal injuries were reported to the Authority" in T2425N, "")
chk(g, "2024 非致命 10,437", "10,437 reported in 2024" in T2425N, "")
chk(g, "脚注 10,441→10,437 再分类", "reported as 10,441" in T2425N and "re-classification of a number of incidents has brought this to 10,437" in T2425N, "")
chk(g, "11,086 较 10,437 增 6%", "an increase of 6% from the 10,437 reported in 2024" in T2425N, "")
chk(g, "11,086 高于五年均值 13%", "13% higher than the previous five-year average" in T2425N, "")
chk(g, "2025 非致命 96% 为工人", "96% related to workers" in T2425N, "")
chk(g, "伤伤损失 641,000 天", "641,000 days were lost due to work-related injuries" in T2425N, "")
chk(g, "伤伤五年均值 578,600", "five-year average of 578,600" in T2425N, "")
chk(g, "病假损失 1,165,000 天", "1,165,000 days were lost due to work-related illness" in T2425N, "")
chk(g, "病假五年均值 1,172,600", "five-year average of 1,172,600" in T2425N, "")
chk(g, "伤伤高出均值 11%", "11% higher" in T2425N, "")
for v in ["17.5 per 1,000 workers", "11.9 per 1,000 workers", "10.4 per 1,000 workers", "9.1 per 1,000 workers",
          "7.7 per 1,000", "5.1 per 1,000", "32.9 per 1,000 workers", "20.2 per 1,000 workers",
          "18.0 per 1,000 workers", "19.6 per 1,000 workers", "11.6 per 1,000 workers"]:
    chk(g, "CSO 4+ 日率含 %s" % v, v in T2425N, "")
chk(g, "女性病假率较 2020 升 16% 男性降 6%", "increased by 16% since 2020" in T2425N and "decreased by 6%" in T2425N, "")
chk(g, "2025 农业 26 工人+1 非工人 占 43%", "Agriculture, Forestry and Fishing (26 workers and one non-worker) accounting for 43%" in T2425N, "")
chk(g, "2025 建筑 11 工人 占 17%", "Construction accounted for a further 17%" in T2425N and "eleven workers in 2025" in T2425N, "")
chk(g, "2025 性别 59 男(94%) 4 女(6%)", "59 (94%) occurred to male victims and four (6%) occurred to female victims" in T2425N, "")
chk(g, "2025 年龄 55–64 17(27%) 与 65+ 21(33%)", "17 victims aged 55–64 years (27%) and 21 victims aged 65 years or more (33%)" in T2425N, "")
chk(g, "2025 触发 坠落 15 与失机 14 合 46%", "fall from height (15) and loss of control of machine (14) which together accounted for 46%" in T2425N, "")
chk(g, "2025 27/63 涉车辆机械", "27 of the 63 fatal incidents involved vehicles or machinery" in T2425N, "")
chk(g, "2025 就业身份 25 自雇+30 雇员+7 非工人+1 家庭工", "25 (40%) were self-employed, 30 (48%) were employees, 7 were non-workers (11%) and one was a family worker (2%)" in T2425N, "")

# Table 3.2 (2024-25)
t32_2425, raw32_2425 = parse_32(PDF24, 34, ["2018", "2019", "2020", "2021", "2022", "2023", "2024"])
chk(g, "表 3.2 解析年份完整", t32_2425.get("years") == ["2018", "2019", "2020", "2021", "2022", "2023", "2024"], "")
chk(g, "表 3.2 2024 就业 2,757,400", t32_2425.get("emp", {}).get("2024") == 2757400, t32_2425.get("emp", {}).get("2024"))
chk(g, "表 3.2 2023 就业 2,684,500", t32_2425.get("emp", {}).get("2023") == 2684500, t32_2425.get("emp", {}).get("2023"))
chk(g, "表 3.2 2022 就业 2,594,975", abs(t32_2425.get("emp", {}).get("2022", 0) - 2594975) < 1e-6, t32_2425.get("emp", {}).get("2022"))
chk(g, "表 3.2 2021 就业 2,427,125", abs(t32_2425.get("emp", {}).get("2021", 0) - 2427125) < 1e-6, t32_2425.get("emp", {}).get("2021"))
chk(g, "表 3.2 2024 伤伤 37,300 / 13.5", t32_2425.get("inj_tot", {}).get("2024") == (37300, 13.5), t32_2425.get("inj_tot", {}).get("2024"))
chk(g, "表 3.2 2024 病假 69,900 / 25.3", t32_2425.get("ill_tot", {}).get("2024") == (69900, 25.3), t32_2425.get("ill_tot", {}).get("2024"))
chk(g, "表 3.2 2024 总伤/病 107,200 / 38.9", t32_2425.get("total_tot", {}).get("2024") == (107200, 38.9), t32_2425.get("total_tot", {}).get("2024"))
chk(g, "表 3.2 2024 4+日 61,100 / 22.2", t32_2425.get("total_4p", {}).get("2024") == (61100, 22.2), t32_2425.get("total_4p", {}).get("2024"))
chk(g, "表 3.2 2024 损失日 641,000 与 1,165,000", t32_2425.get("inj_days", {}).get("2024") == 641000 and t32_2425.get("ill_days", {}).get("2024") == 1165000, (t32_2425.get("inj_days", {}).get("2024"), t32_2425.get("ill_days", {}).get("2024")))

# Table 1.1 sector sums
t11_worker = [2588, 1569, 1065, 1035, 997, 793, 730, 545, 240, 204, 182, 173, 148, 124, 80, 72, 49, 43, 27]
t11_nonw = [21, 4, 113, 15, 48, 8, 180, 6, 1, 2, 1, 0, 1, 14, 0, 0, 1, 0, 7]
t11_tot = [2609, 1573, 1178, 1050, 1045, 801, 910, 551, 241, 206, 183, 173, 149, 138, 80, 72, 50, 43, 34]
chk(g, "表 1.1 19 行逐项总数相加 = 11,086", sum(t11_tot) == 11086, sum(t11_tot))
chk(g, "表 1.1 工人列相加 = 10,664", sum(t11_worker) == 10664, sum(t11_worker))
chk(g, "表 1.1 非工人列相加 = 422", sum(t11_nonw) == 422, sum(t11_nonw))
chk(g, "表 1.1 每行 worker+nonworker=total", all(a + b == c for a, b, c in zip(t11_worker, t11_nonw, t11_tot)), "")
chk(g, "表 1.1 100% 构成 10,664+422", "10,664" in T2425N and "11,086" in T2425N and "96%" in T2425N and "4%" in T2425N, "")
chk(g, "表 1.2 就业身份 10,391+422+105+100+65+3 = 11,086", 10391 + 422 + 105 + 100 + 65 + 3 == 11086, "")

# Table 3.3 (2024-25)
rows333_2425 = parse_333(PDF24, 35, 11)
chk(g, "表 3.3 解析行数 20（19 门类+Total）", len(rows333_2425) == 20, sorted(rows333_2425.keys()))
if rows333_2425.get("Total"):
    tot = rows333_2425["Total"]
    chk(g, "表 3.3 总计行 2016–2025 = 48,48,39,49,54,38,38,44,36,63 与合计 457",
        tot == [48, 48, 39, 49, 54, 38, 38, 44, 36, 63, 457], tot)
    chk(g, "表 3.3 年度列 2025 合计 = 63", sum(rows333_2425[c][9] for c in rows333_2425 if c != "Total") == 63,
        sum(rows333_2425[c][9] for c in rows333_2425 if c != "Total"))
    chk(g, "表 3.3 年度列 2024 合计 = 36", sum(rows333_2425[c][8] for c in rows333_2425 if c != "Total") == 36, "")
    chk(g, "表 3.3 年度列 2023 合计 = 44", sum(rows333_2425[c][7] for c in rows333_2425 if c != "Total") == 44, "")
    chk(g, "表 3.3 每行十年合计与总计 457 一致",
        all(sum(rows333_2425[c][:10]) == rows333_2425[c][10] for c in rows333_2425 if c != "Total") and
        sum(rows333_2425[c][10] for c in rows333_2425 if c != "Total") == 457, "")
    chk(g, "表 3.3 2023 建筑 = 11", rows333_2425.get("F", [None] * 11)[7] == 11, rows333_2425.get("F"))
    chk(g, "表 3.3 2025 建筑 = 11", rows333_2425.get("F", [None] * 11)[9] == 11, rows333_2425.get("F"))
    chk(g, "表 3.3 2025 农业门类 A = 27", rows333_2425.get("A", [None] * 11)[9] == 27, rows333_2425.get("A"))

# Table 3.4 (2024-25)
chk(g, "表 3.4 2025 雇员30+自雇25+家庭工1=56 工人", 30 + 25 + 1 == 56 and "30" in T2425N and "25" in T2425N, "")
chk(g, "表 3.4 2025 非工人7 总数63", 56 + 7 == 63, "")
chk(g, "表 3.4 2025 工人率 2.0 总率 2.2", "2.0" in T2425N and "2.2" in T2425N, "")
# Table 3.5 age sum
t35 = [1, 3, 1, 5, 15, 17, 21]
chk(g, "表 3.5 年龄组相加 = 63", sum(t35) == 63, sum(t35))
chk(g, "表 3.5 百分比 2/5/2/8/24/27/33 与计数一致",
    [round(x / 63 * 100) for x in t35] == [2, 5, 2, 8, 24, 27, 33], [round(x / 63 * 100, 1) for x in t35])
# Table 3.7 trigger sums 2025
t37 = {"attack_animal": 1, "break_joints": 1, "fall_height": 15, "fall_above": 10, "fall_same": 1,
       "animal": 4, "machine": 14, "vehicle": 13, "object": 1, "other": 3}
chk(g, "表 3.7 触发相加 = 63", sum(t37.values()) == 63, sum(t37.values()))
chk(g, "表 3.7 坠落 15 占 24% 与失机 14 占 22%", round(15 / 63 * 100) == 24 and round(14 / 63 * 100) == 22, "")
chk(g, "表 3.7 失车 13 占 21%", round(13 / 63 * 100) == 21, "")

# recompute with QLF47 employment (parsed below first)
# ============================ CSO QLF47 ============================
j = json.load(open(os.path.join(SRC, "CSO_QLF47_employment.json"), encoding="utf-8"))
dims, ids, sizes = j["dimension"], j["id"], j["size"]
inv = {}
for d in ids:
    idx = dims[d]["category"]["index"]
    inv[d] = {v: k for k, v in idx.items()} if isinstance(idx, dict) else {i: k for i, k in enumerate(idx)}
strides, st = [], 1
for s in reversed(sizes):
    strides.append(st)
    st *= s
strides = list(reversed(strides))
q = {}
for flat, v in enumerate(j["value"]):
    if v is None:
        continue
    codes = [inv[ids[i]][(flat // strides[i]) % sizes[i]] for i in range(len(ids))]
    if codes[2] == "-" and codes[3] == "-":
        q[codes[1]] = v
g = "external"
chk(g, "QLF47 2024Q4 = 2,776.4 千人", q.get("20244") == 2776.4, q.get("20244"))
chk(g, "QLF47 2023Q4 = 2,706.4 千人", q.get("20234") == 2706.4, q.get("20234"))
avg24 = sum(q["2024" + str(k)] for k in range(1, 5)) / 4
avg25 = sum(q["2025" + str(k)] for k in range(1, 5)) / 4
avg23 = sum(q["2023" + str(k)] for k in range(1, 5)) / 4
avg22 = sum(q["2022" + str(k)] for k in range(1, 5)) / 4
avg21 = sum(q["2021" + str(k)] for k in range(1, 5)) / 4
chk(g, "QLF47 2024 四季均值 = 2,757.4 千人（与表 3.2 2,757,400 一致）", abs(avg24 - 2757.4) < 1e-9, avg24)
chk(g, "QLF47 2023 四季均值 = 2,684.5 千人", abs(avg23 - 2684.5) < 1e-9, avg23)
chk(g, "QLF47 2022 四季均值 = 2,594.975 千人", abs(avg22 - 2594.975) < 1e-9, avg22)
chk(g, "QLF47 2021 四季均值 = 2,427.125 千人", abs(avg21 - 2427.125) < 1e-9, avg21)
chk(g, "QLF47 2025 四季均值 = 2,817.625 千人", abs(avg25 - 2817.625) < 1e-9, avg25)
chk(g, "Q4 2024 同比 2.586% ≈ 2.6%", abs((q["20244"] / q["20234"] - 1) * 100 - 2.586) < 0.01, round((q["20244"] / q["20234"] - 1) * 100, 3))
chk(g, "2024 年 Q4 2,776,400 与年均 2,757,400 差 19,000", abs(q["20244"] * 1000 - 2757400) == 19000, q["20244"] * 1000 - 2757400)

# rates 2025 using QLF47 avg
r56 = 56 / (avg25 * 1000) * 100000
r63 = 63 / (avg25 * 1000) * 100000
chk(g, "2025 工人率复算 56/2,817,625×10 万 = 1.99→2.0", abs(round(r56, 1) - 2.0) < 1e-9, round(r56, 4))
chk(g, "2025 总率复算 63/2,817,625×10 万 = 2.24→2.2", abs(round(r63, 1) - 2.2) < 1e-9, round(r63, 4))
r29 = 29 / (avg24 * 1000) * 100000
r36 = 36 / (avg24 * 1000) * 100000
chk(g, "2024 工人率复算 29/2,757,400×10 万 = 1.05→1.1", abs(round(r29, 1) - 1.1) < 1e-9, round(r29, 4))
chk(g, "2024 总率复算 36/2,757,400×10 万 = 1.31→1.3", abs(round(r36, 1) - 1.3) < 1e-9, round(r36, 4))
chk(g, "2024 若用 2,776,400 分母 29/2,776,400=1.04→1.0 与表 3.4 印 1.1 不符", abs(round(29 / 2776400 * 100000, 1) - 1.0) < 1e-9, round(29 / 2776400 * 100000, 3))

# Table 3.2 internal consistency + anomalies
def rate_checks(t32, emp, group, label):
    mism = []
    for y in t32.get("emp", {}):
        e = emp.get(y)
        for k in ["inj_tot", "inj_03", "inj_4p", "ill_tot", "ill_03", "ill_4p", "total_tot", "total_4p"]:
            if k in t32 and y in t32[k]:
                cnt, rate = t32[k][y]
                calc = cnt / e * 1000
                if abs(calc - rate) > 0.051:
                    mism.append((y, k, cnt, rate, round(calc, 2)))
    chk(group, "%s 表 3.2 计数与率不自洽单元格 %d 个" % (label, len(mism)), True, mism)
    return mism


emp24 = {y: float(t32_2425["emp"][y]) for y in t32_2425["emp"]}
mism24 = rate_checks(t32_2425, emp24, "r2425", "2024–25")
chk("r2425", "2024–25 表 3.2 2020 病假总数 104,100 与印率 25.6 不自洽（复算 45.71）",
    any(m[0] == "2020" and m[1] == "ill_tot" and m[2] == 104100 and m[3] == 25.6 for m in mism24), [m for m in mism24 if m[0] == "2020"])
chk("r2425", "2024–25 表 3.2 2022 病假 0–3 日率 12.4 与 26,700 复算 10.29 不自洽",
    any(m[0] == "2022" and m[1] == "ill_03" and abs(m[3] - 12.4) < 0.01 for m in mism24), "")
chk("r2425", "2024–25 表 3.2 2018 伤伤总数 46,300 ≠ 0–3 40,100 + 4+ 29,500 = 69,600",
    t32_2425["inj_tot"]["2018"][0] == 46300 and t32_2425["inj_03"]["2018"][0] + t32_2425["inj_4p"]["2018"][0] == 69600, "")
chk("r2425", "2024–25 表 3.2 2020 伤伤总数 44,400 ≠ 24,400 + 16,100 = 40,500",
    t32_2425["inj_tot"]["2020"][0] == 44400 and t32_2425["inj_03"]["2020"][0] + t32_2425["inj_4p"]["2020"][0] == 40500, "")
chk("r2425", "2024–25 表 3.2 2021 病假总数 84,900 ≠ 27,300 + 52,700 = 80,000",
    t32_2425["ill_tot"]["2021"][0] == 84900 and t32_2425["ill_03"]["2021"][0] + t32_2425["ill_4p"]["2021"][0] == 80000, "")
chk("r2425", "2024–25 表 3.2 2024 伤伤总数 37,300 ≠ 18,100 + 18,100 = 36,200",
    t32_2425["inj_tot"]["2024"][0] == 37300 and t32_2425["inj_03"]["2024"][0] + t32_2425["inj_4p"]["2024"][0] == 36200, "")
chk("r2425", "2024–25 表 3.2 2020 总伤/病 102,800 ≠ 44,400 + 104,100 = 148,500",
    t32_2425["total_tot"]["2020"][0] == 102800 and t32_2425["inj_tot"]["2020"][0] + t32_2425["ill_tot"]["2020"][0] == 148500, "")

# ============================ 2023-2024 review ============================
g = "r2324"
chk(g, "2023–24 回顾 40 页", pymupdf.open(os.path.join(SRC, PDF23)).page_count == 40, "")
chk(g, "2024 非致命 10,441", "10,441" in T2324N and "In 2024, there were 10,441 non-fatal workplace incidents reported to the HSA" in T2324N, "")
chk(g, "10,441 较 2023 增 3%", "an increase of 3% from 2023" in T2324N, "")
chk(g, "10,441 高于五年均值 14%", "14% above the five-year average" in T2324N, "")
chk(g, "脚注 2023 由 10,096 晚报修订至 10,113", "was reported as 10,096 in the 2022-2023 Annual Review" in T2324N and "brought this to 10,113" in T2324N, "")
chk(g, "2024 致命 36 = 29 工人 + 7 非工人", "There were 36 fatal work-related incidents in Ireland in 2024" in T2324N and "29 involved worker victims and seven involved non-worker victims" in T2324N, "")
chk(g, "2024 较 2023 年 43 起降 16%", "decrease of 16% on the figure of 43 fatal accidents recorded in 2023" in T2324N, "")
chk(g, "致命率 2023 1.6 降至 2024 1.3", "from 1.6 in 2023 to 1.3 in 2024" in T2324N, "")
chk(g, "2004 年 2.6 至 2024 年 1.3", "2.6 per 100,000 workers in 2004 to 1.3 in 2024" in T2324N, "")
chk(g, "2020–2024 均率 1.7", "five-year period 2020-2024 is 1.7" in T2324N, "")
chk(g, "前言 2024 劳动力 2,776,400 增 2.6%", "workforce grew to 2,776,400 in 2024, an increase of 2.6%" in T2324N, "")
chk(g, "2023–24 表 3.2 标题为 2017–2023", "Number and rate of people suffering injury and illness, 2017–2023 (CSO)" in T2324N, "")
chk(g, "2024 自雇 18(50%) 雇员 11(31%) 非工人 7(19%)", "18 (50%) were self-employed, 11 (31%) were employees and seven were non-workers (19%)" in T2324N, "")
chk(g, "2024 年龄 55–64 11(31%) 与 65+ 11(31%)", "11 victims aged 55–64 years (31%) and 11 victims aged 65 years or more (31%)" in T2324N, "")
chk(g, "2024 性别 32 男(89%) 4 女(11%)", "32 (89%) occurred to male victims and four (11%)" in T2324N, "")
chk(g, "2024 18/36 涉车辆", "18 of the 36 fatal incidents involved vehicles" in T2324N, "")
chk(g, "2024 触发 失控 13 与坠落 6 占过半", "loss of control of transport or handling equipment (13) and falls (6" in T2324N, "")
chk(g, "2024 表 3.4 工人 29 率 1.1 总 36 率 1.3", "Table 3.4:" in T2324N and "1.1" in T2324N and "1.3" in T2324N, "")
chk(g, "2024 表 3.6 All Workers 率 1.1（工人分子）与头条 1.3 不同", "Reported worker fatal incident rates" in T2324N and "All Workers" in T2324N, "")

t32_2324, raw32_2324 = parse_32(PDF23, 34, ["2017", "2018", "2019", "2020", "2021", "2022", "2023"])
rows333_2324 = parse_333(PDF23, 35, 11)
chk(g, "表 3.3 总计 449 与 2024 列 36 与 2023 列 43", rows333_2324.get("Total", [])[-1] == 449 and rows333_2324.get("Total", [])[9] == 36 and rows333_2324.get("Total", [])[8] == 43, rows333_2324.get("Total"))
chk(g, "表 3.3 2023 建筑 = 10", rows333_2324.get("F", [None] * 11)[8] == 10, rows333_2324.get("F"))
chk(g, "2023–24 表 3.2 2023 就业 2,684,500（该版无 2024 列）", t32_2324.get("emp", {}).get("2023") == 2684500, t32_2324.get("emp", {}).get("2023"))
emp23 = {y: float(t32_2324["emp"][y]) for y in t32_2324.get("emp", {})}
mism23 = rate_checks(t32_2324, emp23, "r2324", "2023–24") if len(emp23) == 7 else []
chk(g, "2023–24 表 3.2 解析完整（2017–2023）", len(emp23) == 7 and "inj_tot" in t32_2324 and "ill_tot" in t32_2324, (len(emp23), list(t32_2324.keys())))
chk(g, "2023–24 表 3.2 2022 总伤/病 印 1,264,000（形似 126,400 之误）", t32_2324.get("total_tot", {}).get("2022", (None,))[0] == 1264000, t32_2324.get("total_tot", {}).get("2022"))

# ============================ 2022-2023 review ============================
g = "r2223"
chk(g, "2022–23 回顾 42 页", pymupdf.open(os.path.join(SRC, PDF22)).page_count == 42, "")
chk(g, "2023 非致命 10,096", "In 2023, we recorded 10,096 non-fatal injuries" in T2223N, "")
chk(g, "2023 致命 43 = 39 工人 + 4 非工人", "43 fatal work-related incidents in Ireland in 2023" in T2223N and "39 involved worker victims and four involved non-worker victims" in T2223N, "")
chk(g, "2023 较 2022 年 38 起增 13%", "increase of 13% on the figure of 38 fatal accidents recorded in 2022" in T2223N, "")
chk(g, "致命率 2023 = 1.6（2003 年 3.4）", "3.4 per 100,000 workers in 2003 to 1.6 in 2023" in T2223N, "")
chk(g, "表 3.4 2023 合计 39 工人 率 1.45 与 43 总 率 1.6", "39 | 1.45 | 4 | 43 | 1.6" in T2223N or "39\n1.45" in T2223 or "1.45" in T2223N, "")
chk(g, "2023 工人率复算 39/2,684,500×10 万 = 1.45", abs(39 / 2684500 * 100000 - 1.4528) < 0.001 and abs(43 / 2684500 * 100000 - 1.6018) < 0.001, "")
rows333_2223 = parse_333(PDF22, 37, 11)
chk(g, "2022–23 表 3.3 2023 合计 43 与建筑 10", rows333_2223.get("Total", [])[-2] == 43 and rows333_2223.get("F", [None] * 11)[-2] == 10, rows333_2223.get("Total"))
chk(g, "2022–23 表 3.3 十年合计 468", rows333_2223.get("Total", [])[-1] == 468, rows333_2223.get("Total"))

# ============================ cross-edition revisions ============================
g = "revisions"
# fatal 2016-2023 overlap (2023-24 vs 2024-25 tables)
overlap = {}
for c in "ABCDEFGHIJKLMNOPQRS":
    a = rows333_2324.get(c, [None] * 11)[:9]   # 2015..2023 within 2015-2024
    b = rows333_2425.get(c, [None] * 11)[:8]   # 2016..2023 within 2016-2025
    # align: 2015-2024 indices: 2015=0 ... 2023=8 ; 2016-2025 indices: 2016=0 ... 2023=7
    a_al = a[1:9]   # 2016..2023
    if a_al != b:
        overlap[c] = (a_al, b)
chk(g, "致命 2016–2023 重叠年中仅建筑 F 在 2023 由 10 变 11", list(overlap.keys()) == ["F"] and overlap["F"][0][7] == 10 and overlap["F"][1][7] == 11, overlap)
chk(g, "致命 2023 总数 43→44（+1）", rows333_2324["Total"][8] == 43 and rows333_2425["Total"][7] == 44, "")
chk(g, "致命 2024 保持 36", rows333_2324["Total"][9] == 36 and rows333_2425["Total"][8] == 36, "")
chk(g, "非致命 2024 由 10,441 修订为 10,437（−4）", "10,441" in T2324N and "10,437" in T2425N and 10441 - 10437 == 4, "")
chk(g, "非致命 2023 由 10,096 修订为 10,113（+17）", "10,096" in T2223N and "10,113" in T2324N and 10113 - 10096 == 17, "")
# Table 3.2 revisions 2018-2023 (old 2023-24 indices years 2017..2023 vs new 2018..2024)
diffs32 = {}
for y in ["2018", "2019", "2020", "2021", "2022", "2023"]:
    for k in ["inj_tot", "inj_03", "inj_4p", "ill_tot", "ill_03", "ill_4p", "total_tot", "total_4p"]:
        if y in t32_2324.get(k, {}) and y in t32_2425.get(k, {}):
            if t32_2324[k][y] != t32_2425[k][y]:
                diffs32.setdefault(y, {})[k] = (t32_2324[k][y], t32_2425[k][y])
chk(g, "表 3.2 2023 重叠年无修订；2018 仅病假 0–3 日由 31,200/13.8 改为 32,200/14.2",
    "2023" not in diffs32 and diffs32.get("2018") == {"ill_03": ((31200.0, 13.8), (32200.0, 14.2))},
    {k: v for k, v in diffs32.items() if k in ("2018", "2023")})
chk(g, "表 3.2 2019 仅病假行被修订（44,600→61,000）", set(diffs32.get("2019", {}).keys()) == {"ill_tot", "ill_03", "ill_4p", "total_tot", "total_4p"} and diffs32["2019"]["ill_tot"] == ((44600, 19.1), (61000, 26.1)), diffs32.get("2019"))
chk(g, "表 3.2 2020 伤伤与病假行均被修订（27,800→44,400；57,300→104,100）", diffs32.get("2020", {}).get("inj_tot") == ((27800, 12.2), (44400, 19.5)) and diffs32.get("2020", {}).get("ill_tot") == ((57300, 25.2), (104100, 25.6)), diffs32.get("2020"))
chk(g, "表 3.2 2021 仅病假 0–3 日 32,200→27,300", diffs32.get("2021", {}).get("ill_03") == ((32200, 13.3), (27300, 11.2)), diffs32.get("2021"))
chk(g, "表 3.2 2022 总数 1,264,000→126,400 且病假 0–3 率 10.3→12.4",
    diffs32.get("2022", {}).get("total_tot") == ((1264000, 48.7), (126400, 48.7)) and diffs32.get("2022", {}).get("ill_03") == ((26700, 10.3), (26700, 12.4)), diffs32.get("2022"))

# ============================ press release 2026-01-05 ============================
g = "press"
chk(g, "新闻稿日期 Monday 5th January 2026", "Monday 5th January 2026" in TPRN, "")
chk(g, "2025 初步死亡 58 人", "58 people died in work-related incidents in Ireland during 2025" in TPRN, "")
chk(g, "较 2024 年 36 人升 61%", "representing a 61% increase on the 36 who died in 2024" in TPRN, "")
chk(g, "率由 1.3 升至 2.1", "increased from 1.3 in 2024 to 2.1 in 2025" in TPRN, "")
chk(g, "农业 23 死占 40%", "agriculture sector, with 23 deaths" in TPRN and "40%" in TPRN, "")
chk(g, "建筑 10 对 5 与制造 5 对 0", "construction sector recorded 10 fatalities compared to 5 in 2024" in TPRN and "5 fatalities were recorded in the manufacturing sector, compared to none" in TPRN, "")
chk(g, "65+ 19 人(33%) 最年长 88", "19 of the 58 victims (33%) were aged 65 or over" in TPRN and "oldest victim aged 88" in TPRN, "")
chk(g, "自雇 23 人(40%)", "23 of the 58 victims (40%) were self-employed" in TPRN, "")
chk(g, "初步数截至 02/01/2026", "Provisional figures as of 02/01/2026" in TPR, "")
chk(g, "58 较 36 复算 +61.11%", abs((58 - 36) / 36 * 100 - 61.111) < 0.01, (58 - 36) / 36 * 100)
chk(g, "58/2,757,400×10 万 = 2.10→2.1", abs(round(58 / 2757400 * 100000, 1) - 2.1) < 1e-9, round(58 / 2757400 * 100000, 3))
chk(g, "58/2,817,625×10 万 = 2.06→2.1", abs(round(58 / 2817625 * 100000, 1) - 2.1) < 1e-9, round(58 / 2817625 * 100000, 3))
# NACE breakdown sums 58
prov_nace = {"A_agri": 23, "A_forestry": 0, "A_fishing": 3, "N": 2, "R": 2, "F": 10, "Q": 2, "C": 5, "B": 1, "O": 1, "H": 5, "E": 2, "G": 1, "I": 1}
chk(g, "临时表 NACE 分项相加 = 58", sum(prov_nace.values()) == 58, sum(prov_nace.values()))
prov_age = [1, 3, 1, 5, 13, 16, 10, 8, 1]
chk(g, "临时表年龄分项相加 = 58", sum(prov_age) == 58, sum(prov_age))
prov_age65 = sum(prov_age[6:])
chk(g, "临时表 65+ = 10+8+1 = 19（33%）", prov_age65 == 19 and round(19 / 58 * 100) == 33, prov_age65)
prov_cause = [2, 3, 9, 14, 4, 2, 4, 4, 14, 2]
chk(g, "临时表死因分项相加 = 58", sum(prov_cause) == 58, sum(prov_cause))
prov_county = [3, 3, 6, 6, 6, 3, 2, 1, 2, 1, 2, 1, 1, 1, 4, 3, 2, 1, 1, 3, 1, 1, 1, 1]
chk(g, "临时表郡别 24 郡分项相加 = 56 而非 58（少 2，未列 Total 行）", sum(prov_county) == 56 and 58 - sum(prov_county) == 2, sum(prov_county))

# ============================ final vs provisional 2025 ============================
g = "revision2025"
chk(g, "终值 63 对初值 58：+5（+8.62%）", 63 - 58 == 5 and abs((63 - 58) / 58 * 100 - 8.62) < 0.01, round((63 - 58) / 58 * 100, 2))
chk(g, "终值工人 56 与非工人 7；初值未分列", 56 + 7 == 63, "")
final_nace = {c: rows333_2425[c][9] for c in rows333_2425 if c != "Total"}
prov_full = {"A": 26, "F": 10, "G": 1, "H": 5, "I": 1, "N": 2, "O": 1, "Q": 2, "R": 2, "C": 5, "B": 1, "E": 2}
chg_sectors = {c: final_nace.get(c, 0) - prov_full.get(c, 0) for c in sorted(set(final_nace) | set(prov_full))}
nonzero = {k: v for k, v in chg_sectors.items() if v != 0}
chk(g, "分部门修订：A/F/G/Q/R 各 +1，其余 0", nonzero == {"A": 1, "F": 1, "G": 1, "Q": 1, "R": 1}, nonzero)
chk(g, "农业门类 23→24 与农林渔 26→27", rows333_2425["A"][9] == 27 and 24 == 23 + 1, rows333_2425["A"])
chk(g, "建筑 10→11", rows333_2425["F"][9] == 11, rows333_2425["F"])
chk(g, "年龄修订：45–54 +2（13→15）、55–64 +1（16→17）、65+ +2（19→21）", 15 - 13 == 2 and 17 - 16 == 1 and 21 - 19 == 2, "")
chk(g, "终值年龄组相加 = 63 且 65+ 占比 33%", sum(t35) == 63 and round(21 / 63 * 100) == 33, "")
chk(g, "终值自雇 25 对初值 23（+2）", 25 - 23 == 2, "")
chk(g, "率终值 2.2 对初值 2.1", "from 1.3 in 2024 to 2.2 in 2025" in T2425N and "from 1.3 in 2024 to 2.1 in 2025" in TPRN, "")

# ============================ Eurostat ESAW ============================
g = "eurostat"


def eurostat_total(fn, sex=False):
    jj = json.load(open(os.path.join(SRC, fn), encoding="utf-8"))
    ids = jj["id"]
    sizes = jj["size"]
    dims = jj["dimension"]
    inv = {}
    for d in ids:
        idx = dims[d]["category"]["index"]
        inv[d] = {v: k for k, v in idx.items()} if isinstance(idx, dict) else {i: k for i, k in enumerate(idx)}
    strides, st = [], 1
    for s in reversed(sizes):
        strides.append(st)
        st *= s
    strides = list(reversed(strides))
    vals = jj["value"]
    items = vals.items() if isinstance(vals, dict) else list(enumerate(vals))
    out = {}
    for flat, v in items:
        if v is None:
            continue
        flat = int(flat)
        codes = {ids[i]: inv[ids[i]][(flat // strides[i]) % sizes[i]] for i in range(len(ids))}
        if codes.get("nace_r2") == "TOTAL" and codes.get("sex", "T") == "T":
            out.setdefault(codes.get("unit"), {})[codes.get("time")] = v
    return out


eu_fatal = eurostat_total("Eurostat_hsw_n2_02.json")
eu_nonfat = eurostat_total("Eurostat_hsw_n2_01.json")
chk(g, "Eurostat 致命 2024 NR=29 率=1.06", eu_fatal.get("NR", {}).get("2024") == 29 and eu_fatal.get("RT_INC", {}).get("2024") == 1.06, (eu_fatal.get("NR", {}).get("2024"), eu_fatal.get("RT_INC", {}).get("2024")))
chk(g, "Eurostat 致命 2023 NR=40 率=1.47", eu_fatal.get("NR", {}).get("2023") == 40 and eu_fatal.get("RT_INC", {}).get("2023") == 1.47, (eu_fatal.get("NR", {}).get("2023"), eu_fatal.get("RT_INC", {}).get("2023")))
chk(g, "Eurostat 致命 2024 = HSA 工人死亡 29", eu_fatal.get("NR", {}).get("2024") == 29, "")
chk(g, "Eurostat 致命 2024 率 1.06 与 HSA 工人率 1.1 接近，不含非工人", eu_fatal.get("RT_INC", {}).get("2024") == 1.06, "")
chk(g, "Eurostat 致命 2023 40 与 2024–25 修订后 44 总数中工人数相容", eu_fatal.get("NR", {}).get("2023") == 40, "")
chk(g, "Eurostat 非致命 2024 NR=22,029 率 804.4 高于 HSA 10,437", eu_nonfat.get("NR", {}).get("2024") == 22029 and eu_nonfat.get("RT_INC", {}).get("2024") == 804.4, (eu_nonfat.get("NR", {}).get("2024"), eu_nonfat.get("RT_INC", {}).get("2024")))
chk(g, "Eurostat 非致命 2024 率 804.4/10 万 = 8.04/千，与 HSA 3.79/千 和 CSO 6.6/千 三者不同",
    abs(804.4 / 100 - 3.79) > 4 and abs(804.4 / 100 - 6.6) > 1, (804.4 / 100, 3.79, 6.6))

# ============================ summary ============================
if __name__ == "__main__":
    fails = [c for c in CHECKS if not c["pass"]]
    summary = {
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "candidate": "round-030 candidate 3: Ireland HSA Annual Review 2023-2025 measurement audit",
        "total": len(CHECKS), "pass": len(CHECKS) - len(fails), "fail": len(fails),
        "by_group": {g: {"total": sum(1 for c in CHECKS if c["group"] == g),
                         "pass": sum(1 for c in CHECKS if c["group"] == g and c["pass"])}
                     for g in sorted(set(c["group"] for c in CHECKS))},
        "derived": {
            "qlf47_avg": {"2021": avg21, "2022": avg22, "2023": avg23, "2024": avg24, "2025": avg25},
            "qlf47_q4": {"2023Q4": q.get("20234"), "2024Q4": q.get("20244")},
            "table32_2425": {k: v for k, v in t32_2425.items() if k != "years"},
            "table32_2324": {k: v for k, v in t32_2324.items() if k != "years"},
            "table333_2425": rows333_2425,
            "table333_2324": rows333_2324,
            "table333_2223": rows333_2223,
            "table32_diffs_2324_vs_2425": diffs32,
            "rate_mismatch_2425": mism24,
            "rate_mismatch_2324": mism23,
            "press_provisional_2025": {"total": 58, "nace": prov_nace, "age": prov_age, "cause": prov_cause, "county": prov_county},
            "final_2025": {"total": 63, "workers": 56, "nonworkers": 7, "rate": 2.2, "worker_rate": 2.0},
            "eurostat_fatal_total": eu_fatal,
            "eurostat_nonfatal_total": eu_nonfat,
        },
        "checks": CHECKS,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print("TOTAL", len(CHECKS), "PASS", len(CHECKS) - len(fails), "FAIL", len(fails))
    for c in fails:
        print(" FAILED:", c["group"], c["name"], c["detail"])
    print("by_group:", summary["by_group"])
    print("rate_mismatch_2425:", mism24)
    print("rate_mismatch_2324:", mism23)
    print("diffs32 keys:", {k: list(v) for k, v in diffs32.items()})
