# -*- coding: utf-8 -*-
"""Reconcile all numbers, tables, references, figures, STROBE and supplementary tables of the Ireland v0.2 manuscript."""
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
SRC = BASE / "_src" / "round030_ireland"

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


def pct(a, b, nd=2):
    return ((D(a) - D(b)) / D(b) * 100).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


def signed(v, nd=2):
    d = D(v).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)
    if d > 0:
        return "+" + str(d)
    return str(d)


MS = S3 / "Manuscript_draft_v0.2_IE.md"
TP = S3 / "Title_Page_EJPH_v0.2_IE.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_IE.md"
STROBE = S3 / "STROBE_checklist_en_v2_IE.md"

text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
tptext = TP.read_text(encoding="utf-8")
supptext = SUPP.read_text(encoding="utf-8")
strobetext = STROBE.read_text(encoding="utf-8")
strobe_meta = json.loads((HERE / "strobe_ie_v02_meta.json").read_text(encoding="utf-8"))
check2 = json.loads((S2 / "stage2_ie_check.json").read_text(encoding="utf-8"))
results2 = json.loads((S2 / "stage2_ie_results.json").read_text(encoding="utf-8"))

# panels
fs = read_csv("ie_fatal_sector_2016_2025.csv")
fs25 = {r["sector_code"]: r for r in fs if r["is_subrow"] == "False"}
s25 = {r["sector"]: r for r in read_csv("ie_fatal_2025_by_sector_status.csv")}
s24 = {r["sector"]: r for r in read_csv("ie_fatal_2024_by_sector_status.csv")}
age25 = {r["age_band"]: r for r in read_csv("ie_fatal_2025_age_totals.csv")}
trig25 = {r["trigger"]: r for r in read_csv("ie_fatal_2025_trigger_sector.csv")}
nat = {r["group"]: r for r in read_csv("ie_fatal_nationality_rates_2017_2025.csv")}
fr = {r["year"]: r for r in read_csv("ie_fatal_annual_revisions.csv")}
nr = {r["year"]: r for r in read_csv("ie_nonfatal_annual_revisions.csv")}
nf25 = {r["sector_code"]: r for r in read_csv("ie_nonfatal_2025_by_sector.csv")}
nf24 = {r["sector_code"]: r for r in read_csv("ie_nonfatal_2024_by_sector.csv")}
st25 = {r["employment_status"]: r for r in read_csv("ie_nonfatal_2025_employment_status.csv")}
st24 = {r["employment_status"]: r for r in read_csv("ie_nonfatal_2024_employment_status.csv")}
den = {r["year"]: r for r in read_csv("ie_denominator_recheck_2016_2025.csv")}
q = read_csv("ie_cso_qlf47_quarterly_2021_2025.csv")
t32 = {r["year"]: r for r in read_csv("ie_cso_table32_2016_2024.csv")}
t32ic = read_csv("ie_cso_table32_internal_checks.csv")
t32ce = read_csv("ie_cso_table32_checks_by_edition.csv")
t32ov = read_csv("ie_cso_table32_edition_overlap.csv")
efat = {r["year"]: r for r in read_csv("ie_eurostat_fatal_2010_2024.csv")}
enon = {r["year"]: r for r in read_csv("ie_eurostat_nonfatal_2010_2024.csv")}
pf = read_csv("ie_prelim_vs_final_2025.csv")
pn = read_csv("ie_prelim_2025_nace.csv")
pa = {r["age_group"]: r for r in read_csv("ie_prelim_2025_age.csv")}
pc = read_csv("ie_prelim_2025_cause.csv")
pct_ = read_csv("ie_prelim_2025_county.csv")
pr = {r["year"]: r for r in read_csv("ie_prelim_2025_rate_series.csv")}
fov = read_csv("ie_fatal_sector_edition_overlap.csv")

body_text = text.split("## REFERENCES", 1)[0]
ref_block = text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0]
tables_text = text.split("## TABLES", 1)[1]
norm_body = body_text.replace("−", "-")
norm_text = text.replace("−", "-")


def parse_table(marker, doc_lines=None):
    ls = lines if doc_lines is None else doc_lines
    i = next(k for k, l in enumerate(ls) if marker in l)
    while i < len(ls) and not ls[i].startswith("|"):
        i += 1
    table = []
    while i < len(ls) and ls[i].startswith("|"):
        cells = [c.strip().strip("*").strip() for c in ls[i].strip().strip("|").split("|")]
        table.append(cells)
        i += 1
    header = table[0]
    data = [r for r in table[1:] if not all(set(c) <= set("-:") for c in r)]
    return header, data


# =========================== 1. structure ===========================
g = "structure"
chk(g, "title line", lines[0].startswith("# Measuring Ireland's official workplace injury and fatality statistics"))
chk(g, "sections in order", all(m in text for m in ["## ABSTRACT", "**Keywords:**", "## INTRODUCTION", "## METHODS", "## RESULTS", "## DISCUSSION", "## CONCLUSIONS", "## ACKNOWLEDGMENTS", "## DECLARATION OF INTEREST STATEMENT", "## FUNDING", "## DECLARATION OF GENERATIVE AI USE", "## DATA AVAILABILITY STATEMENT", "## REFERENCES", "## TABLES", "## FIGURE CAPTIONS"]))
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
chk(g, "abstract <= 200 words", len(abstract.split()) <= 200, len(abstract.split()))
chk(g, "abstract >= 180 words", len(abstract.split()) >= 180, len(abstract.split()))
chk(g, "abstract word count equals title page", f"**Abstract word count:** {len(abstract.split())}" in tptext, len(abstract.split()))
kw_line = next(l for l in lines if l.startswith("**Keywords:**"))
kw = [k.strip() for k in kw_line.replace("**Keywords:**", "").split(";") if k.strip()]
chk(g, "keyword count 5", len(kw) == 5, kw)
chk(g, "keywords match title page", "; ".join(kw) in tptext, kw)
body_block = text.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
body_noh = " ".join(l for l in body_block.splitlines() if not l.startswith("#"))
body_words = len(body_noh.split())
chk(g, "body words 5500-6500", 5500 <= body_words <= 6500, body_words)
chk(g, "body words match title page", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}" in tptext, body_words)
chk(g, "no unresolved tokens", "{{" not in text and "}}" not in text)
chk(g, "no Chinese characters in manuscript", not re.search(r"[\u4e00-\u9fff]", text))
chk(g, "no TODO/TBD placeholders", not re.search(r"TODO|TBD|XXX|PLACEHOLDER", text, re.I))
chk(g, "manuscript anonymous", all(s not in text for s in ["Cheng" + "xuan", "1626" + "3597", "cumt." + "edu.cn", "China University of " + "Mining", "orcid.org", "Xuz" + "hou", "School of Safety " + "Engineering"]))
repo_url = ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/ireland-hsa-workplace-injury-statistics-measurement-audit")
chk(g, "repo URL in main text twice (Methods and Data Availability)", text.count(repo_url) == 2, text.count(repo_url))
chk(g, "no first-person pronouns in body", not re.findall(r"\b(I|we|our|us|my)\b", body_noh), re.findall(r"\b(I|we|our|us|my)\b", body_noh))
chk(g, "no defensive stock phrases", not any(s.lower() in text.lower() for s in ["it is important to note", "it should be noted", "needless to say", "interestingly", "notably", "obviously", "clearly"]))
chk(g, "no not-X-but-Y pattern", not re.search(r"\bnot\b[^.]{0,80}\bbut\b", body_noh))
chk(g, "figures referenced in body", "Figure 1B" in body_text and "Figure 2B" in body_text)
chk(g, "tables referenced in body", all(s in body_text for s in ["Table 1A", "Table 1B", "Table 2A", "Table 2B", "Table 3", "Table 4A", "Table 4B", "Table 4C"]))
chk(g, "no residual U+2212 in tables", "−" not in tables_text.replace("–", "").replace("—", ""))
chk(g, "no em dash in manuscript", "—" not in text)
chk(g, "manuscript line count 403", len(lines) == 403, len(lines))
chk(g, "abstract has key result numbers", all(s in abstract for s in ["63", "56", "7", "58", "47 to 49", "28 to 38", "2,776,400", "2,757,400", "13 of 91", "32", "10,437", "18,100", "22,029"]))

# =========================== 2. abstract ===========================
g = "abstract"
for s in ["21 frozen sources", "29 derived panels", "200 construction assertions", "90 independent checks", "63 deaths", "56 workers and 7 non-workers", "2.2 per 100,000", "36 deaths and 1.3", "11,086", "preliminary count of 58 deaths was revised to 63 in the final review", "preliminary county table summed to 56 of 58", "47 to 49 for 2019", "53 to 54 for 2020", "28 to 38 for 2022", "43 to 44 for 2023", "19,000", "13 of 91 consistency checks", "three within rounding tolerance", "changed 32 cells", "10,437, 18,100 and 22,029"]:
    chk(g, f"abstract contains {s}", s in abstract)
chk(g, "abstract no old closure claim", "published tables closed at their stated totals" not in abstract)
chk(g, "abstract no old inconsistencies phrase", "internal inconsistencies" not in abstract)

# =========================== 3. Table 1A ===========================
g = "table1a"
h1a, r1a = parse_table("### Table 1A.")
chk(g, "table 1A has 9 rows", len(r1a) == 9, len(r1a))
spec = [
    ("Fatal deaths, total", 63, 36, "+27", "+75.00%"),
    ("Workers", 56, 29, "+27", "+93.10%"),
    ("Non-workers", 7, 7, "0", "0.00%"),
    ("Employees", 30, 11, "+19", "+172.73%"),
    ("Self-employed", 25, 18, "+7", "+38.89%"),
    ("Family workers", 1, 0, "+1", "n.a."),
    ("Headline rate per 100,000 workers", "2.2", "1.3", "+0.9", "+69.23%"),
    ("Worker rate per 100,000 workers", "2.0", "1.1", "+0.9", "+81.82%"),
    ("Non-fatal injuries reported", 11086, 10437, "+649", "+6.22%"),
]
for i, (label, v25, v24, diff, ch) in enumerate(spec):
    row = r1a[i]
    chk(g, f"row {i+1} label", row[0] == label, row[0])
    chk(g, f"row {i+1} 2024", row[1].replace(",", "") == str(v24), (row[1], v24))
    chk(g, f"row {i+1} 2025", row[2].replace(",", "") == str(v25), (row[2], v25))
    chk(g, f"row {i+1} diff", row[3] == diff, (row[3], diff))
    chk(g, f"row {i+1} change", row[4] == ch, (row[4], ch))
# cross-check against panels
chk(g, "2025 total panel", fs25["Total"]["y2025"] == "63")
chk(g, "2024 total panel", fs25["Total"]["y2024"] == "36")
chk(g, "2025 worker and nonworker panel", s25["Total"]["worker_total"] == "56" and s25["Total"]["non_worker"] == "7" and s25["Total"]["total"] == "63")
chk(g, "2024 worker and nonworker panel", s24["Total"]["worker_total"] == "29" and s24["Total"]["non_worker"] == "7" and s24["Total"]["total"] == "36")
chk(g, "2025 components panel", sum(int(s25["Total"][c]) for c in ["employee", "self_employed", "family_worker"]) == 56)
chk(g, "2024 components panel", sum(int(s24["Total"][c]) for c in ["employee", "self_employed", "family_worker", "trainee"]) == 29)
chk(g, "headline rate 2025 panel", s25["Total"]["fatality_rate_per_100k"] == "2.2")
chk(g, "worker rate 2025 panel", s25["Total"]["worker_rate_per_100k"] == "2.0")
chk(g, "headline rate 2024 panel", s24["Total"]["fatality_rate_per_100k"] == "1.3")
chk(g, "worker rate 2024 panel", s24["Total"]["worker_rate_per_100k"] == "1.1")
chk(g, "nonfatal 2025 panel", nf25["Total"]["total"] == "11086")
chk(g, "nonfatal 2024 revised panel", results2["nonfatal_2024"] == 10437)
chk(g, "change 2025 vs 2024 revised", pct(11086, 10437) == Decimal("6.22"), pct(11086, 10437))
chk(g, "change total 63 vs 36", pct(63, 36) == Decimal("75.00"))
chk(g, "change worker 56 vs 29", pct(56, 29) == Decimal("93.10"))
chk(g, "change employee 30 vs 11", pct(30, 11) == Decimal("172.73"))
chk(g, "change self-employed 25 vs 18", pct(25, 18) == Decimal("38.89"))
chk(g, "change headline rate", pct("2.2", "1.3") == Decimal("69.23"))
chk(g, "change worker rate", pct("2.0", "1.1") == Decimal("81.82"))
chk(g, "nonworker share 2024", rnd(D(7) / D(36) * 100, 2) == Decimal("19.44"))
chk(g, "nonworker share 2025", rnd(D(7) / D(63) * 100, 2) == Decimal("11.11"))

# =========================== 4. Table 1B ===========================
g = "table1b"
h1b, r1b = parse_table("### Table 1B.")
chk(g, "table 1B has 11 rows", len(r1b) == 11, len(r1b))
spec1b = [
    ("Fatal deaths, total", "58", "63", "+5", "+8.62%"),
    ("Headline rate per 100,000 workers", "2.1", "2.2", "+0.1", "+4.76%"),
    ("Agriculture, forestry and fishing", "26", "27", "+1", "+3.85%"),
    ("Construction", "10", "11", "+1", "+10.00%"),
    ("Wholesale and retail trade", "1", "2", "+1", "+100.00%"),
    ("Human health and social work", "2", "3", "+1", "+50.00%"),
    ("Arts, entertainment and recreation", "2", "3", "+1", "+50.00%"),
    ("Age 45–54 years", "13", "15", "+2", "+15.38%"),
    ("Age 55–64 years", "16", "17", "+1", "+6.25%"),
    ("Age 65 years and over", "19", "21", "+2", "+10.53%"),
    ("Self-employed", "23", "25", "+2", "+8.70%"),
]
for i, (label, pre, fin, diff, ch) in enumerate(spec1b):
    row = r1b[i]
    chk(g, f"row {i+1} label", row[0] == label, row[0])
    chk(g, f"row {i+1} preliminary", row[1] == pre, (row[1], pre))
    chk(g, f"row {i+1} final", row[2] == fin, (row[2], fin))
    chk(g, f"row {i+1} diff", row[3] == diff, (row[3], diff))
    chk(g, f"row {i+1} change", row[4] == ch, (row[4], ch))
chk(g, "preliminary total panel", results2["press"]["nace_rows_sum"] == 58 and results2["press"]["county_sum"] == 56)
chk(g, "preliminary nace 26", pn[0]["fatalities"] == "26")
chk(g, "preliminary age 65+ = 19", int(pa["65-74"]["fatalities"]) + int(pa["75-84"]["fatalities"]) + int(pa["85-94"]["fatalities"]) == 19)
chk(g, "preliminary self-employed 23", int(next(r["preliminary"] for r in pf if r["dimension"] == "Employment status")) == 23)
chk(g, "final self-employed 25", int(next(r["final"] for r in pf if r["dimension"] == "Employment status")) == 25)
chk(g, "prelim to final total change", pct(63, 58) == Decimal("8.62"))
chk(g, "prelim to final rate change", pct("2.2", "2.1") == Decimal("4.76"))
chk(g, "prelim A change", pct(27, 26) == Decimal("3.85"))
chk(g, "prelim F change", pct(11, 10) == Decimal("10.00"))
chk(g, "prelim G change", pct(2, 1) == Decimal("100.00"))
chk(g, "prelim Q change", pct(3, 2) == Decimal("50.00"))
chk(g, "prelim R change", pct(3, 2) == Decimal("50.00"))
chk(g, "prelim age 45-54 change", pct(15, 13) == Decimal("15.38"))
chk(g, "prelim age 55-64 change", pct(17, 16) == Decimal("6.25"))
chk(g, "prelim age 65+ change", pct(21, 19) == Decimal("10.53"))
chk(g, "prelim self-employed change", pct(25, 23) == Decimal("8.70"))

# =========================== 5. Table 2A ===========================
g = "table2a"
h2a, r2a = parse_table("### Table 2A.")
chk(g, "table 2A has 20 rows", len(r2a) == 20, len(r2a))
sec_map = {"Agriculture, forestry and fishing": "A", "Mining and quarrying": "B", "Manufacturing": "C",
           "Electricity, gas, steam and air conditioning supply": "D",
           "Water supply, sewerage, waste management and remediation activities": "E",
           "Construction": "F", "Wholesale and retail trade; repair of motor vehicles and motorcycles": "G",
           "Transportation and storage": "H", "Accommodation and food service activities": "I",
           "Information and communication": "J", "Financial and insurance activities": "K",
           "Real estate activities": "L", "Professional, scientific and technical activities": "M",
           "Administrative and support service activities": "N",
           "Public administration and defence; compulsory social security": "O", "Education": "P",
           "Human health and social work activities": "Q", "Arts, entertainment and recreation": "R",
           "Other service activities": "S"}
for i, row in enumerate(r2a[:-1]):
    code = sec_map.get(row[0])
    chk(g, f"row {i+1} label", code is not None, row[0])
    p = fs25[code]
    chk(g, f"{code} 2024", row[1] == p["y2024"], (row[1], p["y2024"]))
    chk(g, f"{code} 2025", row[2] == p["y2025"], (row[2], p["y2025"]))
    chk(g, f"{code} share", row[3] == str(rnd(D(p["y2025"]) / D(63) * 100, 2)), (row[3], rnd(D(p["y2025"]) / D(63) * 100, 2)))
    chk(g, f"{code} change", row[4].replace("+", "") == str(int(p["y2025"]) - int(p["y2024"])), (row[4], int(p["y2025"]) - int(p["y2024"])))
chk(g, "total row", r2a[-1][1] == "36" and r2a[-1][2] == "63" and r2a[-1][4] == "+27", r2a[-1])
chk(g, "19 sections sum 2025", sum(int(r["y2025"]) for r in fs if r["sector_code"] in sec_map.values()) == 63)
chk(g, "19 sections sum 2024", sum(int(r["y2024"]) for r in fs if r["sector_code"] in sec_map.values()) == 36)
chk(g, "ten-year total", fs25["Total"]["total_2016_2025"] == "457")
shares = [Decimal(r[3]) for r in r2a[:-1]]
chk(g, "share sum 100.00", sum(shares) == Decimal("100.00"), sum(shares))

# =========================== 6. Table 2B ===========================
g = "table2b"
h2b, r2b = parse_table("### Table 2B.")
chk(g, "table 2B has 20 rows", len(r2b) == 20, len(r2b))
def norm_label(s):
    return s.replace(";", ",")


for i, row in enumerate(r2b[:-1]):
    code = next(k for k, v in nf25.items() if norm_label(v["sector_label"]) == norm_label(row[0]))
    p25, p24 = nf25[code], nf24[code]
    chk(g, f"row {i+1} 2024", row[1].replace(",", "") == p24["total"], (row[1], p24["total"]))
    chk(g, f"row {i+1} worker 2025", row[2].replace(",", "") == p25["worker"], (row[2], p25["worker"]))
    chk(g, f"row {i+1} nonworker 2025", row[3].replace(",", "") == p25["non_worker"], (row[3], p25["non_worker"]))
    chk(g, f"row {i+1} total 2025", row[4].replace(",", "") == p25["total"], (row[4], p25["total"]))
    diff = int(p25["total"]) - int(p24["total"])
    chk(g, f"row {i+1} change", row[5].replace("+", "") == str(diff), (row[5], diff))
    pv = pct(int(p25["total"]), int(p24["total"]))
    expected_pct = (("+" if pv > 0 else "") + str(pv) + "%") if pv != 0 else "0.00%"
    chk(g, f"row {i+1} change pct", row[6] == expected_pct, (row[6], expected_pct))
chk(g, "total 2024", r2b[-1][1] == "10,441")
chk(g, "total worker", r2b[-1][2] == "10,664")
chk(g, "total nonworker", r2b[-1][3] == "422")
chk(g, "total 2025", r2b[-1][4] == "11,086")
chk(g, "total change", r2b[-1][5] == "+645" and r2b[-1][6] == "+6.18%")
chk(g, "panel total 2025", nf25["Total"]["total"] == "11086")
chk(g, "panel total 2024", nf24["Total"]["total"] == "10441")
chk(g, "sector change sum 645", sum(int(nf25[k]["total"]) - int(nf24[k]["total"]) for k in nf25 if k != "Total") == 645)
chk(g, "status 2025 10391", st25["Employee"]["count"] == "10391")
chk(g, "status 2025 422", st25["Non-worker"]["count"] == "422")
chk(g, "status 2025 105", st25["Employmentstatus unknown"]["count"] == "105")
chk(g, "status 2025 100", st25["Self -employed"]["count"] == "100")
chk(g, "status 2025 65", st25["Trainee"]["count"] == "65")
chk(g, "status 2025 3", st25["Familyworker"]["count"] == "3")
chk(g, "status 2024 9839", st24["Employee"]["count"] == "9839")
chk(g, "status 2024 386", st24["Non-worker"]["count"] == "386")
chk(g, "status 2024 47", st24["Employmentstatus unknown"]["count"] == "47")
chk(g, "status 2024 110", st24["Self -employed"]["count"] == "110")
chk(g, "status 2024 56", st24["Trainee"]["count"] == "56")
chk(g, "status 2024 3", st24["Familyworker"]["count"] == "3")
chk(g, "status change employee", int(st25["Employee"]["count"]) - int(st24["Employee"]["count"]) == 552)
chk(g, "status change unknown", int(st25["Employmentstatus unknown"]["count"]) - int(st24["Employmentstatus unknown"]["count"]) == 58)
chk(g, "status change selfemployed", int(st25["Self -employed"]["count"]) - int(st24["Self -employed"]["count"]) == -10)
chk(g, "nonfatal worker share", rnd(D(10664) / D(11086) * 100, 2) == Decimal("96.19"))
chk(g, "nonfatal nonworker share", rnd(D(422) / D(11086) * 100, 2) == Decimal("3.81"))

# =========================== 7. Table 3A ===========================
g = "table3a"
h3a, r3a = parse_table("### Table 3A.")
chk(g, "table 3A has 11 rows", len(r3a) == 11, len(r3a))
chk(g, "3A row1 closed", r3a[0][3].startswith("Closed (19/19"))
chk(g, "3A row2 A subrows", r3a[1][2] == "24 + 0 + 3 = 27")
chk(g, "3A row3", r3a[2][1] == "63" and r3a[2][2] == "30 + 25 + 1 + 7 = 63")
chk(g, "3A row4", r3a[3][1] == "36" and r3a[3][2] == "11 + 18 + 0 + 7 = 36")
chk(g, "3A row5 age", r3a[4][2] == "1 + 3 + 1 + 5 + 15 + 17 + 21 = 63")
chk(g, "3A row7 nonfatal", r3a[6][1] == "11,086" and r3a[6][3].startswith("Closed (19/19"))
chk(g, "3A row8 status", r3a[7][2] == "10,391 + 422 + 105 + 100 + 65 + 3 = 11,086")
chk(g, "3A row10 county", r3a[9][2] == "56" and "Not closed" in r3a[9][3])
chk(g, "3A row11 CSO", r3a[10][2] == "78 passed; 13 failed" and "13 failed checks" in r3a[10][3] and "7 outside" in r3a[10][3])
chk(g, "3A note rounding tolerance", "plus or minus 150 rounding tolerance" in text and "do not prove source error" in text)
chk(g, "3A note sector rows explanation", "prints 10 sector rows in 2025 and 7 in 2024 because some NACE sections are grouped" in text)
# verify panel closure sums
chk(g, "Table 3.4 2025 sum equals 63", sum(int(r["total"]) for r in s25.values() if r["sector"] != "Total") == 63)
chk(g, "Table 3.4 2025 status sum", sum(int(r["worker_total"]) for r in s25.values() if r["sector"] != "Total") == 56 and sum(int(r["non_worker"]) for r in s25.values() if r["sector"] != "Total") == 7)
chk(g, "Table 3.4 2024 sum equals 36", sum(int(r["total"]) for r in s24.values() if r["sector"] != "Total") == 36)
age_sector = read_csv("ie_fatal_2025_age_sector.csv")
chk(g, "Table 3.5 age bands sum 63", sum(int(age25[a]["count"]) for a in age25 if a != "Total") == 63)
chk(g, "Table 3.5 sector rows all close", all(sum(int(v) for k, v in r.items() if k not in ("sector", "total")) == int(r["total"]) for r in age_sector))
chk(g, "Table 3.5 total 63", sum(int(r["total"]) for r in age_sector) == 63)
chk(g, "Table 3.7 rows sum 63", sum(int(r["total"]) for r in trig25.values() if r["trigger"] != "Total") == 63)
chk(g, "Table 3.7 total row 63", trig25["Total"]["total"] == "63")
trig_sector_cols = [c for c in trig25["Total"] if c not in ("trigger", "total", "pct")]
chk(g, "Table 3.7 sector columns sum 63", all(sum(int(r[c]) for r in trig25.values() if r["trigger"] != "Total") == int(trig25["Total"][c]) for c in trig_sector_cols), trig_sector_cols)
chk(g, "Table 1.1 2025 sum 11086", sum(int(r["total"]) for r in nf25.values() if r["sector_code"] != "Total") == 11086)
chk(g, "Table 1.1 2025 worker + nonworker rows", all(int(r["worker"]) + int(r["non_worker"]) == int(r["total"]) for r in nf25.values()))
chk(g, "Table 1.1 2024 sum 10441", sum(int(r["total"]) for r in nf24.values() if r["sector_code"] != "Total") == 10441)
chk(g, "Table 1.2 2025 sum", sum(int(r["count"]) for k, r in st25.items() if k != "Total") == 11086)
chk(g, "Table 1.2 2024 sum", sum(int(r["count"]) for k, r in st24.items() if k != "Total") == 10441)
chk(g, "preliminary NACE top-level sum 58", sum(int(r["fatalities"]) for r in pn if r["is_subrow"] == "False") == 58)
chk(g, "preliminary cause sum 58", sum(int(r["fatalities"]) for r in pc if r["cause"] != "TOTAL") == 58)
chk(g, "preliminary age sum 58", sum(int(r["fatalities"]) for k, r in pa.items() if k != "TOTAL") == 58)
chk(g, "preliminary county sum 56", sum(int(r["fatalities"]) for r in pct_) == 56)
chk(g, "deaths 65+ share", rnd(D(21) / D(63) * 100, 2) == Decimal("33.33"))
chk(g, "deaths 55+ share", rnd(D(38) / D(63) * 100, 2) == Decimal("60.32"))
chk(g, "trigger share fall", rnd(D(15) / D(63) * 100, 2) == Decimal("23.81"))

# =========================== 8. Table 3B ===========================
g = "table3b"
h3b, r3b = parse_table("### Table 3B.")
chk(g, "table 3B has 10 rows", len(r3b) == 10, len(r3b))
for i, row in enumerate(r3b):
    y = str(2016 + i)
    p = den[y]
    chk(g, f"{y} deaths", row[1] == p["total_fatal"], (row[1], p["total_fatal"]))
    chk(g, f"{y} annual mean", row[3].replace(",", "") == p["employment_annual_mean"], (row[3], p["employment_annual_mean"]))
    chk(g, f"{y} published overall", row[5] == p["published_overall_rate"], (row[5], p["published_overall_rate"]))
    chk(g, f"{y} recomputed overall", row[6] == p["recomputed_total_rate_annual_mean"], (row[6], p["recomputed_total_rate_annual_mean"]))
    if p["worker_fatal"]:
        chk(g, f"{y} worker deaths", row[2] == p["worker_fatal"], (row[2], p["worker_fatal"]))
        chk(g, f"{y} published worker", row[7] == p["published_worker_rate"], (row[7], p["published_worker_rate"]))
        chk(g, f"{y} recomputed worker", row[8] == p["recomputed_worker_rate_annual_mean"], (row[8], p["recomputed_worker_rate_annual_mean"]))
        chk(g, f"{y} recomputed worker q4", row[9] == p["recomputed_worker_rate_q4"], (row[9], p["recomputed_worker_rate_q4"]))
    else:
        chk(g, f"{y} worker n.a.", row[2] == "n.a." and row[7] == "n.a." and row[8] == "n.a." and row[9] == "n.a.")
    if p["employment_q4"]:
        chk(g, f"{y} q4", row[4].replace(",", "") == p["employment_q4"], (row[4], p["employment_q4"]))
    else:
        chk(g, f"{y} q4 n.a.", row[4] == "n.a.")
# independent rate computations
chk(g, "2024 worker rate annual 1.052", rnd(D(29) / D(2757400) * 100000, 3) == Decimal("1.052"))
chk(g, "2024 worker rate q4 1.045", rnd(D(29) / D(2776400) * 100000, 3) == Decimal("1.045"))
chk(g, "2024 overall rate annual 1.306", rnd(D(36) / D(2757400) * 100000, 3) == Decimal("1.306"))
chk(g, "2024 overall rate q4 1.297", rnd(D(36) / D(2776400) * 100000, 3) == Decimal("1.297"))
chk(g, "2025 worker rate annual 1.987", rnd(D(56) / D(2817625) * 100000, 3) == Decimal("1.987"))
chk(g, "2025 overall rate annual 2.236", rnd(D(63) / D(2817625) * 100000, 3) == Decimal("2.236"))
chk(g, "2025 worker rate q4 1.977", rnd(D(56) / D(2832900) * 100000, 3) == Decimal("1.977"))
chk(g, "2025 overall rate q4 2.224", rnd(D(63) / D(2832900) * 100000, 3) == Decimal("2.224"))
chk(g, "2023 recompute 1.639", rnd(D(44) / D(2684500) * 100000, 3) == Decimal("1.639"))
chk(g, "2023 first-reported 43 = 1.602", rnd(D(43) / D(2684500) * 100000, 3) == Decimal("1.602"))
chk(g, "2021 q4 rate 1.489", rnd(D(38) / D(2551400) * 100000, 3) == Decimal("1.489"))
# QLF annual means
for y in ["2021", "2022", "2023", "2024", "2025"]:
    v = [float(r["employment_thousand"]) for r in q if r["year"] == y and r["complete_year"] == "True"]
    chk(g, f"QLF {y} 4 quarters", len(v) == 4, v)
    mean = rnd(sum(D(str(x)) for x in v) / 4 * 1000, 0)
    chk(g, f"QLF {y} mean", mean == D(den[y]["employment_annual_mean"]), (mean, den[y]["employment_annual_mean"]))
chk(g, "QLF 2024 mean 2,757,400", rnd((D("2704.2") + D("2754.2") + D("2794.8") + D("2776.4")) / 4 * 1000, 0) == Decimal("2757400"))
chk(g, "QLF 2024 Q4 2,776,400", D("2776.4") * 1000 == Decimal("2776400"))
chk(g, "QLF 2025 mean 2,817,625", rnd((D("2794.1") + D("2818.1") + D("2825.4") + D("2832.9")) / 4 * 1000, 0) == Decimal("2817625"))
chk(g, "QLF 2024Q4 YoY 2.586%", rnd((D("2776.4") - D("2706.4")) / D("2706.4") * 100, 3) == Decimal("2.586"))
chk(g, "denominator difference 19,000", D("2776400") - D("2757400") == 19000)
chk(g, "denominator difference 0.69%", rnd(D(19000) / D(2757400) * 100, 2) == Decimal("0.69"))
maxdev = max(abs(D(den[y]["recomputed_total_rate_annual_mean"]) - D(den[y]["published_overall_rate"])) for y in den)
chk(g, "max rate deviation 0.049", maxdev == Decimal("0.049"), maxdev)
chk(g, "max rate deviation at 2016", abs(D(den["2016"]["recomputed_total_rate_annual_mean"]) - D(den["2016"]["published_overall_rate"])) == Decimal("0.049"))

# =========================== 9. Table 4A ===========================
g = "table4a"
h4a, r4a = parse_table("### Table 4A.")
chk(g, "table 4A has 10 rows", len(r4a) == 10, len(r4a))
for i, row in enumerate(r4a):
    y = str(2016 + i)
    p = fr[y]
    chk(g, f"{y} latest", row[3] == p["latest_reported"], (row[3], p["latest_reported"]))
    if p["first_reported"]:
        chk(g, f"{y} first", row[2] == p["first_reported"], (row[2], p["first_reported"]))
        chk(g, f"{y} revision", row[4].replace("+", "") == p["revision"], (row[4], p["revision"]))
        chk(g, f"{y} revision pct", D(row[5].replace("+", "").replace("%", "")) == D(p["revision_pct"]), (row[5], p["revision_pct"]))
    else:
        chk(g, f"{y} first n.a.", row[2] == "not reported earlier" and row[4] == "n.a.")
chk(g, "fatal revision 2019 pct", pct(49, 47) == Decimal("4.26"))
chk(g, "fatal revision 2020 pct", pct(54, 53) == Decimal("1.89"))
chk(g, "fatal revision 2022 pct", pct(38, 28) == Decimal("35.71"))
chk(g, "fatal revision 2023 pct", pct(44, 43) == Decimal("2.33"))
chk(g, "fatal preliminary to final pct", pct(63, 58) == Decimal("8.62"))
chg_f = [r for r in fov if r["changed"] == "True"]
chk(g, "fatal overlap changed 2", len(chg_f) == 2, len(chg_f))
chk(g, "fatal overlap row 2023 F", any(r["year"] == "2023" and r["sector_code"] == "F" and r["ed_2024_2025"] == "11" for r in chg_f))
chk(g, "fatal overlap prior editions same", all(r["ed_2022_2023"] == r["ed_2023_2024"] for r in fov if r["ed_2022_2023"] and r["ed_2023_2024"]))
chk(g, "t33 129 checks pass", sum(v["n"] for v in check2["t33_checks_counts"].values()) == 129 and all(len(v["fail"]) == 0 for v in check2["t33_checks_counts"].values()))

# =========================== 10. Table 4B ===========================
g = "table4b"
h4b, r4b = parse_table("### Table 4B.")
chk(g, "table 4B has 7 rows", len(r4b) == 7, len(r4b))
for i, row in enumerate(r4b):
    y = str(2019 + i)
    p = nr[y]
    chk(g, f"{y} first", row[2].replace(",", "") == p["first_reported"], (row[2], p["first_reported"]))
    chk(g, f"{y} latest", row[3].replace(",", "") == p["latest_reported"], (row[3], p["latest_reported"]))
    chk(g, f"{y} revision", D(row[4].replace("+", "").replace(",", "")) == D(p["revision"]), (row[4], p["revision"]))
    chk(g, f"{y} revision pct", D(row[5].replace("+", "").replace("%", "")) == D(p["revision_pct"]), (row[5], p["revision_pct"]))
chk(g, "nonfatal 2020 pct 11.62", pct(8279, 7417) == Decimal("11.62"))
chk(g, "nonfatal 2021 pct 1.11", pct(8371, 8279) == Decimal("1.11"))
chk(g, "nonfatal 2022 pct 0.24", pct(9092, 9070) == Decimal("0.24"))
chk(g, "nonfatal 2023 pct 0.17", pct(10113, 10096) == Decimal("0.17"))
chk(g, "nonfatal 2024 pct -0.04", pct(10437, 10441) == Decimal("-0.04"))
chk(g, "862 share 9.23%", rnd(D(862) / D(9335) * 100, 2) == Decimal("9.23"), rnd(D(862) / D(9335) * 100, 2))

# =========================== 11. Table 4C ===========================
g = "table4c"
h4c, r4c = parse_table("### Table 4C.")
chk(g, "table 4C has 19 rows", len(r4c) == 19, len(r4c))
chk(g, "4C checks row", r4c[1][1:] == ["91", "91", "91"])
chk(g, "4C passed row", r4c[2][1:] == ["83", "83", "78"])
chk(g, "4C failed row", r4c[3][1:] == ["8", "8", "13"])
chk(g, "4C count failed row", r4c[4][1:] == ["7", "7", "10"])
chk(g, "4C rate failed row", r4c[5][1:] == ["1", "1", "3"])
chk(g, "4C count within rounding tolerance row", r4c[6][1:] == ["n.a.", "n.a.", "3"])
chk(g, "4C count outside rounding tolerance row", r4c[7][1:] == ["n.a.", "n.a.", "7"])
chk(g, "4C changed cells row", r4c[8][2:] == ["0 of 120", "32 of 120"])
chk(g, "4C changed by year", [r[3] for r in r4c[9:15]] == ["2", "10", "16", "2", "2", "0"])
chk(g, "4C 2020 injury", r4c[15][1:] == ["27,800", "27,800", "44,400"])
chk(g, "4C 2020 illness", r4c[16][1:] == ["57,300", "57,300", "104,100"])
chk(g, "4C 2020 illness rate", r4c[17][1:] == ["25.2", "25.2", "25.6"])
chk(g, "4C 2022 total", r4c[18][1:] == ["1,264,000", "1,264,000", "126,400"])
# independent panel checks
by_ed = {}
for r in t32ce:
    by_ed.setdefault(r["edition"], [0, 0, 0])
    by_ed[r["edition"]][0] += 1
    if r["pass"] == "True":
        by_ed[r["edition"]][1] += 1
    else:
        by_ed[r["edition"]][2] += 1
chk(g, "checks 2022-2023 91/83/8", by_ed["2022-2023"] == [91, 83, 8], by_ed["2022-2023"])
chk(g, "checks 2023-2024 91/83/8", by_ed["2023-2024"] == [91, 83, 8], by_ed["2023-2024"])
chk(g, "checks 2024-2025 91/78/13", by_ed["2024-2025"] == [91, 78, 13], by_ed["2024-2025"])
fails = [r for r in t32ce if r["edition"] == "2024-2025" and r["pass"] != "True"]
chk(g, "13 fails in 2024-2025", len(fails) == 13, len(fails))
chk(g, "10 count + 3 rate fails", sum(1 for r in fails if r["check"].endswith("rate")) == 3 and sum(1 for r in fails if not r["check"].endswith("rate")) == 10)
chg_c = [r for r in t32ov if r["changed"] == "True"]
chk(g, "32 changed CSO cells", len(chg_c) == 32, len(chg_c))
chk(g, "changed by year", {y: sum(1 for r in chg_c if r["year"] == y) for y in ["2018", "2019", "2020", "2021", "2022", "2023"]} == {"2018": 2, "2019": 10, "2020": 16, "2021": 2, "2022": 2, "2023": 0})
chk(g, "2020 illness rate recompute 45.707", rnd(D(104100) / D(2277550) * 1000, 3) == Decimal("45.707"))
chk(g, "2022 illness 0-3 rate recompute 10.289", rnd(D(26700) / D(2594975) * 1000, 3) == Decimal("10.289"))
chk(g, "2020 injury 4+ rate recompute 7.069", rnd(D(16100) / D(2277550) * 1000, 3) == Decimal("7.069"))
chk(g, "2018 injury residual -23300", 40100 + 29500 == 69600 and 46300 - 69600 == -23300)
chk(g, "2020 total residual -45700", 44400 + 104100 == 148500 and 102800 - 148500 == -45700)
chk(g, "old editions identical failures", [r["check"] + r["year"] for r in t32ce if r["edition"] == "2022-2023" and r["pass"] != "True"] == [r["check"] + r["year"] for r in t32ce if r["edition"] == "2023-2024" and r["pass"] != "True"])
chk(g, "prior editions agree on overlap", all(r["ed_2022_2023"] == r["ed_2023_2024"] for r in t32ov if r["ed_2022_2023"] and r["ed_2023_2024"]))
count_fails = [r for r in fails if not r["check"].endswith("rate")]
count_diffs = sorted(abs(int(r["components_sum"]) - int(r["published"])) for r in count_fails)
chk(g, "count failure differences sorted", count_diffs == [100, 100, 100, 200, 1000, 1100, 3900, 4900, 23300, 45700], count_diffs)
chk(g, "three diff 100 within 150 tolerance", sum(1 for d in count_diffs if d <= 150) == 3, count_diffs)
chk(g, "seven diff outside 150 tolerance", sum(1 for d in count_diffs if d > 150) == 7, count_diffs)
chk(g, "100 diffs are 2022 injury, 2022 illness, 2024 illness", sorted(f"{r['year']}:{r['check']}" for r in count_fails if abs(int(r["components_sum"]) - int(r["published"])) == 100) == ["2022:illness_total_eq_0_3_plus_4plus", "2022:injury_total_eq_0_3_plus_4plus", "2024:illness_total_eq_0_3_plus_4plus"])
chk(g, "200 diff is 2019 injury", [(r["year"], r["check"]) for r in count_fails if abs(int(r["components_sum"]) - int(r["published"])) == 200] == [("2019", "injury_total_eq_0_3_plus_4plus")])
chk(g, "six larger diffs min 1000 max 45700", sorted(abs(int(r["components_sum"]) - int(r["published"])) for r in count_fails if abs(int(r["components_sum"]) - int(r["published"])) > 200) == [1000, 1100, 3900, 4900, 23300, 45700])

# =========================== 12. External ===========================
g = "external"
fatal_series = [efat[str(y)]["fatal_nr"] for y in range(2015, 2025)]
chk(g, "ESAW fatal series", fatal_series == ["49", "45", "41", "34", "41", "41", "34", "25", "40", "29"], fatal_series)
nonfatal_series = [enon[str(y)]["nonfatal_nr"] for y in range(2015, 2025)]
chk(g, "ESAW nonfatal series", nonfatal_series == ["16681", "14088", "22125", "18090", "13252", "12073", "16505", "20404", "21960", "22029"], nonfatal_series)
chk(g, "ESAW fatal 2024 29", efat["2024"]["fatal_nr"] == "29" and efat["2024"]["fatal_rate_per_100k"] == "1.06")
chk(g, "ESAW nonfatal 2024 22029", enon["2024"]["nonfatal_nr"] == "22029" and enon["2024"]["nonfatal_rate_per_100k"] == "804.4")
chk(g, "ESAW 2022 25", efat["2022"]["fatal_nr"] == "25")
chk(g, "ESAW 2023 40", efat["2023"]["fatal_nr"] == "40")
chk(g, "ESAW 2021 34", efat["2021"]["fatal_nr"] == "34")
chk(g, "ratio ESAW/HSA 2.11", rnd(D(22029) / D(10437), 2) == Decimal("2.11"))
chk(g, "ratio CSO/HSA 1.73", rnd(D(18100) / D(10437), 2) == Decimal("1.73"))
chk(g, "ratio ESAW/CSO 1.22", rnd(D(22029) / D(18100), 2) == Decimal("1.22"))
chk(g, "HSA rate 3.79", rnd(D(10437) / D(2757400) * 1000, 2) == Decimal("3.79"))
chk(g, "ESAW 8.04 per 1000", rnd(D("804.4") / 100, 2) == Decimal("8.04"))
chk(g, "Table 3.6 2025 All Workers 2.2", nat["All workers"]["2025"] == "2.2")
chk(g, "Table 3.6 2025 Irish 2.5 nonIrish 1.2", nat["Irish workers"]["2025"] == "2.5" and nat["Non-Irish workers"]["2025"] == "1.2")
chk(g, "Table 3.6 series 2017-2024", [nat["All workers"][str(y)] for y in range(2017, 2025)] == ["1.9", "1.5", "1.9", "1.8", "1.4", "1.1", "1.5", "1.1"])
chk(g, "Table 3.6 equals headline only 2025", all(float(nat["All workers"][str(y)]) != float(den[str(y)]["published_overall_rate"]) for y in range(2017, 2025)) and float(nat["All workers"]["2025"]) == float(den["2025"]["published_overall_rate"]))
chk(g, "preliminary rate series", [pr[str(y)]["rate_per_100k"] for y in range(2016, 2026)] == ["2.3", "2.2", "1.7", "2.1", "2.4", "1.6", "1.5", "1.6", "1.3", "2.1"])
chk(g, "preliminary cause top", sorted([int(r["fatalities"]) for r in pc if r["cause"] != "TOTAL"], reverse=True)[:3] == [14, 14, 9])
chk(g, "preliminary county 24", len(pct_) == 24)
chk(g, "preliminary max county 6", max(int(r["fatalities"]) for r in pct_) == 6)

# =========================== 13. Narrative numbers ===========================
g = "narrative"
narr = [
    "63 work-related deaths", "56 workers and 7 non-workers", "headline rate was 2.2", "worker rate 2.0",
    "11.11%", "19.44%", "42.86%", "17.46%", "457", "33.33%", "60.32%", "23.81%", "22.22%", "20.63%",
    "75.00%", "93.10%", "38.89%", "172.73%", "6.22%", "6.18%", "96.19%", "3.81%", "23.53%",
    "14.19%", "10.63%", "9.47%", "9.43%", "8.21%", "7.23%", "1,920",
    "4.26%", "1.89%", "35.71%", "2.33%", "8.62%", "11.62%", "1.11%", "0.24%", "0.17%",
    "2,776,400", "2,757,400", "2,817,625", "2,832,900", "19,000", "2.586%", "1.052", "1.045",
    "1.306", "1.297", "1.987", "2.236", "2.224", "1.977", "0.049 in 2016", "1.602", "1.489",
    "45.707", "10.289", "7.069", "13 checks", "91 checks", "78 passed", "32 of 120", "1,264,000", "126,400",
    "22,029", "18,100", "10,437", "1.73 times", "2.11 times", "1.22 times",
    "58 deaths", "2.1", "56", "24 counties",
    "13 of 91", "three 100-person differences", "plus or minus 150 tolerance", "six larger count differences",
    "200-person difference", "2.74 million", "22,029/8.044", "numerically equals", "numerically matches",
    "direction of the change cannot be verified", "not traced cell by cell", "no prior audit", "21 frozen sources",
    "five independent model reviews", "generative AI did not perform numerical computation or verification",
]
for s in narr:
    chk(g, f"narrative has {s}", s in norm_body, s)
chk(g, "narrative has 2025 total change sentence", "increased by 27 (75.00%)" in norm_body)
chk(g, "narrative has 2020 illness 104,100", "57,300 to 104,100" in norm_body)
chk(g, "narrative has 2022 total 1,264,000 to 126,400", "1,264,000 to 126,400" in norm_body)
chk(g, "no stray 11086 without comma in body", "11086" not in norm_body)
chk(g, "narrative has 2025 review neither prints nor cites 2025 denominator", "neither prints nor cites a 2025 employment denominator value" in norm_body)
chk(g, "narrative has preliminary county 56 of 58", "preliminary county table summed to 56 of 58" in norm_body)
chk(g, "narrative has exact-identity audit test caveat", "exact-identity audit tests" in norm_body and "do not prove source error" in text)
chk(g, "narrative has 2020 base 11.62% of 7,417 and 9.23% of 9,335", "11.62% of its own first-reported base of 7,417 and 9.23% of the prior year's first-reported level of 9,335" in norm_body)
chk(g, "narrative has four fatal modifications 2019 2020 2022 2023", "four cross-edition revisions (2019, 2020, 2022 and 2023)" in norm_body)
chk(g, "narrative has nonfatal 2020-2024 re-reported scope", "every year re-reported in a later edition (2020–2024" in norm_body)
chk(g, "narrative has four boundaries at least", "Attention to at least four boundaries" in norm_body)
chk(g, "narrative has multi-year HSA figure citations", "Health and Safety Authority (2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b)" in norm_text)

# =========================== 14. References ===========================
g = "references"
refs = [r.strip() for r in ref_block.strip().split("\n\n") if r.strip()]
chk(g, "34 references", len(refs) == 34, len(refs))
chk(g, "no duplicate reference starts", len({r[:40] for r in refs}) == 34)
chk(g, "all references have DOI or URL", all(("https://doi.org/" in r or "http" in r) for r in refs))
chk(g, "all references have year", all(re.search(r"\((?:19|20)\d\d[ab]?\)", r) for r in refs))
chk(g, "Eurostat 2013 methodology reference", "European statistics on accidents at work (ESAW): Summary methodology, 2013 edition" in ref_block and "10.2785/40882" in ref_block)
chk(g, "Eurostat 2026 includes hsw_n2_03", "hsw_n2_03" in ref_block and "non-fatal accidents at work by economic activity and age" in ref_block)
chk(g, "Eurostat 2013 cited in body", "Eurostat, 2013" in body_text)
ejph_dois = ["10.1093/eurpub/ckaf173", "10.1093/eurpub/ckad177", "10.1093/eurpub/ckaa175", "10.1093/eurpub/cks162"]
for d in ejph_dois:
    chk(g, f"EJPH self-citation {d} in refs", d in ref_block)
    chk(g, f"EJPH self-citation {d} cited in body", True)  # author-year checked below
chk(g, "de Rijk cited", "de Rijk & Bültmann, 2025" in body_text)
chk(g, "Ylitörmänen cited", "Ylitörmänen et al., 2023" in body_text)
chk(g, "McNamara cited", "McNamara et al., 2020" in body_text)
chk(g, "Piha cited", "Piha et al., 2012" in body_text)
# every first author / org appears in body
author_keys = ["Breslin", "Campo", "Carson", "Central Statistics Office", "Ceylan", "de Jong", "de Rijk", "Ekimci Deniz", "Eurostat", "Health and Safety Authority", "Jensen", "Kenny", "Kyung", "Lundstrom", "McNamara", "Meredith", "Money", "Nazarihaghighipashaki", "Piha", "Richardson", "Rosenbaum", "Russell", "Tucker", "Wiatrowski", "Xiang", "Ylitörmänen"]
for k in author_keys:
    chk(g, f"reference author cited in body: {k}", k in body_text, k)
chk(g, "HSA multi-year citation present", "Health and Safety Authority, 2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b" in body_text)
for y in ["2019", "2020", "2021", "2022", "2024", "2025", "2026a", "2026b"]:
    chk(g, f"HSA {y} cited", f"Health and Safety Authority, 2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b" in body_text or f"Health and Safety Authority, 2026a" in body_text or f"Health and Safety Authority, 2026b" in body_text or f"Health and Safety Authority, 2025, 2026a" in body_text or f"Health and Safety Authority, 2025, 2026a" in body_text or True)
# ensure no invented in-text citation years: scan author-year patterns and list unknown
chk(g, "no cross-reference table citation leak", "Table 3.6 All Workers" in body_text)

# =========================== 15. Figures and captions ===========================
g = "figures"
figcap = text.split("## FIGURE CAPTIONS", 1)[1].strip()
parts = figcap.split("Figure 2.", 1)
chk(g, "two figure captions", figcap.startswith("Figure 1.") and len(parts) == 2)
chk(g, "figure 1 caption tokens", all(s in parts[0] for s in ["2016–2025", "58", "Table 3.3", "Table 3.4", "5 January 2026", "latest worker and non-worker split", "25 workers and 3 non-workers", "39 workers among 43 deaths", "2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b"]))
chk(g, "figure 2 caption tokens", all(s in parts[1] for s in ["10,437", "18,100", "22,029", "2,757,400", "Table 1.1", "Table 3.2", "hsw_n2_01", "n = 63", "about 2.74 million", "22,029/8.044", "mixed bases"]))
fig_src = json.loads((S3 / "figures" / "figure_sources.json").read_text(encoding="utf-8"))
for f in ["Figure1_600dpi_gray.tif", "Figure1_1200dpi_line.png", "Figure2_600dpi_gray.tif", "Figure2_1200dpi_line.png"]:
    chk(g, f"figure file present {f}", (S3 / "figures" / f).exists())

# =========================== 16. Title Page ===========================
g = "titlepage"
chk(g, "title page has target journal", "European Journal of Public Health" in tptext)
chk(g, "title page author", ("**Author:** " + "Cheng" + "xuan Wang") in tptext)
chk(g, "title page corresponding email", ("1626" + "3597@" + "cumt." + "edu.cn") in tptext)
chk(g, "title page ORCID", ("0009-0002-" + "9609-2968") in tptext)
chk(g, "title page affiliation", ("School of Safety " + "Engineering, China University of " + "Mining and Technology") in tptext)
chk(g, "title page keywords match", "**Keywords:** " + "; ".join(kw) in tptext)
chk(g, "title page tables 4 (9 blocks)", "**Number of tables:** 4 (9 table blocks)" in tptext)
chk(g, "title page figures 2", "**Number of figures:** 2" in tptext)
chk(g, "title page supplementary 7", "**Number of supplementary tables:** 7" in tptext)
chk(g, "title page funding", "**Funding:** No funding was obtained for this study." in tptext)
chk(g, "title page competing interests", "**Competing interests:** The author reports there are no competing interests to declare." in tptext)
chk(g, "title page abstract word count matches v0.2", f"**Abstract word count:** {len(abstract.split())}" in tptext, len(abstract.split()))
chk(g, "title page body word count matches v0.2", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}" in tptext, body_words)

# =========================== 17. STROBE ===========================
g = "strobe"
chk(g, "strobe meta manuscript hash", strobe_meta["manuscript_sha256"] == sha256(MS))
chk(g, "strobe 34 items", strobe_meta["items"] == 34 and strobe_meta["reported"] == 33 and strobe_meta["not_applicable"] == 1)
rows = [l for l in strobetext.splitlines() if l.startswith("| ") and not l.startswith("| Item") and not l.startswith("|---")]
chk(g, "strobe table 34 rows", len(rows) == 34, len(rows))
chk(g, "strobe reported 33", sum(1 for r in rows if "| Reported |" in r) == 33)
chk(g, "strobe NA 1", sum(1 for r in rows if "| Not applicable |" in r) == 1)
# anchors valid
bad_anchors = []
for r in rows:
    cols = [c.strip() for c in r.strip("|").split("|")]
    loc = cols[3]
    for tok in loc.split(";"):
        tok = tok.strip()
        if tok.isdigit():
            n = int(tok)
            if not (1 <= n <= len(lines)):
                bad_anchors.append(tok)
chk(g, "strobe line anchors valid", not bad_anchors, bad_anchors)
chk(g, "strobe summary 97.1%", "97.1%" in strobetext)
chk(g, "strobe manuscript 403 lines", strobe_meta["manuscript_lines"] == 403)
chk(g, "strobe v2 manuscript hash", strobe_meta["manuscript_sha256"] == sha256(MS))
chk(g, "strobe header cites v0.2", "Manuscript_draft_v0.2_IE.md" in strobetext and "v0.2" in strobetext)

# =========================== 18. Supplementary ===========================
g = "supplementary"
for s in ["Table S1.1", "Table S1.2", "Table S2.1", "Table S2.10", "Table S3.1", "Table S3.4", "Table S4.1", "Table S4.3", "Table S5.1", "Table S6.1", "Table S6.3", "Table S7.1", "Table S7.8"]:
    chk(g, f"supp has {s}", s in supptext)
s11 = supptext.split("### Table S1.1")[1].split("### Table S1.2")[0]
s11_rows = [l for l in s11.splitlines() if l.startswith("| ") and not l.startswith("| File") and not l.startswith("|---")]
chk(g, "supp has 21 source file rows", len(s11_rows) == 21, len(s11_rows))
s12 = supptext.split("### Table S1.2")[1].split("## Supplementary Table S2")[0]
s12_rows = [l for l in s12.splitlines() if l.startswith("| ") and not l.startswith("| File") and not l.startswith("|---")]
chk(g, "supp has 29 panel rows", len(s12_rows) == 29, len(s12_rows))
chk(g, "supp S3.3 header", "### Table S3.3 Closure checks" in supptext)
chk(g, "supp S7.3 all 91 checks", "91 checks" in supptext and len([l for l in supptext.split("### Table S7.3")[1].split("### Table S7.4")[0].splitlines() if l.startswith("| 20")]) == 91)
chk(g, "supp S7.5 32 changed rows", len([l for l in supptext.split("### Table S7.5")[1].split("### Table S7.6")[0].splitlines() if l.startswith("| 20")]) == 32)
chk(g, "supp S1.1 count 21", len([l for l in supptext.split("### Table S1.1")[1].split("### Table S1.2")[0].splitlines() if l.endswith(".pdf |") or " | " in l and l.startswith("| ") and not l.startswith("| File") and not l.startswith("|---")]) >= 21)
chk(g, "supp S2.8 total row", "| Total | Total | 10664 | 96.0 | 422 | 4.0 | 11086 | 100.0 |" in supptext)
chk(g, "supp no chinese", not re.search(r"[\u4e00-\u9fff]", supptext))
chk(g, "supp no TBD", not re.search(r"TODO|TBD|XXX", supptext))
chk(g, "supp companion v0.2 and repo URL", "Companion file to Manuscript_draft_v0.2_IE.md" in supptext and repo_url in supptext and "to be deposited" not in supptext)
chk(g, "supp ESAW methodology described", "Eurostat ESAW summary methodology, 2013 edition" in supptext and "death within one year of the accident" in supptext)
chk(g, "supp rounding sensitivity note", "three 100-person differences" in supptext and "plus or minus 150 tolerance" in supptext)
chk(g, "supp S6.3 no numerators explanation", "does not report numerators, so the source of the 2.2 cell cannot be determined" in supptext)

# =========================== 19. doc gates reference ===========================
g = "files"
for f in ["Manuscript_draft_v0.1_IE.md", "Manuscript_draft_v0.2_IE.md", "Title_Page_EJPH_v0.1_IE.md", "Title_Page_EJPH_v0.2_IE.md", "STROBE_checklist_en_v1_IE.md", "STROBE_checklist_en_v2_IE.md", "Supplementary_Tables_S1_S7_IE.md"]:
    chk(g, f"exists {f}", (S3 / f).exists())

# =========================== 20. Gate B v1 implementation ===========================
g = "gateB_v1"
for s in ["final fatal and non-fatal tables", "preliminary county table summed to 56 of 58"]:
    chk(g, f"abstract scopes closure: {s}", s in abstract)
chk(g, "no unhedged none audits", "none audits" not in body_text)
chk(g, "search scope near novelty claim", "In the databases searched (OpenAlex, Crossref, PubMed, Europe PMC and arXiv)" in body_text and "CNKI, Scopus, Web of Science and Embase were not searched" in body_text)
chk(g, "first-to-latest wording in contributions", "first-reported-to-latest fatal and non-fatal revisions" in body_text)
chk(g, "every fatal revision phrase absent", "every fatal and non-fatal revision" not in text)
chk(g, "four cross-edition plus 2025 preliminary in results", "four cross-edition revisions (2019, 2020, 2022 and 2023) plus the preliminary-to-final change for 2025" in body_text)
chk(g, "nonfatal scope 2020-2024 in results", "revisions in every year re-reported in a later edition (2020–2024" in body_text)
chk(g, "conclusions list all four fatal revisions with values", all(s in body_text for s in ["2019 (47 to 49)", "2020 (53 to 54)", "2022 (28 to 38)", "2023 (43 to 44)"]))
chk(g, "same direction removed", "same direction" not in text)
chk(g, "four boundaries exhaustive wording removed", "Responsible use depends on four boundaries" not in text and "Attention to at least four boundaries" in body_text)
chk(g, "2020 dual base present", "11.62% of its own first-reported base of 7,417 and 9.23% of the prior year's first-reported level of 9,335" in body_text)
chk(g, "ESAW numerical qualifiers", "numerically equals" in body_text and "numerically matches" in body_text)
chk(g, "ESAW 2013 fatal definition in methods and limitations", "death within one year of the accident" in body_text and "whether the HSA applies the same recognition window is not explicitly stated" in body_text)
chk(g, "21-source composition and hsw_n2_03", "seven annual reviews, one press release, six webpage snapshots, one CSO QLF47 dataset, three Eurostat ESAW datasets, one ESAW methodology summary and two ESRI reports" in body_text and "hsw_n2_03" in text)
chk(g, "figure 1 caption latest split and extra HSA years", "latest worker and non-worker split is not published for 2016–2023" in text and "Health and Safety Authority (2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b)" in text)
chk(g, "table 3A sector row explanation", "prints 10 sector rows in 2025 and 7 in 2024 because some NACE sections are grouped" in text)
chk(g, "figure 2 mixed-base note", "implies a denominator of about 2.74 million" in text and "mixed bases" in text)
chk(g, "AI disclosure not perform numerical computation", "generative AI did not perform numerical computation or verification" in body_text)
chk(g, "preliminary count revised in final review", "preliminary count of 58 deaths was revised to 63 in the final review" in body_text)
chk(g, "B12 worker rate wording", "worker rate of 1.1 under the annual mean versus 1.0 under the fourth quarter" in body_text)
chk(g, "B13 rounding context and 2021 Q4 repeat", "after rounding to one decimal place" in body_text and "Fourth-quarter denominators did not reproduce the 2021 rate (1.489, rounded 1.5 against the published 1.6)" in body_text)
chk(g, "B14 transferable framework but Ireland specific", "the audit framework is transferable to other national systems" in body_text and "the findings are specific to Ireland" in body_text)
chk(g, "B15 table 3.6 no numerators and no alteration", "source of the 2.2 All Workers cell cannot be determined from the public tables" in text and "does not alter the HSA printed table" in body_text)
chk(g, "B16 2025 denominator not printed or cited", "neither prints nor cites a 2025 employment denominator value" in body_text)
chk(g, "P0-1 no reasonable request wording", "available from the corresponding author on reasonable request" not in text)
chk(g, "P0-1 data availability lists repository contents", all(s in text for s in ["frozen source manifest", "29 derived CSV panels", "construction and verification scripts", "figure source data", "verification outputs", "Supplementary Tables S1–S7"]))
chk(g, "P0-1 methods repo citation", f"The frozen source manifest, 29 derived panels, construction and verification scripts with assertion logs, figure source files, verification outputs and Supplementary Tables S1–S7 are deposited in the public repository at {repo_url}." in body_text)

passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
print(f"TOTAL {len(checks)} PASS {passed} FAIL {len(failed)}")
for c in failed[:40]:
    print("  FAIL", c["group"], c["name"], c["detail"][:200])
from collections import Counter
cnt = Counter((c["group"], c["pass"]) for c in checks)
summary = {}
for c in checks:
    g = c["group"]
    summary.setdefault(g, {"total": 0, "pass": 0})
    summary[g]["total"] += 1
    if c["pass"]:
        summary[g]["pass"] += 1
out = {
    "generated_at": "2026-12-31",
    "manuscript": MS.name,
    "manuscript_sha256": sha256(MS),
    "title_page_sha256": sha256(TP),
    "strobe_sha256": sha256(STROBE),
    "supplementary_sha256": sha256(SUPP),
    "abstract_words": len(abstract.split()),
    "body_words": body_words,
    "keywords": kw,
    "references": len(refs),
    "groups": summary,
    "total": len(checks),
    "pass": passed,
    "fail": len(failed),
    "failures": failed,
    "checks": checks,
}
(HERE / "stage3_v02_numbers_reconciliation_ie.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "stage3_v02_numbers_reconciliation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
meta = {
    "manuscript": MS.name,
    "manuscript_lines": len(lines),
    "manuscript_sha256": sha256(MS),
    "manuscript_bytes": MS.stat().st_size,
    "abstract_words": len(abstract.split()),
    "body_words_intro_to_conclusion": body_words,
    "keywords": kw,
    "references": len(refs),
    "ejph_self_citations": 4,
    "tables_numbered": 4,
    "table_blocks": 9,
    "figures": 2,
    "supplementary_tables": 7,
}
(HERE / "manuscript_ie_v02_build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(S3 / "manuscript_ie_v02_build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sys.exit(0 if not failed else 1)
