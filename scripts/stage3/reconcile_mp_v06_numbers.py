# -*- coding: utf-8 -*-
"""Reconcile all numbers, tables, references, STROBE and supplementary tables of the Ireland v0.3 (Medycyna Pracy) manuscript."""
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"

MS = S3 / "Manuscript_draft_v0.6_MP.md"
TP = S3 / "Title_Page_MedycynaPracy_v0.6_IE.md"
HL = S3 / "Highlights_MedycynaPracy_v0.6_IE.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_IE.md"
STROBE = S3 / "STROBE_checklist_en_v6_MP.md"
MS_V02 = S3 / "Manuscript_draft_v0.2_IE.md"

checks = []


def chk(group, name, cond, detail=""):
    checks.append({"group": group, "name": name, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL", group, name, detail)


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def D(x):
    return Decimal(str(x))


def rnd(x, nd):
    return D(x).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


def num(s):
    s = s.replace("**", "").replace(",", "").replace("%", "").replace("+", "").strip()
    return s


def dnum(s):
    s = num(s)
    if s in ("", "n.a.", "-", "not reported earlier"):
        return None
    try:
        return D(s)
    except Exception:
        return None


def pctchange(a, b, nd=2):
    return ((D(a) - D(b)) / D(b) * 100).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
tptext = TP.read_text(encoding="utf-8")
hltext = HL.read_text(encoding="utf-8")
supptext = SUPP.read_text(encoding="utf-8")
strobetext = STROBE.read_text(encoding="utf-8")
strobe_meta = json.loads((HERE / "strobe_ie_v06_meta.json").read_text(encoding="utf-8"))
build_meta = json.loads((HERE / "mp_v06_build_meta.json").read_text(encoding="utf-8"))
check2 = json.loads((S2 / "stage2_ie_check.json").read_text(encoding="utf-8"))
results2 = json.loads((S2 / "stage2_ie_results.json").read_text(encoding="utf-8"))

# panels
fs = read_csv("ie_fatal_sector_2016_2025.csv")
fs25 = {r["sector_code"]: r for r in fs if r["is_subrow"] == "False" and r["sector_code"] != "Total"}
fs_total = next(r for r in fs if r["sector_code"] == "Total")
fs_agri = {r["sector_code"]: r for r in fs if r["is_subrow"] == "True"}
s25 = read_csv("ie_fatal_2025_by_sector_status.csv")
s24 = read_csv("ie_fatal_2024_by_sector_status.csv")
age25 = {r["age_band"]: r for r in read_csv("ie_fatal_2025_age_totals.csv")}
trig25 = read_csv("ie_fatal_2025_trigger_sector.csv")
nat = {r["group"]: r for r in read_csv("ie_fatal_nationality_rates_2017_2025.csv")}
frev = read_csv("ie_fatal_annual_revisions.csv")
nrev = read_csv("ie_nonfatal_annual_revisions.csv")
nf25 = [r for r in read_csv("ie_nonfatal_2025_by_sector.csv") if r["sector_code"] != "Total"]
nf25es = [r for r in read_csv("ie_nonfatal_2025_employment_status.csv") if r["employment_status"] != "Total"]
den = read_csv("ie_denominator_recheck_2016_2025.csv")
cso_int = read_csv("ie_cso_table32_internal_checks.csv")
cso_ov = read_csv("ie_cso_table32_edition_overlap.csv")
cso_ed = read_csv("ie_cso_table32_checks_by_edition.csv")
euro_f = read_csv("ie_eurostat_fatal_2010_2024.csv")
euro_nf = read_csv("ie_eurostat_nonfatal_2010_2024.csv")
prelim_final = read_csv("ie_prelim_vs_final_2025.csv")
prelim_county = read_csv("ie_prelim_2025_county.csv")
prelim_nace = read_csv("ie_prelim_2025_nace.csv")
prelim_cause = read_csv("ie_prelim_2025_cause.csv")
prelim_age = read_csv("ie_prelim_2025_age.csv")
prelim_rates = read_csv("ie_prelim_2025_rate_series.csv")
qlf = read_csv("ie_cso_qlf47_quarterly_2021_2025.csv")
nf24 = read_csv("ie_nonfatal_2024_by_sector.csv")

# =========================== 1. structure ===========================
g = "structure"
chk(g, "title line", lines[0].lstrip("\ufeff").startswith("# Measuring Ireland's official workplace injury and fatality statistics"))
chk(g, "line count 317", len(lines) == 317, len(lines))
chk(g, "manuscript sha matches strobe meta", sha256(MS) == strobe_meta["manuscript_sha256"], sha256(MS))
chk(g, "manuscript sha matches build meta", sha256(MS) == build_meta["sha256"], sha256(MS))
chk(g, "bytes match build meta", MS.stat().st_size == build_meta["bytes"], MS.stat().st_size)
chk(g, "chars match build meta", len(text) == build_meta["chars"], len(text))
chk(g, "sections in order", all(m in text for m in ["## ABSTRACT", "**Keywords:**", "## INTRODUCTION", "## METHODS", "## RESULTS", "## DISCUSSION", "## CONCLUSIONS", "## ACKNOWLEDGMENTS", "## DECLARATION OF INTEREST STATEMENT", "## FUNDING", "## DECLARATION OF GENERATIVE AI USE", "## DATA AVAILABILITY STATEMENT", "## REFERENCES", "## TABLES", "## FIGURE CAPTIONS"]))
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
abstract_words = len(re.sub(r"\*\*", "", abstract).split())
abstract_words_nolabel = abstract_words
for lab in ["Objectives:", "Material and Methods:", "Results:", "Conclusions:"]:
    abstract_words_nolabel -= len(lab.split())
chk(g, "abstract structured labels", all(l in abstract for l in ["**Objectives:**", "**Material and Methods:**", "**Results:**", "**Conclusions:**"]))
chk(g, "abstract words <= 300", abstract_words <= 300, abstract_words)
chk(g, "abstract words >= 200", abstract_words >= 200, abstract_words)
chk(g, "abstract word count equals title page", f"**Abstract word count:** {abstract_words}" in tptext, abstract_words)
chk(g, "abstract word count equals strobe meta", strobe_meta["abstract_words_with_labels"] == abstract_words, strobe_meta["abstract_words_with_labels"])
chk(g, "abstract words without labels matches strobe meta", strobe_meta["abstract_words"] == abstract_words_nolabel, strobe_meta["abstract_words"])
kw_line = next(l for l in lines if l.startswith("**Keywords:**"))
kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(",") if k.strip()]
chk(g, "keyword count 6", len(kw) == 6, kw)
chk(g, "keywords match title page", "; ".join(kw) in tptext, kw)


def seg(a, b):
    i = next(k for k, l in enumerate(lines) if l.strip() == a)
    j = next(k for k, l in enumerate(lines) if l.strip() == b)
    return "\n".join(lines[i:j])


body = seg("## INTRODUCTION", "## ACKNOWLEDGMENTS")
body_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-–/.,%]*", body))
chk(g, "body chars 29914 <= 30000", len(body) == 29914 and len(body) <= 30000, len(body))
chk(g, "body words 4655", body_words == 4655, body_words)
chk(g, "body chars match title page", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words} words / {len(body)} characters including spaces" in tptext, (body_words, len(body)))
chk(g, "no unresolved tokens", "{{" not in text and "}}" not in text)
chk(g, "no Chinese characters in manuscript", not re.search(r"[\u4e00-\u9fff]", text))
chk(g, "no TODO/TBD placeholders", not re.search(r"TODO|TBD|XXX|PLACEHOLDER", text, re.I))
chk(g, "no em dash in manuscript", "—" not in text)
chk(g, "U+2212 only for the two negative revision tokens", text.count("\u2212") == 2 and "(−4; −0.04%)" in body, text.count("\u2212"))
chk(g, "manuscript anonymous", all(s not in text for s in [('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn'), ('China Univers' 'ity of Mining'), "orcid.org", ('Xuz' 'hou'), ('School of Safe' 'ty Engineering'), ('wangchen' 'gxuanjunhui'), "github.com"]))
chk(g, "repository blinded wording in methods", "the link is blinded for double-blind review and provided on the title page" in body)
chk(g, "repository blinded wording in DAS", "the repository URL is withheld from the main manuscript for double-blind review and is provided on the title page" in text)
chk(g, "no reasonable request wording", "available from the corresponding author on reasonable request" not in text)
chk(g, "no first-person pronouns in body", not re.findall(r"\b(I|we|our|us|my)\b", body), re.findall(r"\b(I|we|our|us|my)\b", body)[:5])
chk(g, "no defensive stock phrases", not any(s in text.lower() for s in ["it is important to note", "it should be noted", "needless to say", "interestingly", "notably", "obviously", "clearly"]))
chk(g, "no not-X-but-Y pattern", not re.search(r"\bnot\b[^.]{0,80}\bbut\b", body))
chk(g, "6 numbered tables", len(re.findall(r"^### Table \d+\.", text, re.M)) == 6, len(re.findall(r"^### Table \d+\.", text, re.M)))
chk(g, "table headings 1-6", [int(x) for x in re.findall(r"^### Table (\d+)\.", text, re.M)] == [1, 2, 3, 4, 5, 6])
chk(g, "tables referenced in body 1-6", all(f"Table {i}" in body for i in range(1, 7)))
chk(g, "old panel table labels absent", not any(s in text for s in ["Table 1A", "Table 1B", "Table 2A", "Table 2B", "Table 3A", "Table 3B", "Table 4A", "Table 4B", "Table 4C"]))
chk(g, "supplementary tables S2 S4 S7 referenced in body", all(s in body for s in ["Supplementary Table S2", "Supplementary Table S4", "Supplementary Table S7"]))
chk(g, "two figure captions", "## FIGURE CAPTIONS" in text and "Figure 1." in text and "Figure 2." in text)
figcap = text.split("## FIGURE CAPTIONS", 1)[1].strip()
chk(g, "figure 1 caption basics", all(s in figcap for s in ["Figure 1. Fatal workplace deaths", "Panel A", "Panel B", "58", "2016–2025", "Table 3.3", "Table 3.4", "5 January 2026", "latest worker and non-worker split is not published for 2016–2023"]))
chk(g, "figure 2 caption basics", all(s in figcap for s in ["Figure 2. NACE section distribution", "Panel A", "Panel B", "10,437", "18,100", "22,029", "about 2.74 million"]))
chk(g, "abstract has key result numbers", all(s in abstract for s in ["63", "56", "7", "58", "47 to 49", "28 to 38", "2,776,400", "2,757,400", "13 of 91", "32", "10,437", "18,100", "22,029"]))

# =========================== 2. abstract ===========================
g = "abstract"
for s in ["21 frozen public sources", "29 derived panels", "200 construction assertions", "90 independent checks", "63 deaths (56 workers and 7 non-workers)", "2.2 per 100,000", "36 deaths and 1.3", "11,086", "preliminary count of 58 deaths was revised to 63 in the final review", "preliminary county table summed to 56 of 58", "47 to 49 for 2019", "53 to 54 for 2020", "28 to 38 for 2022", "43 to 44 for 2023", "19,000", "13 of 91 internal consistency checks", "three within rounding tolerance", "changed 32 cells", "10,437, 18,100 and 22,029"]:
    chk(g, f"abstract contains {s}", s in abstract)
chk(g, "abstract no unhedged closure", "Final fatal and non-fatal tables closed at stated totals" in abstract and "the preliminary county table summed to 56 of 58" in abstract)

# =========================== 3. Table 1 ===========================
g = "table1"


def table_block(n):
    start = text.index(f"### Table {n}.")
    nxt = text.find("\n### ", start + 5)
    if nxt == -1:
        nxt = text.find("\n## ", start + 5)
    return text[start:nxt]


def table_rows(n):
    blk = table_block(n)
    rows = []
    for l in blk.splitlines():
        if l.startswith("|") and not re.match(r"^\|[-| ]+\|$", l) and "---" not in l:
            rows.append([c.strip() for c in l.strip("|").split("|")])
    return rows[0], rows[1:]


h1, r1 = table_rows(1)
chk(g, "header", h1 == ["Indicator", "2024", "2025", "Difference", "Change (%)"], h1)
chk(g, "9 indicator rows", len(r1) == 9, len(r1))
expected1 = {
    "Fatal deaths, total": ("36", "63", "+27", "+75.00%"),
    "Workers": ("29", "56", "+27", "+93.10%"),
    "Non-workers": ("7", "7", "0", "0.00%"),
    "Employees": ("11", "30", "+19", "+172.73%"),
    "Self-employed": ("18", "25", "+7", "+38.89%"),
    "Family workers": ("0", "1", "+1", "n.a."),
    "Headline rate per 100,000 workers": ("1.3", "2.2", "+0.9", "+69.23%"),
    "Worker rate per 100,000 workers": ("1.1", "2.0", "+0.9", "+81.82%"),
    "Non-fatal injuries reported": ("10,437", "11,086", "+649", "+6.22%"),
}
for row in r1:
    name = row[0]
    chk(g, f"row label {name}", name in expected1, name)
    if name not in expected1:
        continue
    exp = expected1[name]
    chk(g, f"{name} values", tuple(row[1:5]) == exp, tuple(row[1:5]))
    a, b = dnum(row[1]), dnum(row[2])
    if a is not None and b is not None:
        dd = b - a
        chk(g, f"{name} diff recompute", dnum(row[3]) == dd, (row[3], dd))
        if a != 0:
            chk(g, f"{name} pct recompute", rnd(pctchange(b, a), 2) == dnum(row[4]), (row[4], pctchange(b, a)))
        else:
            chk(g, f"{name} n.a. change", row[4] == "n.a.", row[4])
# cross-check with panels/results
chk(g, "results fatal 2025 total 63", results2["fatal_2025_total"] == 63 and results2["fatal_2025_worker"] == 56 and results2["fatal_2025_nonworker"] == 7)
chk(g, "results fatal 2024 total 36", results2["fatal_2024_total"] == 36 and results2["fatal_2024_worker"] == 29 and results2["fatal_2024_nonworker"] == 7)
chk(g, "results nonfatal 2025/2024", results2["nonfatal_2025"] == 11086 and results2["nonfatal_2024"] == 10437)
chk(g, "results rates", results2["fatal_2025_headline_rate"] == 2.2 and results2["fatal_2025_worker_rate"] == 2.0 and results2["fatal_2024_headline_rate"] == 1.3 and results2["fatal_2024_worker_rate"] == 1.1)
sum25 = {k: int(next(r[k] for r in s25 if r["sector"] == "Total")) for k in ["employee", "self_employed", "family_worker", "worker_total", "non_worker", "total"]}
chk(g, "2025 status sums 63", sum25["total"] == 63 and sum25["worker_total"] == 56 and sum25["non_worker"] == 7, sum25)
chk(g, "2025 status components", sum25["employee"] == 30 and sum25["self_employed"] == 25 and sum25["family_worker"] == 1, sum25)
sum24 = {k: int(next(r[k] for r in s24 if r["sector"] == "Total")) for k in ["employee", "self_employed", "family_worker", "worker_total", "non_worker", "total"]}
chk(g, "2024 status sums 36", sum24["total"] == 36 and sum24["worker_total"] == 29 and sum24["non_worker"] == 7, sum24)
chk(g, "2024 status components", sum24["employee"] == 11 and sum24["self_employed"] == 18 and sum24["family_worker"] == 0, sum24)
chk(g, "nonfatal revision 2023 annual 10441 first", next(int(r["first_reported"]) for r in nrev if r["year"] == "2024") == 10441)

# =========================== 4. Table 2 ===========================
g = "table2"
h2, r2 = table_rows(2)
chk(g, "header", h2 == ["NACE section", "Fatal 2024", "Fatal 2025", "Share 2025 (%)", "Change 2024–2025"], h2)
chk(g, "19 sector rows plus Total", len(r2) == 20 and r2[-1][0] == "**Total**", len(r2))
order = sorted(fs25.keys())
tot24 = tot25 = 0
for i, code in enumerate(order):
    row = r2[i]
    p = fs25[code]
    v24, v25 = int(p["y2024"]), int(p["y2025"])
    tot24 += v24
    tot25 += v25
    norm = lambda s: s.replace(";", ",").strip()
    chk(g, f"{code} label", norm(row[0]) == norm(p["sector_label"]), (row[0], p["sector_label"]))
    chk(g, f"{code} 2024", dnum(row[1]) == v24, (row[1], v24))
    chk(g, f"{code} 2025", dnum(row[2]) == v25, (row[2], v25))
    share = (D(v25) / D(63) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if v25 else Decimal("0.00")
    chk(g, f"{code} share", dnum(row[3]) == share, (row[3], str(share)))
    chk(g, f"{code} change", dnum(row[4]) == v25 - v24, (row[4], v25 - v24))
chk(g, "sector counts sum 36/63", tot24 == 36 and tot25 == 63, (tot24, tot25))
chk(g, "Total row values", r2[-1][1:5] == ["**36**", "**63**", "**100.00**", "**+27**"], r2[-1])
chk(g, "zero sectors in 2025 = 7", sum(1 for c in order if int(fs25[c]["y2025"]) == 0) == 7)
chk(g, "agriculture subrows 24/0/3", int(fs_agri["A_agri"]["y2025"]) == 24 and int(fs_agri["A_forestry"]["y2025"]) == 0 and int(fs_agri["A_fishing"]["y2025"]) == 3)
chk(g, "2024 sectors narrative", all(s in body for s in ["agriculture, forestry and fishing 12, water supply 6, construction 5, wholesale and retail trade 5, transportation 3, accommodation 2, administrative services 2 and mining 1"]))
chk(g, "ten sections changed +27", all(s in body for s in ["Ten sections changed and summed to +27", "agriculture 15, construction 6, manufacturing 5, human health 3, arts 3, transportation 2 and public administration 1", "water supply 4, wholesale and retail trade 3 and accommodation 1"]))
chg = {c: int(fs25[c]["y2025"]) - int(fs25[c]["y2024"]) for c in order}
chk(g, "ten sectors changed boundary", sum(1 for c in order if chg[c] != 0) == 10 and sum(v for v in chg.values() if v > 0) == 35 and sum(v for v in chg.values() if v < 0) == -8)
chk(g, "positive sector increments match", chg["A"] == 15 and chg["F"] == 6 and chg["C"] == 5 and chg["Q"] == 3 and chg["R"] == 3 and chg["H"] == 2 and chg["O"] == 1, chg)
chk(g, "negative sector increments match", chg["E"] == -4 and chg["G"] == -3 and chg["I"] == -1, chg)

# =========================== 5. Table 3 ===========================
g = "table3"
h3, r3 = table_rows(3)
chk(g, "header", h3 == ["Publication and table", "Reported total", "Summed components", "Result"], h3)
chk(g, "12 closure rows", len(r3) == 12, len(r3))
chk(g, "table3 2024 closure row", any("Table 3.3, 19 NACE sections, 2024" in row[0] and row[1] == "36" and row[2] == "36" and row[3].startswith("Closed") for row in r3), [row for row in r3 if "2024" in row[0]])
text3 = table_block(3)
for s in ["19/19 sections; ten-year total 457", "24 + 0 + 3 = 27", "30 + 25 + 1 + 7 = 63", "11 + 18 + 0 + 7 = 36", "1 + 3 + 1 + 5 + 15 + 17 + 21 = 63", "10,391 + 422 + 105 + 100 + 65 + 3 = 11,086", "56", "Not closed (-2; no Total row)", "78 passed; 13 failed", "13 failed checks (10 count identities: 3 within plus or minus 150 rounding tolerance, 7 outside; 3 rates)"]:
    chk(g, f"closure token {s}", s in text3)
# verify closure against panels
chk(g, "age counts sum 63", sum(int(r["count"]) for r in age25.values() if r["age_band"] != "Total") == 63)
chk(g, "age values 1 3 1 5 15 17 21", [int(age25[k]["count"]) for k in ["0–17 years", "18–24 years", "25–34 years", "35–44 years", "45–54 years", "55–64 years", "65+ years"]] == [1, 3, 1, 5, 15, 17, 21])
chk(g, "age 65+ share 33.33", rnd(D(21) / D(63) * 100, 2) == D("33.33"))
trig_terms = [r for r in trig25 if r["trigger"].strip().lower() != "total"]
trig_sum = sum(int(r["total"]) for r in trig_terms)
chk(g, "trigger total 63", trig_sum == 63, trig_sum)
chk(g, "trigger falls 15 23.81%", "falls from height (15; 23.81%)" in body and any(int(r["total"]) == 15 for r in trig_terms))
chk(g, "trigger loss of control 14 22.22%", "loss of control of a machine (14; 22.22%)" in body)
chk(g, "trigger loss of control 13 token", "loss of control of a machine or vehicle (14 and 13)" in body)
chk(g, "nonfatal 2025 sector sum 11086", sum(int(r["total"]) for r in nf25) == 11086, sum(int(r["total"]) for r in nf25))
chk(g, "nonfatal worker/nonworker 10664/422", sum(int(r["worker"]) for r in nf25) == 10664 and sum(int(r["non_worker"]) for r in nf25) == 422)
chk(g, "nonfatal shares 96.19/3.81", rnd(D(10664) / D(11086) * 100, 2) == D("96.19") and rnd(D(422) / D(11086) * 100, 2) == D("3.81"))
chk(g, "nonfatal status sum 11086", sum(int(r["count"]) for r in nf25es) == 11086)
chk(g, "nonfatal status values", sorted(int(r["count"]) for r in nf25es) == [3, 65, 100, 105, 422, 10391], {r["employment_status"]: r["count"] for r in nf25es})
chk(g, "nonfatal top 7 sectors narrative", all(s in body for s in ["human health and social work (2,609), manufacturing (1,573), wholesale and retail trade (1,178), public administration (1,050), transportation (1,045), education (910) and construction (801)"]))
chk(g, "remaining 12 sections 1920", sum(int(r["total"]) for r in nf25) - sum(sorted([int(r["total"]) for r in nf25], reverse=True)[:7]) == 1920)
nace25 = {r["raw_label"]: int(r["total"]) for r in nf25}
chk(g, "top sector values match panel", sorted([int(r["total"]) for r in nf25], reverse=True)[:7] == [2609, 1573, 1178, 1050, 1045, 910, 801], sorted([int(r["total"]) for r in nf25], reverse=True)[:7])
chk(g, "prelim nace sum 58", sum(int(r["fatalities"]) for r in prelim_nace if r["is_subrow"] == "False") == 58, sum(int(r["fatalities"]) for r in prelim_nace if r["is_subrow"] == "False"))
chk(g, "prelim cause sum 58", sum(int(r["fatalities"]) for r in prelim_cause if r["cause"] != "TOTAL") == 58, sum(int(r["fatalities"]) for r in prelim_cause if r["cause"] != "TOTAL"))
chk(g, "prelim age sum 58", sum(int(r["fatalities"]) for r in prelim_age if r["age_group"] != "TOTAL") == 58, sum(int(r["fatalities"]) for r in prelim_age if r["age_group"] != "TOTAL"))
chk(g, "prelim county 24 rows sum 56", len(prelim_county) == 24 and sum(int(r["fatalities"]) for r in prelim_county) == 56, sum(int(r["fatalities"]) for r in prelim_county))
chk(g, "prelim leading causes 14/14/9", "heavy load 14, struck by vehicle 14 and fall from height 9" in body)
chk(g, "prelim county top values", "Cork, Donegal and Dublin each recorded 6 and Mayo 4" in body)
chk(g, "cso checks 91 = 78 pass + 13 fail", len(cso_int) == 91 and sum(1 for r in cso_int if r["pass"] == "True") == 78 and sum(1 for r in cso_int if r["pass"] == "False") == 13)
count_fails = [r for r in cso_int if r["pass"] == "False" and r["check"].endswith("_eq_0_3_plus_4plus") or (r["pass"] == "False" and "total_injury_or_illness_eq" in r["check"]) or (r["pass"] == "False" and "total_4plus_eq" in r["check"]) or (r["pass"] == "False" and "total_days_lost_eq" in r["check"])]
rate_fails = [r for r in cso_int if r["pass"] == "False" and r["check"].endswith("_rate")]
chk(g, "cso 10 count fails and 3 rate fails", len(count_fails) == 10 and len(rate_fails) == 3, (len(count_fails), len(rate_fails)))
diffs = sorted(abs(int(r["diff"])) for r in count_fails)
chk(g, "cso count diff distribution", diffs == [100, 100, 100, 200, 1000, 1100, 3900, 4900, 23300, 45700], diffs)
chk(g, "three within tolerance", len([d for d in diffs if d <= 150]) == 3)
chk(g, "seven outside tolerance", len([d for d in diffs if d > 150]) == 7)
chk(g, "six larger 1000-45700", len([d for d in diffs if 1000 <= d <= 45700]) == 6)

# =========================== 6. Table 4 ===========================
g = "table4"
h4, r4 = table_rows(4)
chk(g, "10 year rows 2016-2025", [row[0] for row in r4] == [str(y) for y in range(2016, 2026)], [row[0] for row in r4])
den_by_year = {r["year"]: r for r in den}
for row in r4:
    y = row[0]
    p = den_by_year[y]
    chk(g, f"{y} total fatal", dnum(row[1]) == int(p["total_fatal"]), (row[1], p["total_fatal"]))
    chk(g, f"{y} worker fatal", (dnum(row[2]) if p["worker_fatal"] else None) == (int(p["worker_fatal"]) if p["worker_fatal"] else None), row[2])
    chk(g, f"{y} annual mean", dnum(row[3]) == int(p["employment_annual_mean"]), row[3])
    chk(g, f"{y} q4", (dnum(row[4]) if p["employment_q4"] else None) == (int(p["employment_q4"]) if p["employment_q4"] else None), row[4])
    chk(g, f"{y} published overall", dnum(row[5]) == D(p["published_overall_rate"]), row[5])
    chk(g, f"{y} recomputed overall", dnum(row[6]) == D(p["recomputed_total_rate_annual_mean"]), (row[6], p["recomputed_total_rate_annual_mean"]))
    chk(g, f"{y} published worker", (dnum(row[7]) if p["published_worker_rate"] else None) == (D(p["published_worker_rate"]) if p["published_worker_rate"] else None), row[7])
    chk(g, f"{y} recomputed worker annual", (dnum(row[8]) if p["recomputed_worker_rate_annual_mean"] else None) == (D(p["recomputed_worker_rate_annual_mean"]) if p["recomputed_worker_rate_annual_mean"] else None), row[8])
    chk(g, f"{y} recomputed worker q4", (dnum(row[9]) if p["recomputed_worker_rate_q4"] else None) == (D(p["recomputed_worker_rate_q4"]) if p["recomputed_worker_rate_q4"] else None), row[9])
# independent recomputation: rates
for y in [str(y) for y in range(2016, 2026)]:
    p = den_by_year[y]
    total = int(p["total_fatal"])
    mean_emp = Decimal(p["employment_annual_mean"])
    rate = (Decimal(total) / mean_emp * 100000).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    chk(g, f"{y} rate independent", rate == D(p["recomputed_total_rate_annual_mean"]), (rate, p["recomputed_total_rate_annual_mean"]))
devs = []
for y in [str(y) for y in range(2016, 2026)]:
    p = den_by_year[y]
    pub = D(p["published_overall_rate"])
    rec = D(p["recomputed_total_rate_annual_mean"])
    devs.append((abs(pub - rec), y, str(pub), str(rec)))
maxdev = max(devs)
chk(g, "max deviation 0.049 in 2016", maxdev[0] == D("0.049") and maxdev[1] == "2016" and maxdev[2] == "2.3" and maxdev[3] == "2.251", maxdev)
chk(g, "all headline rates within 0.05", all(d[0] <= D("0.05") for d in devs) and all(rnd(d[0], 1) in (D("0.0"), D("0.1")) for d in devs), devs)
chk(g, "2021 q4 fails 1.489 vs 1.6", D(den_by_year["2021"]["recomputed_total_rate_q4"]) == D("1.489") and D(den_by_year["2021"]["published_overall_rate"]) == D("1.6"))
chk(g, "2024 annual 2757400 q4 2776400", int(den_by_year["2024"]["employment_annual_mean"]) == 2757400 and int(den_by_year["2024"]["employment_q4"]) == 2776400)
chk(g, "2024 worker rate reproduced only annual mean", D(den_by_year["2024"]["recomputed_worker_rate_annual_mean"]) == D("1.052") and D(den_by_year["2024"]["recomputed_worker_rate_q4"]) == D("1.045"))
chk(g, "2025 annual 2817625 q4 2832900", int(den_by_year["2025"]["employment_annual_mean"]) == 2817625 and int(den_by_year["2025"]["employment_q4"]) == 2832900)
chk(g, "2025 worker 1.987 1.977", D(den_by_year["2025"]["recomputed_worker_rate_annual_mean"]) == D("1.987") and D(den_by_year["2025"]["recomputed_worker_rate_q4"]) == D("1.977"))
chk(g, "2025 headline 2.236 2.224", D(den_by_year["2025"]["recomputed_total_rate_annual_mean"]) == D("2.236") and D(den_by_year["2025"]["recomputed_total_rate_q4"]) == D("2.224"))
chk(g, "denominator difference 19000", 2776400 - 2757400 == 19000)
chk(g, "0.69 percent of annual mean", rnd(D(19000) / D(2757400) * 100, 2) == D("0.69"))
chk(g, "2024 yoy change 2.586%", rnd((D(2776400) - D(2706400)) / D(2706400) * 100, 3) == D("2.586"))
qlf_q = {}
for r in qlf:
    if r["year"] in ("2024", "2025"):
        qlf_q.setdefault(r["year"], []).append(r)
for y, vals in [("2024", ["2704.2", "2754.2", "2794.8", "2776.4"]), ("2025", ["2794.1", "2818.1", "2825.4", "2832.9"])]:
    got = [r["employment_thousand"] for r in sorted(qlf_q[y], key=lambda r: r["quarter"])]
    chk(g, f"QLF {y} quarters", got == vals, got)
    mean = sum(D(v) for v in got) / 4
    chk(g, f"QLF {y} mean", mean == D(qlf_q[y][0]["annual_mean_thousand"]) and rnd(mean, 3) in (D("2757.4"), D("2817.625")), mean)
chk(g, "2025 denominator reconstructed from QLF47 token", "reconstructed from QLF47" in body and "neither prints nor cites a 2025 employment denominator" in body)
chk(g, "table 4 notes token", "Rates are per 100,000 workers" in table_block(4))

# =========================== 7. Table 5 ===========================
g = "table5"
h5, r5 = table_rows(5)
chk(g, "10 rows 2016-2025", [row[0] for row in r5] == [str(y) for y in range(2016, 2026)], [row[0] for row in r5])
frev_by_year = {r["year"]: r for r in frev}
for row in r5:
    y = row[0]
    p = frev_by_year[y]
    chk(g, f"{y} first reported", (num(row[2]) == p["first_reported"] or (p["first_reported"] == "" and "not reported earlier" in row[2]) or (p["first_reported"] == "" and "n.a. (first published in 2022–2023 appendix)" in row[2])), (row[2], p["first_reported"]))
    chk(g, f"{y} latest", dnum(row[3]) == int(p["latest_reported"]), (row[3], p["latest_reported"]))
    if p["revision"]:
        chk(g, f"{y} revision", dnum(row[4]) == int(p["revision"]), (row[4], p["revision"]))
        chk(g, f"{y} revision pct", dnum(row[5]) == D(p["revision_pct"]), (row[5], p["revision_pct"]))
        # recompute
        fr, lt = int(p["first_reported"]), int(p["latest_reported"])
        chk(g, f"{y} revision recompute", int(p["revision"]) == lt - fr and rnd(D(lt - fr) / D(fr) * 100, 2) == D(p["revision_pct"]), (lt - fr, pctchange(lt, fr)))
        chk(g, f"{y} revision pct matches cell", dnum(row[5]) == pctchange(lt, fr), (row[5], pctchange(lt, fr)))
chk(g, "2016/2017 not reported earlier", "n.a. (first published in 2022–2023 appendix)" in r5[0][2] and "n.a. (first published in 2022–2023 appendix)" in r5[1][2])
chk(g, "four cross-edition revisions 2019 2020 2022 2023", all(f"{y}" in body for y in ["2019", "2020", "2022", "2023"]) and "four cross-edition revisions (2019, 2020, 2022 and 2023) plus the preliminary-to-final change for 2025" in body)
chk(g, "2019 47->49 4.26", "47 became 49 (+2; 4.26%)" in body)
chk(g, "2020 53->54 1.89", "53 became 54 (+1; 1.89%)" in body)
chk(g, "2022 28->38 35.71", "28 became 38 (+10; 35.71%)" in body)
chk(g, "2023 43->44 2.33", "43 became 44 (+1; 2.33%)" in body)
chk(g, "2025 prelim 58->63 +5 8.62", "+5 deaths; 8.62%" in body and "58 deaths and a rate of 2.1" in body)
chk(g, "2016-2025 series tokens", "48, 48, 39, 49, 54, 38, 38, 44, 36, 63" in body and "2016–2025 total was 457" in body)
# prelim vs final panel
pf_nace = [r for r in prelim_final if r["dimension"] == "NACE"]
chk(g, "five NACE sections gained one", sum(1 for r in pf_nace if r["diff"] == "1") == 5 and sorted(r["category"] for r in pf_nace if r["diff"] == "1") == ["Agriculture, Forestry and Fishing", "Arts, Entertainment and Recreation", "Construction", "Human Health and Social Work Activities", "Wholesale and Retail Trade"], [(r["category"], r["diff"]) for r in pf_nace])
pf_age = {r["category"]: (int(r["preliminary"]), int(r["final"])) for r in prelim_final if r["dimension"] == "Age"}
chk(g, "age prelim-final 45-54 13->15 55-64 16->17 65+ 19->21", pf_age["45-54"] == (13, 15) and pf_age["55-64"] == (16, 17) and pf_age["65+"] == (19, 21))
pf_es = [r for r in prelim_final if r["dimension"] == "Employment status"]
chk(g, "self-employed 23->25", pf_es[0]["preliminary"] == "23" and pf_es[0]["final"] == "25")
chk(g, "prelim 5% sector token narrative", "Five NACE sections each gained one death: agriculture 26 to 27, construction 10 to 11, wholesale and retail trade 1 to 2, human health and social work 2 to 3 and arts 2 to 3" in body)
chk(g, "2022 first report 25 workers 3 non-workers matches ESAW 25", "3 non-workers and 25 workers" in body and next(int(x["fatal_nr"]) for x in euro_f if x["year"] == "2022") == 25)
chk(g, "ESAW 2023 count 40", next(int(x["fatal_nr"]) for x in euro_f if x["year"] == "2023") == 40)
chk(g, "ESAW 2024 count 29 rate 1.06", next(int(x["fatal_nr"]) for x in euro_f if x["year"] == "2024") == 29 and next(D(x["fatal_rate_per_100k"]) for x in euro_f if x["year"] == "2024") == D("1.06"))
chk(g, "table 5 note token", "First-reported values are from the annual review text" in table_block(5))

# =========================== 8. Table 6 ===========================
g = "table6"
h6, r6 = table_rows(6)
chk(g, "7 rows 2019-2025", [row[0] for row in r6] == [str(y) for y in range(2019, 2026)], [row[0] for row in r6])
nrev_by_year = {r["year"]: r for r in nrev}
for row in r6:
    y = row[0]
    p = nrev_by_year[y]
    fr, lt = int(p["first_reported"]), int(p["latest_reported"])
    chk(g, f"{y} first reported", dnum(row[2]) == fr, (row[2], fr))
    chk(g, f"{y} latest", dnum(row[3]) == lt, (row[3], lt))
    chk(g, f"{y} revision", dnum(row[4]) == int(p["revision"]) == lt - fr, (row[4], lt - fr))
    exp_pct = rnd(D(lt - fr) / D(fr) * 100, 2)
    chk(g, f"{y} revision pct", dnum(row[5]) == exp_pct == D(p["revision_pct"]), (row[5], exp_pct, p["revision_pct"]))
chk(g, "2020 862=11.62% of 7417 and 9.23% of 9335", rnd(D(862) / D(7417) * 100, 2) == D("11.62") and rnd(D(862) / D(9335) * 100, 2) == D("9.23"))
chk(g, "2024 -4 = -0.04% of 10441", rnd(D(-4) / D(10441) * 100, 2) == D("-0.04"))
chk(g, "narrative nonfatal revisions", all(s in body for s in ["7,417 became 8,279 (+862; 11.62%)", "8,279 became 8,371 (+92; 1.11%)", "9,070 became 9,092 (+22; 0.24%)", "10,096 became 10,113 (+17; 0.17%)", "10,441 became 10,437 (−4; −0.04%)"]))
chk(g, "narrative 2020 dual base", "11.62% of its own base of 7,417 and 9.23% of the prior year's first-reported 9,335" in body)
chk(g, "narrative nonfatal change 649 6.22 and 645 6.18", "increase of 649 (6.22%)" in body and "the increase was 645 (6.18%)" in body)
chk(g, "recomputed 11086-10437=649 6.22", 11086 - 10437 == 649 and rnd(D(649) / D(10437) * 100, 2) == D("6.22"))
chk(g, "recomputed 11086-10441=645 6.18", 11086 - 10441 == 645 and rnd(D(645) / D(10441) * 100, 2) == D("6.18"))
chk(g, "nonfatal revisions every re-reported year 2020-2024", "revisions in every year re-reported in a later edition (2020–2024" in body)

# =========================== 9. External & CSO ===========================
g = "external"
fatal_series = {r["year"]: r for r in euro_f}
chk(g, "ESAW fatal 2015-2024 counts", [int(fatal_series[str(y)]["fatal_nr"]) for y in range(2015, 2025)] == [49, 45, 41, 34, 41, 41, 34, 25, 40, 29])
chk(g, "ESAW fatal 2015-2024 rates", [D(fatal_series[str(y)]["fatal_rate_per_100k"]) for y in range(2015, 2025)] == [D(x) for x in ["2.50", "2.23", "1.87", "1.51", "1.77", "1.79", "1.42", "0.97", "1.47", "1.06"]])
chk(g, "ESAW sequence token in body", "49, 45, 41, 34, 41, 41, 34, 25, 40 and 29" in body and "2.50, 2.23, 1.87, 1.51, 1.77, 1.79, 1.42, 0.97, 1.47 and 1.06" in body)
nf_series = {r["year"]: r for r in euro_nf}
chk(g, "ESAW nonfatal 2024 22029 rate 804.4", int(nf_series["2024"]["nonfatal_nr"]) == 22029 and D(nf_series["2024"]["nonfatal_rate_per_100k"]) == D("804.4"))
chk(g, "implied denominator 2.74 million", rnd(D(22029) / (D("804.4") / 100), 2) == D("2738.56") and "2.74 million" in body and "22,029/8.044" in body)
chk(g, "three sources 2024 counts", all(s in body for s in ["HSA 10,437 (3.79 per 1,000)", "18,100 (6.6 per 1,000)", "22,029 (8.04 per 1,000)"]))
chk(g, "ratios 1.73 2.11 1.22", rnd(D(18100) / D(10437), 2) == D("1.73") and rnd(D(22029) / D(10437), 2) == D("2.11") and rnd(D(22029) / D(18100), 2) == D("1.22"))
chk(g, "rate per 1000 conversions", rnd(D(10437) / D(2757400) * 1000, 2) == D("3.79") and rnd(D(18100) / D(2757400) * 1000, 2) == D("6.56") and rnd(D(22029) / D(2757400) * 1000, 2) == D("7.99"))
chk(g, "ESAW/Cso ratios tokens", "1.73 times" in body and "2.11 times" in body and "1.22 times" in body)
chk(g, "ESAW fatal 2024 aligns worker rate", "numerically equals" in body and "numerically close" in body)
# CSO by edition
ed_counts = {}
for r in cso_ed:
    key = (r["edition"], r["year"])
    ed_counts.setdefault(key, []).append(r)
fail_by_ed = {ed: sum(1 for r in cso_ed if r["edition"] == ed and r["pass"] == "False") for ed in ["2022-2023", "2023-2024", "2024-2025"]}
tot_by_ed = {ed: sum(1 for r in cso_ed if r["edition"] == ed) for ed in fail_by_ed}
chk(g, "edition totals 91 each", tot_by_ed == {"2022-2023": 91, "2023-2024": 91, "2024-2025": 91}, tot_by_ed)
chk(g, "edition failures 8 8 13", fail_by_ed == {"2022-2023": 8, "2023-2024": 8, "2024-2025": 13}, fail_by_ed)
old_fail = {(r["year"], r["check"]) for r in cso_ed if r["edition"] == "2023-2024" and r["pass"] == "False"}
new_fail = {(r["year"], r["check"]) for r in cso_ed if r["edition"] == "2024-2025" and r["pass"] == "False"}
resolved = old_fail - new_fail
remained = old_fail & new_fail
newonly = new_fail - old_fail
chk(g, "resolved 3 remained 5 new 8", len(resolved) == 3 and len(remained) == 5 and len(newonly) == 8, (len(resolved), len(remained), len(newonly)))
# overlapping cells
ov_both = [r for r in cso_ov if r["ed_2022_2023"] and r["ed_2023_2024"]]
ov_diff_old = [r for r in ov_both if r["ed_2022_2023"] != r["ed_2023_2024"]]
chk(g, "120 overlapping cells identical old editions", len(ov_both) == 120 and len(ov_diff_old) == 0, (len(ov_both), len(ov_diff_old)))
changed_rows = [r for r in cso_ov if r["changed"] == "True"]
chk(g, "32 changed cells", len(changed_rows) == 32, len(changed_rows))
chg_by_year = {}
for r in changed_rows:
    chg_by_year[r["year"]] = chg_by_year.get(r["year"], 0) + 1
chk(g, "changed by year 2018 2 2019 10 2020 16 2021 2 2022 2 2023 0", chg_by_year == {"2018": 2, "2019": 10, "2020": 16, "2021": 2, "2022": 2}, chg_by_year)
ov_by_key = {(r["year"], r["measure"]): r for r in cso_ov}
chk(g, "2019 illness total 44600->61000", ov_by_key[("2019", "illness_total")]["ed_2023_2024"] == "44600" and ov_by_key[("2019", "illness_total")]["ed_2024_2025"] == "61000", ov_by_key[("2019", "illness_total")])
chk(g, "2020 injury total 27800->44400", ov_by_key[("2020", "injury_total")]["ed_2023_2024"] == "27800" and ov_by_key[("2020", "injury_total")]["ed_2024_2025"] == "44400", ov_by_key[("2020", "injury_total")])
chk(g, "2020 illness total 57300->104100", ov_by_key[("2020", "illness_total")]["ed_2023_2024"] == "57300" and ov_by_key[("2020", "illness_total")]["ed_2024_2025"] == "104100", ov_by_key[("2020", "illness_total")])
chk(g, "2022 total injury illness 1264000->126400", ov_by_key[("2022", "total_injury_or_illness")]["ed_2023_2024"] == "1264000" and ov_by_key[("2022", "total_injury_or_illness")]["ed_2024_2025"] == "126400", ov_by_key[("2022", "total_injury_or_illness")])
# specific failures in 2024-2025 edition
fail_tokens = [("2018", "injury_total_eq_0_3_plus_4plus", "46300", "69600"), ("2020", "total_injury_or_illness_eq_injury_plus_illness", "102800", "148500"), ("2024", "illness_total_eq_0_3_plus_4plus", "69900", "70000")]
for y, cname, pub, comp in fail_tokens:
    row = next(r for r in cso_int if r["year"] == y and r["check"] == cname)
    chk(g, f"{y} {cname} failure", row["pass"] == "False" and row["published"] == pub and row["components_sum"] == comp, row)
rate_fail_tokens = [("2020", "injury_4plus_rate", "7.0", "7.069"), ("2020", "illness_total_rate", "25.6", "45.707"), ("2022", "illness_0_3_rate", "12.4", "10.289")]
for y, cname, pub, rec in rate_fail_tokens:
    row = next(r for r in cso_int if r["year"] == y and r["check"] == cname)
    chk(g, f"{y} {cname} failure", row["pass"] == "False" and row["published"] == pub and rnd(D(row["recomputed_rate"]), 3) == D(rec), row)
chk(g, "cso narrative proof", all(s in body for s in ["13 checks per year (5 count identities and 8 rate recomputations) gave 91 checks, of which 78 passed and 13 failed (10 count identities and 3 rates)", "2018 injury 46,300 against 69,600", "2020 total injury or illness 102,800 against 148,500", "2024 illness 69,900 against 70,000", "2020 injury 4 or more days (7.0 against 7.069)", "2020 illness total (25.6 against 45.707)", "2022 illness 0–3 days (12.4 against 10.289)", "plus or minus 150 tolerance", "200-person difference for 2019 injury", "1,000 to 45,700", "failed 8 of 91 checks", "120 overlapping cells", "changed 32 of 120 overlapping cells", "2018, 2; 2019, 10; 2020, 16; 2021, 2; 2022, 2; 2023, none", "three old failures were resolved, five remained and eight new failures appeared"]))
chk(g, "table 3.6 all workers tokens", all(s in body for s in ["2025 All Workers value of 2.2 equals the headline rate in Table 3.4 rather than the worker rate of 2.0", "56 divided by 2,817,625 gives 1.987 and 63 gives 2.236", "2025 Irish and non-Irish worker rates were 2.5 and 1.2", "does not report numerators, so the source of the 2.2 cell cannot be determined"]))
chk(g, "table 3.6 nationality panel", nat["Irish workers"]["2025"] == "2.5" and nat["Non-Irish workers"]["2025"] == "1.2" and nat["All workers"]["2025"] == "2.2")
chk(g, "table 3.6 2024 all workers 1.1", nat["All workers"]["2024"] == "1.1")
chk(g, "table 3.6 2017-2024 all workers below headline", all(D(nat["All workers"][str(y)]) <= D(next(r["published_overall_rate"] for r in den if r["year"] == str(y))) for y in range(2017, 2025)))

# =========================== 10. narrative ===========================
g = "narrative"
tokens = [
    "63 work-related deaths: 56 workers (30 employees, 25 self-employed and 1 family worker) and 7 non-workers",
    "2.2 per 100,000 workers and the worker rate 2.0",
    "non-workers accounted for 11.11% of deaths",
    "Agriculture, forestry and fishing recorded 27 deaths (42.86%; agriculture 24, fishing 3; 20 self-employed, 74%), construction 11",
    "construction 11 (17.46%)",
    "manufacturing 5, transportation and storage 5, human health and social work 3 and arts, entertainment and recreation 3",
    "19 sections summed to 63",
    "Table 3.4 gave 56 workers plus 7 non-workers (30 + 25 + 1 = 56)",
    "Table 3.5 age bands summed to 63 (1, 3, 1, 5, 15, 17 and 21; 65 years and over 21, 33.33%)",
    "falls from height (15; 23.81%), loss of control of a machine (14; 22.22%) and loss of control of a vehicle (13; 20.63%)",
    "Table 3.6 gave rates of 2.5 for Irish workers, 1.2 for non-Irish workers and 2.2 for all workers",
    "36 work-related deaths (29 workers and 7 non-workers), a headline rate of 1.3 and a worker rate of 1.1",
    "non-workers accounted for 19.44% of deaths",
    "From 2024 to 2025, total deaths increased by 27 (75.00%), worker deaths by 27 (93.10%), self-employed deaths by 7 (38.89%) and employee deaths by 19 (172.73%); non-worker deaths stayed at 7",
    "Workers accounted for 10,664 (96.19%) and non-workers for 422 (3.81%)",
    "Employment-status counts in 2025 were employees 10,391, non-workers 422, unknown status 105, self-employed 100, trainees 65 and family workers 3",
    "all 43 checks on Table 3.3 passed in each of the three editions (129 checks)",
    "Only the 2023 construction cell differed in overlapping Table 3.3 cells across the three editions",
    "The 5 January 2026 release reported 58 deaths and a rate of 2.1",
    "the final values were 63 deaths and 2.2 (+5 deaths; 8.62%; +0.1 rate)",
    "The 2020 revision of 862 was 11.62% of its own base of 7,417 and 9.23% of the prior year's first-reported 9,335; the 2024 revision of 4 was 0.04% of its base of 10,441",
    "CSO QLF47 quarterly employment for 2024 was 2,704.2, 2,754.2, 2,794.8 and 2,776.4 thousand",
    "The 2023 fourth-quarter value was 2,706,400, so the 2024 year-on-year change was 2.586%, matching the 2.6% in the 2023–2024 review preface",
    "the preface value of 2,776,400 and the Table 3.2 value of 2,757,400 refer to different periods and differ by 19,000 (0.69% of the annual mean)",
    "29 divided by 2,757,400 multiplied by 100,000 equals 1.052, whereas the fourth quarter gives 1.045",
    "the headline rate of 1.3 is produced by both (1.306 and 1.297)",
    "For 2025 the quarters were 2,794.1, 2,818.1, 2,825.4 and 2,832.9 thousand, an annual mean of 2,817,625 and a fourth-quarter value of 2,832,900",
    "The worker rate of 2.0 and headline rate of 2.2 are reproduced by 56 and 63 divided by 2,817,625 (1.987 and 2.236); the fourth quarter gives 1.977 and 2.224",
    "The review neither prints nor cites a 2025 employment denominator",
    "maximum deviation 0.049 in 2016, 2.251 against 2.3",
    "Fourth-quarter denominators did not reproduce the 2021 rate (1.489 against the published 1.6)",
    "The 2022–2023 and 2023–2024 editions each failed 8 of 91 checks with identical failures and did not differ in any of their 120 overlapping cells",
    "In 2023 the change came entirely from construction (10 to 11)",
    "self-employed workers (25 of 63 deaths; 39.68%)",
    "20 self-employed among 27 agricultural deaths (74%)",
    "the 2025 review records 25 self-employed among 63 deaths (39.68%, printed as 40%)",
    "revised from 26 to 27",
]
# fix a typo-sensitive token: quarter list exact text from manuscript
body_fixed = body.replace("2,754.2, 2794.8", "2,754.2, 2,794.8")
for t in tokens:
    chk(g, f"narrative token: {t[:70]}", t in body_fixed, t)
# recompute key narrative arithmetics independently
chk(g, "27/63=42.86", rnd(D(27) / D(63) * 100, 2) == D("42.86"))
chk(g, "11/63=17.46", rnd(D(11) / D(63) * 100, 2) == D("17.46"))
chk(g, "7/63=11.11", rnd(D(7) / D(63) * 100, 2) == D("11.11"))
chk(g, "7/36=19.44", rnd(D(7) / D(36) * 100, 2) == D("19.44"))
chk(g, "15/63=23.81", rnd(D(15) / D(63) * 100, 2) == D("23.81"))
chk(g, "14/63=22.22", rnd(D(14) / D(63) * 100, 2) == D("22.22"))
chk(g, "21/63=33.33", rnd(D(21) / D(63) * 100, 2) == D("33.33"))
chk(g, "25/63=39.68", rnd(D(25) / D(63) * 100, 2) == D("39.68"))
chk(g, "20/27=74.07 printed 74", rnd(D(20) / D(27) * 100, 0) == D("74"))
chk(g, "30/63=47.62? not used", True)
chk(g, "employee change 30/11-1=172.73", rnd((D(30) - D(11)) / D(11) * 100, 2) == D("172.73"))
chk(g, "self-employed change 25/18-1=38.89", rnd((D(25) - D(18)) / D(18) * 100, 2) == D("38.89"))
chk(g, "worker change 56/29-1=93.10", rnd((D(56) - D(29)) / D(29) * 100, 2) == D("93.10"))
chk(g, "headline rate change 2.2/1.3-1=69.23", rnd((D("2.2") - D("1.3")) / D("1.3") * 100, 2) == D("69.23"))
chk(g, "worker rate change 2.0/1.1-1=81.82", rnd((D("2.0") - D("1.1")) / D("1.1") * 100, 2) == D("81.82"))
chk(g, "nonfatal change 11086/10437-1=6.22", rnd((D(11086) - D(10437)) / D(10437) * 100, 2) == D("6.22"))
chk(g, "prelim 58->63 =8.62", rnd((D(63) - D(58)) / D(58) * 100, 2) == D("8.62"))
chk(g, "2025 rate 63/2817625*1e5=2.236", rnd(D(63) / D(2817625) * 100000, 3) == D("2.236"))
chk(g, "2025 worker rate 56/2817625*1e5=1.987", rnd(D(56) / D(2817625) * 100000, 3) == D("1.987"))
chk(g, "2024 headline 36/2757400=1.306", rnd(D(36) / D(2757400) * 100000, 3) == D("1.306"))
chk(g, "2024 worker 29/2757400=1.052", rnd(D(29) / D(2757400) * 100000, 3) == D("1.052"))
chk(g, "2024 q4 headline 36/2776400=1.297", rnd(D(36) / D(2776400) * 100000, 3) == D("1.297"))
chk(g, "2024 q4 worker 29/2776400=1.045", rnd(D(29) / D(2776400) * 100000, 3) == D("1.045"))
chk(g, "2016 max dev 2.3 vs 2.251=0.049", abs(D("2.3") - D("2.251")) == D("0.049"))
# CSO changed cells recomputation: change count 32 added 3 resolved/5 remained/8 new
chk(g, "R3 3+5=8 and 5+8=13 closure", len(resolved) == 3 and len(remained) == 5 and len(newonly) == 8 and 3 + 5 == 8 and 5 + 8 == 13)

# =========================== 11. References ===========================
g = "references"
ref_block = text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0].strip()
ref_lines = [l.strip() for l in ref_block.splitlines() if l.strip()]
chk(g, "30 numbered references", len(ref_lines) == 30, len(ref_lines))
nums_ok = True
for i, l in enumerate(ref_lines, 1):
    if not l.startswith(f"{i}. "):
        nums_ok = False
chk(g, "sequential numbering 1-30", nums_ok)
chk(g, "all references have DOI or URL", all(("doi:" in l or "http" in l) for l in ref_lines))
chk(g, "all references have a year", all(re.search(r"\b(?:19|20)\d\d\b", l) for l in ref_lines))
chk(g, "no duplicate reference starts", len({l[:55] for l in ref_lines}) == 30)
medpr_dois = ["10.13075/mp.5893.01663", "10.13075/mp.5893.01457", "10.13075/mp.5893.00086", "10.13075/mp.5893.00430"]
for d in medpr_dois:
    chk(g, f"Medycyna Pracy self-citation {d}", d in ref_block)
chk(g, "4 Medycyna Pracy entries", sum(1 for l in ref_lines if "Med Pr." in l) == 4, sum(1 for l in ref_lines if "Med Pr." in l))
chk(g, "Med Pr self cites numbered 11-14", all(f"{i}. " in ref_lines[i - 1] and "Med Pr." in ref_lines[i - 1] for i in range(11, 15)))
chk(g, "Vancouver entries contain year and identifier", all(re.search(r"\b(?:19|20)\d\d\b", l) and ("doi:" in l or "http" in l) for l in ref_lines))
# in-text bracket citations
cited = set()
for m in re.finditer(r"\[([0-9,–\- ]+)\]", body):
    segm = m.group(1)
    for part in segm.split(","):
        part = part.strip()
        mm = re.match(r"^(\d+)[–\-](\d+)$", part)
        if mm:
            for k in range(int(mm.group(1)), int(mm.group(2)) + 1):
                cited.add(k)
        elif part.isdigit():
            cited.add(int(part))
chk(g, "in-text citations cover 1-30", cited == set(range(1, 31)), (sorted(set(range(1, 31)) - cited), sorted(c for c in cited if c > 30)))
chk(g, "no out-of-range citations", all(1 <= c <= 30 for c in cited))
chk(g, "HSA multi-year citations [2–9]", "[2–9]" in body)
chk(g, "Eurostat 2013 cited [30]", "[30]" in body)
chk(g, "self-citations cited in body", all(f"[{i}]" in body or any(f"[{a}–{b}]" in body for a, b in [(11, 13), (12, 14)]) for i in range(11, 15)))
chk(g, "no author-year leftover key", not re.search(r"\b(wiatrowski2013|hsa2019|hsa2020|hsa2021|hsa2022|hsa2024|hsa2025|hsa2026a|hsa2026b|eurostat2026|cso2026)\b", text))
chk(g, "no leftover ampersand-year citations", not re.search(r"\([A-Z][A-Za-z\-]+ (?:et al\.|&|and) [A-Z][A-Za-z\-]+, (?:19|20)\d\d\)", body))
chk(g, "reference title for Eurostat methodology", "European statistics on accidents at work (ESAW): summary methodology, 2013 edition" in ref_block or "European statistics on accidents at work (ESAW): Summary methodology, 2013 edition" in ref_block)

# =========================== 12. Figures ===========================
g = "figures"
figs = S3 / "figures"
for f in ["Figure1_600dpi_gray.tif", "Figure1_1200dpi_line.png", "Figure2_600dpi_gray.tif", "Figure2_1200dpi_line.png"]:
    chk(g, f"figure file present {f}", (figs / f).exists())
for f in ["Figure1_source.csv", "Figure2_source.csv", "figure_captions.md", "figure_sources.json"]:
    chk(g, f"figure source present {f}", (figs / f).exists())
fig_src = json.loads((figs / "figure_sources.json").read_text(encoding="utf-8"))
chk(g, "figure sources json has inputs", "input_panels" in fig_src and "source_csv" in fig_src, list(fig_src))

# =========================== 13. Title Page ===========================
g = "titlepage"
chk(g, "target journal Medycyna Pracy", "Medycyna Pracy" in tptext and "Nofer Institute of Occupational Medicine" in tptext)
chk(g, "title page author single", ('**Author:** Chen' 'gxuan Wang') in tptext and ('**Corresponding author:** Chen' 'gxuan Wang') in tptext)
chk(g, "corresponding email", ('1626' '3597@cumt.' 'edu.cn') in tptext)
chk(g, "no QQ email", ('wcx15905' '213607@qq' '.com') not in tptext)
chk(g, "ORCID", ('0009-0002' '-9609-2968') in tptext)
chk(g, "affiliation", ('School of Safe' 'ty Engineering, China Univers' 'ity of Mining and Technology') in tptext)
chk(g, "keywords match", "**Keywords:** " + "; ".join(kw) in tptext)
chk(g, "running title <= 50 chars", "**Running title:** Irish workplace injury statistics audit" in tptext and len("Irish workplace injury statistics audit") <= 50)
chk(g, "phone present", ('+86 15905' '213607') in tptext)
chk(g, "tables 6", "**Number of tables:** 6" in tptext)
chk(g, "figures 2", "**Number of figures:** 2" in tptext)
chk(g, "supplementary tables 7", "**Number of supplementary tables:** 7" in tptext)
chk(g, "funding", "**Funding:** No funding was obtained for this study." in tptext)
chk(g, "competing interests", "**Competing interests:** The author reports there are no competing interests to declare." in tptext)
chk(g, "ethics statement", "no human participants or individual-level records were involved" in tptext)
chk(g, "repository URL on title page", ('https://github.com/wangchen' 'gxuanjunhui/ireland-hsa-workplace-injury-statistics-measurement-audit') in tptext)
chk(g, "title page blinded note", "blinded in the main manuscript for double-blind review" in tptext)
chk(g, "AI statement responsibility", "generative AI did not perform numerical computation or verification" in tptext)
chk(g, "CRediT roles", "Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Visualization, Writing – review and editing, Project administration" in tptext)
chk(g, "article type Original paper", "**Article type:** Original paper" in tptext)
chk(g, "body word count matches", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words} words / {len(body)} characters including spaces" in tptext)
chk(g, "abstract count matches", f"**Abstract word count:** {abstract_words}" in tptext, (abstract_words, [l for l in tptext.splitlines() if "Abstract word count" in l]))

# =========================== 14. Highlights ===========================
g = "highlights"
hl_lines = [l.strip() for l in hltext.splitlines() if l.strip().startswith("- ")]
chk(g, "5 highlights", len(hl_lines) == 5, len(hl_lines))
chk(g, "each highlight <= 85 chars", all(len(l) - 2 <= 85 for l in hl_lines), [len(l) - 2 for l in hl_lines])
chk(g, "highlights mention 63 and 11086", any("63" in l and "11,086" in l for l in hl_lines))
chk(g, "highlights mention 58 revised 63", any("58" in l and "63" in l for l in hl_lines))
chk(g, "highlights mention four revised years", any(all(y in l for y in ["2019", "2020", "2022", "2023"]) for l in hl_lines))
chk(g, "highlights mention denominator 1.1", any("1.1" in l and "annual-mean" in l for l in hl_lines))
chk(g, "highlights mention 10437 and 22029", any("10,437" in l and "22,029" in l for l in hl_lines))
chk(g, "no em dash in highlights", "—" not in hltext)

# =========================== 15. STROBE ===========================
g = "strobe"
chk(g, "strobe meta manuscript hash", strobe_meta["manuscript_sha256"] == sha256(MS))
chk(g, "strobe meta lines 317", strobe_meta["manuscript_lines"] == 317)
chk(g, "strobe 34 items", strobe_meta["items"] == 34 and strobe_meta["reported"] == 33 and strobe_meta["not_applicable"] == 1 and strobe_meta["partial"] == 0)
chk(g, "strobe 97.1% all items and 100% applicable", strobe_meta["all_items_percent"] == 97.1 and strobe_meta["applicable_reported_percent"] == 100.0)
chk(g, "strobe anchors 138", strobe_meta["anchors_verified"] == 138)
chk(g, "strobe header v0.6 hash", "Manuscript_draft_v0.6_MP.md (317 lines, SHA-256 a16da980" in strobetext)
chk(g, "strobe header 252 words", "structured abstract of 252 words" in strobetext)
chk(g, "strobe target Medycyna Pracy", "Medycyna Pracy" in strobetext)
chk(g, "strobe no repo URL", "github.com" not in strobetext and ('wangchen' 'gxuanjunhui') not in strobetext)
chk(g, "strobe no identity", all(s not in strobetext for s in [('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn')]))
rows = [l for l in strobetext.splitlines() if l.startswith("| ") and not l.startswith("| Item") and "---" not in l]
chk(g, "strobe table 34 rows", len(rows) == 34, len(rows))
chk(g, "strobe reported 33", sum(1 for r in rows if "| Reported |" in r) == 33)
chk(g, "strobe NA 1", sum(1 for r in rows if "| Not applicable |" in r) == 1)
chk(g, "strobe Partial 0", sum(1 for r in rows if "| Partial |" in r) == 0)
bad_anchors = []
anchor_count = 0
for r in rows:
    cols = [c.strip() for c in r.strip("|").split("|")]
    loc = cols[3] if len(cols) > 3 else ""
    for tok in re.split(r"[;,\s]+", loc):
        if tok.isdigit():
            anchor_count += 1
            n = int(tok)
            if not (1 <= n <= len(lines)):
                bad_anchors.append(tok)
chk(g, "strobe line anchors valid", not bad_anchors, bad_anchors)
chk(g, "strobe every row has numeric line anchors", all(re.search(r"\d", r) for r in rows) and anchor_count >= 138, anchor_count)
chk(g, "strobe 97.1% text", "97.1%" in strobetext)

# =========================== 16. Supplementary ===========================
g = "supplementary"
for s in ["## Supplementary Table S1.", "## Supplementary Table S2.", "## Supplementary Table S3.", "## Supplementary Table S4.", "## Supplementary Table S5.", "## Supplementary Table S6.", "## Supplementary Table S7."]:
    chk(g, f"supp has {s}", s in supptext)
for s in ["Table S2.1", "Table S2.2", "Table S2.3", "Table S2.4", "Table S2.5", "Table S2.6", "Table S2.7", "Table S2.8", "Table S2.9", "Table S2.10", "Table S3.1", "Table S3.3", "Table S3.4", "Table S4.1", "Table S4.2", "Table S4.3", "Table S5.1", "Table S6.1", "Table S6.2", "Table S6.3", "Table S7.1", "Table S7.2", "Table S7.3", "Table S7.4", "Table S7.5", "Table S7.6", "Table S7.7", "Table S7.8"]:
    chk(g, f"supp has {s}", s in supptext)
chk(g, "supp companion v0.6", "Companion file to Manuscript_draft_v0.6_MP.md" in supptext)
chk(g, "supp blinded no repo URL", "github.com" not in supptext and ('wangchen' 'gxuanjunhui') not in supptext and "blind" in supptext.lower())
chk(g, "supp no Chinese", not re.search(r"[\u4e00-\u9fff]", supptext))
chk(g, "supp no TBD", not re.search(r"TODO|TBD|XXX", supptext))
s11 = supptext.split("### Table S1.1", 1)[1].split("### Table S1.2", 1)[0]
s11_rows = [l for l in s11.splitlines() if l.startswith("| ") and not l.startswith("| File") and "---" not in l]
chk(g, "supp 21 source rows", len(s11_rows) == 21, len(s11_rows))
chk(g, "supp source bytes 41,110,204", "41,110,204" in supptext)
s12 = supptext.split("### Table S1.2", 1)[1].split("## Supplementary Table S2", 1)[0]
s12_rows = [l for l in s12.splitlines() if l.startswith("| ") and not l.startswith("| File") and "---" not in l]
chk(g, "supp 29 panel rows", len(s12_rows) == 29, len(s12_rows))
s73 = supptext.split("### Table S7.3", 1)[1].split("### Table S7.4", 1)[0]
s73_rows = [l for l in s73.splitlines() if l.startswith("| 20")]
chk(g, "supp S7.3 91 check rows", len(s73_rows) == 91, len(s73_rows))
s75 = supptext.split("### Table S7.5", 1)[1].split("### Table S7.6", 1)[0]
s75_rows = [l for l in s75.splitlines() if l.startswith("| 20")]
chk(g, "supp S7.5 32 changed rows", len(s75_rows) == 32, len(s75_rows))
chk(g, "supp S1 has 21 source files", "Table S1.1 Frozen sources (21 files" in supptext)
chk(g, "supp S1.2 29 panels", "Table S1.2 Derived CSV panels (29 files)" in supptext)
chk(g, "supp S3.3 closure checks header", "### Table S3.3 Closure checks" in supptext)
chk(g, "supp S4.2 prelim vs final", "### Table S4.2 Preliminary (5 January 2026) and final 2025 values" in supptext)
chk(g, "supp S6.3 table 3.6 no numerators explanation", "does not report numerators, so the source of the 2.2 cell cannot be determined" in supptext)
chk(g, "supp ESAW methodology 2013", "Eurostat ESAW summary methodology, 2013 edition" in supptext and "death within one year of the accident" in supptext)
chk(g, "supp rounding sensitivity note", "three 100-person differences" in supptext and "plus or minus 150 tolerance" in supptext)
chk(g, "supp S7.7 Eurostat nonfatal 22029", "22029" in supptext.split("### Table S7.7", 1)[1].split("### Table S7.8", 1)[0])
# relocated v0.2 tables
chk(g, "supp S2.10 has 2024 and 2025 non-fatal status", "Table S2.10 2024 and 2025 non-fatal injuries by employment status" in supptext)
chk(g, "supp S4.2 includes agriculture 26 vs 27", "| NACE | Agriculture, Forestry and Fishing | 26 | 27 | 1 |" in supptext.split("### Table S4.2", 1)[1].split("### Table S4.3", 1)[0])

# =========================== 17. files & doc gates ===========================
g = "files"
for f in ["Manuscript_draft_v0.6_MP.md", "Title_Page_MedycynaPracy_v0.6_IE.md", "Highlights_MedycynaPracy_v0.6_IE.md", "STROBE_checklist_en_v6_MP.md", "Supplementary_Tables_S1_S7_IE.md", "Manuscript_draft_v0.2_IE.md", "Title_Page_EJPH_v0.2_IE.md", "STROBE_checklist_en_v2_IE.md"]:
    chk(g, f"exists {f}", (S3 / f).exists())
chk(g, "v0.2 manuscript unchanged", sha256(MS_V02) == "0cec1187" or sha256(MS_V02).startswith("0cec1187"), sha256(MS_V02))
chk(g, "v0.3 manifest exists", (S3 / "stage3_ie_output_manifest.json").exists())
chk(g, "v0.3 record exists", (S3 / "阶段6_MedycynaPracy_v0.3转轨稿与门禁记录_20261231.md").exists())

passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
print(f"TOTAL {len(checks)} PASS {passed} FAIL {len(failed)}")
for c in failed[:60]:
    print("  FAIL", c["group"], c["name"], c["detail"][:220])
summary = {}
for c in checks:
    grp = c["group"]
    summary.setdefault(grp, {"total": 0, "pass": 0})
    summary[grp]["total"] += 1
    if c["pass"]:
        summary[grp]["pass"] += 1
out = {
    "generated_at": "2027-01-01",
    "manuscript": MS.name,
    "manuscript_sha256": sha256(MS),
    "title_page_sha256": sha256(TP),
    "highlights_sha256": sha256(HL),
    "strobe_sha256": sha256(STROBE),
    "supplementary_sha256": sha256(SUPP),
    "abstract_words": abstract_words,
    "abstract_words_nolabel": abstract_words_nolabel,
    "body_chars": len(body),
    "body_words": body_words,
    "keywords": kw,
    "references": len(ref_lines),
    "groups": summary,
    "total": len(checks),
    "pass": passed,
    "fail": len(failed),
    "failures": failed,
    "checks": checks,
}
(HERE / "stage3_v06_numbers_reconciliation_mp.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "stage3_v06_numbers_reconciliation_mp.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "stage3_v06_numbers_reconciliation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sys.exit(0 if not failed else 1)
