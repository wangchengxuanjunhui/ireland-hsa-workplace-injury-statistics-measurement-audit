# -*- coding: utf-8 -*-
"""Stage 2 data preparation for round-030 candidate 3 (Ireland HSA measurement audit).

Reads frozen official sources from ../sources, parses HSA annual-review appendix
tables, CSO QLF47 JSON-stat, Eurostat ESAW JSON-stat and the 2026-01-05 HSA
press-release HTML tables, and writes stage-2 CSV panels + results JSON.
All published values are preserved as printed; derived values (percent changes,
recomputed rates, totals) are labelled derived.
"""
import os, re, json, csv, io, math, hashlib
import pymupdf
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(BASE, "..", "sources"))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"))
os.makedirs(OUT, exist_ok=True)

REVIEWS = {
    "2018-2019": "HSA_annual_review_2018_2019.pdf",
    "2019-2020": "HSA_annual_review_2019_2020.pdf",
    "2020-2021": "HSA_annual_review_2020_2021.pdf",
    "2021-2022": "HSA_annual_review_2021_2022.pdf",
    "2022-2023": "HSA_annual_review_2022_2023.pdf",
    "2023-2024": "HSA_annual_review_2023_2024.pdf",
    "2024-2025": "HSA_annual_review_2024_2025.pdf",
}
TXT = {
    k: os.path.join(BASE, "..", "text", v.replace(".pdf", ".txt")) for k, v in REVIEWS.items()
}

NACE_TOP = [
    ("A", "Agriculture, forestry and fishing"),
    ("B", "Mining and quarrying"),
    ("C", "Manufacturing"),
    ("D", "Electricity; gas, steam and air conditioning supply"),
    ("E", "Water supply, sewerage, waste management and remediation activities"),
    ("F", "Construction"),
    ("G", "Wholesale and retail trade; repair of motor vehicles and motorcycles"),
    ("H", "Transportation and storage"),
    ("I", "Accommodation and food service activities"),
    ("J", "Information and communication"),
    ("K", "Financial and insurance activities"),
    ("L", "Real estate activities"),
    ("M", "Professional, scientific and technical activities"),
    ("N", "Administrative and support service activities"),
    ("O", "Public administration and defence; compulsory social security"),
    ("P", "Education"),
    ("Q", "Human health and social work activities"),
    ("R", "Arts, entertainment and recreation"),
    ("S", "Other service activities"),
]
NACE_ROW_ORDER = [
    ("A", "Agriculture, forestry and fishing", False),
    ("A_agri", "Agriculture (sub-row)", True),
    ("A_forestry", "Forestry (sub-row)", True),
    ("A_fishing", "Fishing (sub-row)", True),
] + [(c, l, False) for c, l in NACE_TOP[1:]] + [("Total", "Total", False)]


def clean(s):
    if s is None:
        return ""
    return re.sub(r"\s+", " ", s.replace("\n", " ")).strip()


def count_num(s):
    s = clean(s).replace(",", "").replace(" ", "")
    if s in ("", "-", "–", "—"):
        return None
    try:
        return int(float(s))
    except Exception:
        return None


def count_or_float(s):
    s = clean(s).replace(",", "").replace(" ", "")
    if s in ("", "-", "–", "—"):
        return None
    try:
        return float(s)
    except Exception:
        return None


def rate_num(s):
    """Parse PyMuPDF cell text for one-decimal rate cells.

    Observed patterns: '23.9' -> '. 239' or '239 .' etc. Strip spaces/dots;
    if a dot was present, one-decimal value = digits / 10 (verified against
    printed page text). No dot => integer-ish rate (e.g. '6' = 6.0).
    """
    raw = clean(s)
    if raw in ("", "-", "–", "—"):
        return None
    has_dot = "." in raw
    digits = re.sub(r"[^0-9]", "", raw)
    if digits == "":
        return None
    if has_dot:
        return int(digits) / 10.0
    return float(digits)


def pct_num(s):
    s = clean(s).replace("%", "").strip()
    if s == "":
        return None
    try:
        return float(s)
    except Exception:
        return None


def pdf_table(fn, page, idx=0):
    doc = pymupdf.open(os.path.join(SRC, fn))
    tabs = doc[page - 1].find_tables()
    if idx >= len(tabs.tables):
        raise RuntimeError("no table %d on %s p%d (found %d)" % (idx, fn, page, len(tabs.tables)))
    return [list(r) for r in tabs.tables[idx].extract()]


# ---------------------------------------------------------------- Table 3.3
def parse_table33(edition, fn, page):
    rows = pdf_table(fn, page, 0)
    years = [clean(c) for c in rows[1][1:-1]]
    assert years == [str(y) for y in range(int(years[0]), int(years[0]) + 10)], (edition, years)
    data = []
    for ri in range(2, 25):
        code, label, sub = NACE_ROW_ORDER[ri - 2]
        vals = [count_num(c) for c in rows[ri][1:-1]]
        tot = count_num(rows[ri][-1])
        assert all(v is not None for v in vals), (edition, code, rows[ri])
        assert tot is not None, (edition, code)
        data.append({"sector_code": code, "sector_label": label, "is_subrow": sub,
                     "values": dict(zip(years, vals)), "year_total": tot})
    # checks
    checks = []
    top = [d for d in data if not d["is_subrow"] and d["sector_code"] != "Total"]
    tot = [d for d in data if d["sector_code"] == "Total"][0]
    for y in years:
        s = sum(d["values"][y] for d in top)
        checks.append({"check": "sector_sum_eq_total_%s" % y, "computed": s, "published": tot["values"][y], "pass": s == tot["values"][y]})
    for d in data:
        s = sum(d["values"].values())
        checks.append({"check": "row_year_sum_%s" % d["sector_code"], "computed": s, "published": d["year_total"], "pass": s == d["year_total"]})
    # A equals subrows
    a = [d for d in data if d["sector_code"] == "A"][0]
    subs = [d for d in data if d["sector_code"].startswith("A_")]
    for y in years:
        s = sum(d["values"][y] for d in subs)
        checks.append({"check": "A_eq_subrows_%s" % y, "computed": s, "published": a["values"][y], "pass": s == a["values"][y]})
    return {"edition": edition, "years": years, "rows": data, "checks": checks}


# ---------------------------------------------------------------- Table 3.2
T32_COUNT_COLS = {
    "employment": 2,
    "injury_total": 4,
    "injury_0_3": 5,
    "injury_4plus": 6,
    "injury_days_lost": 7,
    "illness_total": 9,
    "illness_0_3": 10,
    "illness_4plus": 11,
    "illness_days_lost": 12,
    "total_injury_or_illness": 14,
    "total_4plus": 15,
    "total_days_lost": 16,
}
T32_RATE_COLS = {
    "injury_total_rate": 5,
    "injury_0_3_rate": 6,
    "injury_4plus_rate": 7,
    "illness_total_rate": 10,
    "illness_0_3_rate": 11,
    "illness_4plus_rate": 12,
    "total_injury_or_illness_rate": 15,
    "total_4plus_rate": 16,
}


def parse_table32(edition, fn, page):
    rows = pdf_table(fn, page, 0)
    assert len(rows) == 15 and len(rows[0]) == 17, (edition, len(rows), len(rows[0]))
    rate_keys = list(T32_RATE_COLS.keys())
    count_keys = list(T32_COUNT_COLS.keys())

    def numeric_cells(row):
        out = []
        for c in row[2:]:
            t = clean(c)
            if t == "" or not any(ch.isdigit() for ch in t):
                continue
            if re.fullmatch(r"[0-9.,\s%\-–—]+", t):
                out.append(t)
        return out

    out = []
    for pair in range(7):
        rate_row = rows[pair * 2]
        cnt_row = rows[pair * 2 + 1]
        year = clean(rate_row[0])
        assert re.fullmatch(r"20\d\d", year), (edition, year, rate_row[0])
        rnums = numeric_cells(rate_row)
        cnums = numeric_cells(cnt_row)
        assert len(rnums) == len(rate_keys) == 8, (edition, year, rnums, rate_row)
        assert len(cnums) == len(count_keys) == 12, (edition, year, cnums, cnt_row)
        rec = {"year": year}
        for k, raw in zip(count_keys, cnums):
            rec[k] = count_num(raw)
        for k, raw in zip(rate_keys, rnums):
            rec[k] = rate_num(raw)
        for k, v in rec.items():
            if k != "year":
                assert v is not None, (edition, year, k, rate_row, cnt_row)
        out.append(rec)
    out.sort(key=lambda r: r["year"])
    return {"edition": edition, "rows": out}


# ---------------------------------------------------------------- Table 3.4 & 3.5
SECTOR_KEY_ORDER = [
    ("accommodation", "Accommodation and food service activities", "I"),
    ("administrative", "Administrative and support service activities", "N"),
    ("agricultur", "Agriculture, forestry and fishing", "A"),
    ("arts", "Arts, entertainment and recreation", "R"),
    ("construction", "Construction", "F"),
    ("humanhealth", "Human health and social work activities", "Q"),
    ("industry", "Industry", "B-E"),
    ("publicadmin", "Public administration and defence; compulsory social security", "O"),
    ("transport", "Transportation and storage", "H"),
    ("water", "Water supply, sewerage, waste management and remediation activities", "E"),
    ("wholesale", "Wholesale and retail trade; repair of motor vehicles and motorcycles", "G"),
    ("manufacturing", "Manufacturing", "C"),
    ("mining", "Mining and quarrying", "B"),
    ("othernace", "Other NACE activities", "R-U"),
]


def canon_sector(label, with_code=True):
    s = re.sub(r"[^a-z]", "", clean(label).lower())
    if s.startswith("total"):
        return "Total"
    for key, name, code in SECTOR_KEY_ORDER:
        if key in s:
            if not with_code:
                return name
            if code == "B-E":
                return name + " (B to E)"
            if code == "R-U":
                return name + " (R to U)"
            return name + " (%s)" % code
    return clean(label)


TRIGGER_FIX = {
    "attackbyanimal": "Attack by animal",
    "breakageofmaterialatjoints": "Breakage of material at joints",
    "fallfromheight": "Fall from height",
    "fallcollapseofmaterialfromabove": "Fall, collapse of material - from above",
    "fallcollapseofmaterialonsamelevel": "Fall, collapse of material - on same level",
    "lossofcontrolofanimal": "Loss of control of animal",
    "lossofcontrolofmachine": "Loss of control of machine",
    "lossofcontrolofvehicle": "Loss of control of vehicle",
    "lossofcontrolofobjectbeingworkedon": "Loss of control of object being worked on",
    "other": "Other",
    "total": "Total",
}


def canon_trigger(label):
    s = re.sub(r"[^a-z]", "", clean(label).lower())
    return TRIGGER_FIX.get(s, clean(label))


def parse_table34_2025():
    rows = pdf_table("HSA_annual_review_2024_2025.pdf", 36, 0)
    out = []
    for r in rows[2:]:
        label = clean(r[0])
        if not label:
            continue
        rec = {
            "sector": canon_sector(label),
            "employee": count_num(r[1]),
            "self_employed": count_num(r[2]),
            "family_worker": count_num(r[3]),
            "worker_total": count_num(r[4]),
            "worker_rate_per_100k": rate_num(r[5]),
            "non_worker": count_num(r[6]),
            "total": count_num(r[7]),
            "fatality_rate_per_100k": rate_num(r[8]),
        }
        out.append(rec)
    return out


def parse_table34_2024():
    rows = pdf_table("HSA_annual_review_2023_2024.pdf", 36, 0)
    out = []
    for r in rows[2:]:
        label = clean(r[0])
        if not label:
            continue
        rec = {
            "sector": canon_sector(label),
            "employee": count_num(r[1]),
            "self_employed": count_num(r[2]),
            "family_worker": count_num(r[3]),
            "trainee": count_num(r[4]),
            "worker_total": count_num(r[5]),
            "worker_rate_per_100k": rate_num(r[6]),
            "non_worker": count_num(r[7]),
            "total": count_num(r[8]),
            "fatality_rate_per_100k": rate_num(r[9]),
        }
        out.append(rec)
    return out


def parse_table35(fn, page, year):
    rows = pdf_table(fn, page, 1)
    hdr = [clean(c) for c in rows[0][1:]]
    out = []
    for r in rows[1:13]:
        label = clean(r[0])
        if not label:
            continue
        vals = [count_num(c) for c in r[1:]]
        out.append({"sector": canon_sector(label), "age_counts": dict(zip(hdr[:-1], vals[:-1])), "total": vals[-1]})
    # rows[13] percentages, rows[14] counts for total row
    pct_row = rows[13]
    cnt_row = rows[14]
    totals = {"pct": [pct_num(c) for c in pct_row[1:]], "counts": [count_num(c) for c in cnt_row[1:]]}
    return {"year": year, "header": hdr, "sector_rows": out, "total_row": totals, "rows_raw": rows}


def parse_table36():
    rows = pdf_table("HSA_annual_review_2024_2025.pdf", 37, 0)
    years = [clean(c) for c in rows[0][1:]]
    out = []
    for r in rows[1:]:
        lab = clean(r[0])
        gmap = {"Irishworkers": "Irish workers", "NonIrishworkers": "Non-Irish workers", "AllWorkers": "All workers"}
        out.append({"group": gmap.get(lab, lab), "rates": {y: rate_num(r[i + 1]) for i, y in enumerate(years)}})
    return {"years": years, "rows": out}


def parse_table37():
    rows = pdf_table("HSA_annual_review_2024_2025.pdf", 37, 1)
    hdr = [canon_sector(c, with_code=False) for c in rows[0][1:]]
    out = []
    for r in rows[1:]:
        lab = clean(r[0])
        vals = [count_num(c) for c in r[1:-2]]
        total = count_num(r[-2])
        pct = pct_num(r[-1])
        out.append({"trigger": canon_trigger(lab), "sectors": dict(zip(hdr[:-2], vals)), "total": total, "pct": pct})
    return out


# ---------------------------------------------------------------- Table 1.1 / 1.2
SECTOR_CODE_BY_KEY = [
    ("humanhealth", "Q", "Human health and social work activities"),
    ("manufactur", "C", "Manufacturing"),
    ("wholesale", "G", "Wholesale and retail trade; repair of motor vehicles and motorcycles"),
    ("publicadmin", "O", "Public administration and defence; compulsory social security"),
    ("transport", "H", "Transportation and storage"),
    ("construction", "F", "Construction"),
    ("education", "P", "Education"),
    ("administrative", "N", "Administrative and support service activities"),
    ("otherservice", "S", "Other service activities"),
    ("accommodation", "I", "Accommodation and food service activities"),
    ("profession", "M", "Professional, scientific and technical activities"),
    ("watersupply", "E", "Water supply, sewerage, waste management and remediation activities"),
    ("agricultur", "A", "Agriculture, forestry and fishing"),
    ("financial", "K", "Financial and insurance activities"),
    ("information", "J", "Information and communication"),
    ("realestate", "L", "Real estate activities"),
    ("electric", "D", "Electricity; gas, steam and air conditioning supply"),
    ("mining", "B", "Mining and quarrying"),
    ("arts", "R", "Arts, entertainment and recreation"),
]


def map_sector(label):
    s = clean(label).lower()
    for key, code, name in SECTOR_CODE_BY_KEY:
        if key in s:
            return code, name
    return None, clean(label)


def parse_table11(edition, fn, page):
    rows = pdf_table(fn, page, 0)
    out = []
    for r in rows[1:]:
        label = clean(r[0])
        if not label:
            continue
        if label.lower().startswith("total"):
            code, name = "Total", "Total"
        else:
            code, name = map_sector(label)
        code_prefix = re.match(r"^([A-S])\b", label)
        if code_prefix and code == None:
            code = code_prefix.group(1)
        out.append({"sector_code": code, "sector_label": name if code != "Total" else "Total",
                    "raw_label": label,
                    "worker": count_num(r[1]), "worker_pct": pct_num(r[2]),
                    "non_worker": count_num(r[3]), "non_worker_pct": pct_num(r[4]),
                    "total": count_num(r[5]), "total_pct": pct_num(r[6])})
    return out


def parse_table12(edition, fn, page):
    rows = pdf_table(fn, page, 0)
    out = []
    for r in rows[1:]:
        lab = clean(r[0])
        if not lab:
            continue
        out.append({"employment_status": lab, "count": count_num(r[1]), "pct": pct_num(r[2])})
    return out


# ---------------------------------------------------------------- headline series (text-verified)
HEADLINE_PHRASES = {
    "fatal": {
        "2018-2019": [("2019", "47 fatal work-related accidents in 2019"), ("2018", "39 fatal accidents in 2018")],
        "2019-2020": [("2020", "53 fatal work-related incidents in Ireland in 2020"), ("2019", "47 fatal incidents in 2019")],
        "2020-2021": [("2021", "There were 38 work-related fatal incidents in 2021"), ("2020_rev", "reported as 53 in the 2019-2020 Annual Review of Workplace Injury, Illness and Fatality Statistics, but late reporting of an additional incident has brought this to 54")],
        "2021-2022": [("2022", "28 work-related fatal incidents in 2022"), ("2021", "with 38 fatal incidents occurring that year")],
        "2022-2023": [("2023", "43 fatal work-related incidents in Ireland in 2023"), ("2022", "figure of 38 fatal accidents recorded in 2022")],
        "2023-2024": [("2024", "36 fatal work-related incidents in Ireland in 2024"), ("2023", "figure of 43 fatal accidents recorded in 2023")],
        "2024-2025": [("2025", "63 fatal work-related incidents in Ireland in 2025"), ("2024", "figure of 36 fatal incidents recorded in 2024")],
    },
    "nonfatal": {
        "2018-2019": [("2019", "In 2019, 9,335 non-fatal injuries were reported to the Authority")],
        "2019-2020": [("2020", "In 2020, 7,417 non-fatal incidents were reported to the Authority")],
        "2020-2021": [("2021", "There were 8,279 non-fatal incidents reported in 2021")],
        "2021-2022": [("2022", "In 2022, 9,070 non-fatal injuries were reported to the Authority"), ("2021_rev", "reported as 8,279 in the 2020-2021 Annual Review of Workplace Injury, Illness and Fatality Statistics, but some late reporting of additional incidents has brought this to 8,371")],
        "2022-2023": [("2023", "In 2023, 10,096 non-fatal injuries were reported to the Authority"), ("2022_rev", "reported as 9,070 in the 2021-2022 Annual Review of Workplace Injury, Illness and Fatality Statistics but some late reporting of additional incidents has brought this to 9,092")],
        "2023-2024": [("2024", "In 2024, 10,441 non-fatal incidents were reported to the Authority"), ("2023_rev", "reported as 10,096 in the 2022-2023 Annual Review of Workplace Injury, Illness and Fatality Statistics but some late reporting of additional incidents has brought this to 10,113")],
        "2024-2025": [("2025", "11,086 non-fatal injuries were reported to the Authority"), ("2024_rev", "reported as 10,441 in the 2023-2024 Annual Review of Workplace Injuries, Illnesses and Fatalities but re-classification of a number of incidents has brought this to 10,437")],
    },
}


def norm_text(s):
    return re.sub(r"\s+", " ", s).strip()


def verify_phrases():
    out = []
    texts = {k: norm_text(open(v, encoding="utf-8").read()) for k, v in TXT.items()}
    for kind, edmap in HEADLINE_PHRASES.items():
        for ed, items in edmap.items():
            for key, phrase in items:
                p = norm_text(phrase)
                found = p in texts[ed]
                out.append({"kind": kind, "edition": ed, "key": key, "phrase": phrase, "found": found})
    return out


# ---------------------------------------------------------------- CSO Table 3.2 checks/revisions
def cso_internal_checks(rows):
    checks = []
    for r in rows:
        y = r["year"]
        emp = r["employment"]
        pairs = [
            ("injury_total_eq_0_3_plus_4plus", r["injury_total"], r["injury_0_3"] + r["injury_4plus"]),
            ("illness_total_eq_0_3_plus_4plus", r["illness_total"], r["illness_0_3"] + r["illness_4plus"]),
            ("total_injury_or_illness_eq_injury_plus_illness", r["total_injury_or_illness"], r["injury_total"] + r["illness_total"]),
            ("total_4plus_eq_injury4plus_plus_illness4plus", r["total_4plus"], r["injury_4plus"] + r["illness_4plus"]),
            ("total_days_lost_eq_injury_days_plus_illness_days", r["total_days_lost"], r["injury_days_lost"] + r["illness_days_lost"]),
        ]
        for name, pub, comp in pairs:
            checks.append({"year": y, "check": name, "published": pub, "components_sum": comp,
                           "diff": pub - comp, "pass": pub == comp})
        # rate checks
        rate_defs = [
            ("injury_total_rate", r["injury_total"], r["injury_total_rate"]),
            ("injury_0_3_rate", r["injury_0_3"], r["injury_0_3_rate"]),
            ("injury_4plus_rate", r["injury_4plus"], r["injury_4plus_rate"]),
            ("illness_total_rate", r["illness_total"], r["illness_total_rate"]),
            ("illness_0_3_rate", r["illness_0_3"], r["illness_0_3_rate"]),
            ("illness_4plus_rate", r["illness_4plus"], r["illness_4plus_rate"]),
            ("total_injury_or_illness_rate", r["total_injury_or_illness"], r["total_injury_or_illness_rate"]),
            ("total_4plus_rate", r["total_4plus"], r["total_4plus_rate"]),
        ]
        for name, cnt, pub in rate_defs:
            rec = cnt / emp * 1000.0
            diff = rec - pub
            checks.append({"year": y, "check": name, "published": pub, "count": cnt, "employment": emp,
                           "recomputed_rate": round(rec, 4), "diff": round(diff, 4),
                           "pass": abs(diff) <= 0.05})
    return checks


def cso_revisions(editions):
    """Long-format overlap comparison for CSO Table 3.2 across editions."""
    measures = list(T32_COUNT_COLS.keys()) + list(T32_RATE_COLS.keys())
    by_key = {}
    for ed, data in editions.items():
        for r in data["rows"]:
            by_key.setdefault(r["year"], {})[ed] = r
    out = []
    ed_order = ["2022-2023", "2023-2024", "2024-2025"]
    for y in sorted(by_key):
        for m in measures:
            row = {"year": y, "measure": m}
            vals = []
            for ed in ed_order:
                rec = by_key[y].get(ed)
                v = rec.get(m) if rec else None
                row["ed_" + ed.replace("-", "_")] = v
                vals.append(v)
            present = [v for v in vals if v is not None]
            row["changed"] = len(set(present)) > 1
            out.append(row)
    return out


# ---------------------------------------------------------------- JSON-stat
def jsonstat_rows(path):
    j = json.load(open(path, encoding="utf-8"))
    dims = j["dimension"]
    ids = j["id"]
    sizes = j["size"]
    inv = {}
    for d in ids:
        idx = dims[d]["category"]["index"]
        inv[d] = {v: k for k, v in idx.items()} if isinstance(idx, dict) else {i: k for i, k in enumerate(idx)}
    lab = {d: dims[d]["category"].get("label", {}) for d in ids}
    strides = []
    st = 1
    for s in reversed(sizes):
        strides.append(st)
        st *= s
    strides = list(reversed(strides))
    vals = j["value"]
    items = vals.items() if isinstance(vals, dict) else list(enumerate(vals))
    out = []
    for flat, v in items:
        if v is None:
            continue
        flat = int(flat)
        codes = {ids[i]: inv[ids[i]][(flat // strides[i]) % sizes[i]] for i in range(len(ids))}
        out.append((codes, v))
    return j, out, lab


def parse_qlf47():
    p = os.path.join(SRC, "CSO_QLF47_employment.json")
    j, rs, lab = jsonstat_rows(p)
    q = {}
    for c, v in rs:
        if c.get("C02598V03152") == "-" and c.get("C04004V04762") == "-":
            q[c["TLIST(Q1)"]] = v
    rows = []
    for quarter in sorted(q):
        y = int(quarter[:4])
        k = int(quarter[4])
        rows.append({"year": y, "quarter": k, "period": quarter, "employment_thousand": q[quarter]})
    years = sorted(set(r["year"] for r in rows))
    annual = {}
    for y in years:
        qs = [r["employment_thousand"] for r in rows if r["year"] == y]
        if len(qs) == 4:
            annual[str(y)] = {"mean": sum(qs) / 4.0, "q4": qs[-1], "n_q": 4}
        else:
            annual[str(y)] = {"mean": sum(qs) / len(qs), "q4": qs[-1] if qs else None, "n_q": len(qs)}
    # fill annual mean for each quarter row
    for r in rows:
        a = annual[str(r["year"])]
        r["annual_mean_thousand"] = round(a["mean"], 4)
        r["complete_year"] = a["n_q"] == 4
    return {"rows": rows, "annual": annual}


def parse_eurostat():
    out = {}
    # fatal
    j, rs, lab = jsonstat_rows(os.path.join(SRC, "Eurostat_hsw_n2_02.json"))
    fatal = {}
    for c, v in rs:
        if c.get("nace_r2") == "TOTAL":
            fatal.setdefault(c["time"], {})[c["unit"]] = v
    out["fatal_total"] = {y: fatal[y] for y in sorted(fatal)}
    # fatal by nace 2024
    fatal24 = {}
    for c, v in rs:
        if c.get("time") == "2024":
            fatal24.setdefault(c["nace_r2"], {})[c["unit"]] = v
    out["fatal_by_nace_2024"] = fatal24
    # non-fatal hsw_n2_01
    j, rs, lab = jsonstat_rows(os.path.join(SRC, "Eurostat_hsw_n2_01.json"))
    nf = {}
    for c, v in rs:
        if c.get("nace_r2") == "TOTAL" and c.get("sex") == "T":
            nf.setdefault(c["time"], {})[c["unit"]] = v
    out["nonfatal_total"] = {y: nf[y] for y in sorted(nf)}
    nf24 = {}
    for c, v in rs:
        if c.get("time") == "2024" and c.get("sex") == "T":
            nf24.setdefault(c["nace_r2"], {})[c["unit"]] = v
    out["nonfatal_by_nace_2024"] = nf24
    out["nace_labels"] = lab.get("nace_r2", {})
    # non-fatal by age total
    j, rs, lab = jsonstat_rows(os.path.join(SRC, "Eurostat_hsw_n2_03.json"))
    age24 = {}
    for c, v in rs:
        if c.get("time") == "2024" and c.get("nace_r2") == "TOTAL":
            age24.setdefault(c["age"], {})[c["unit"]] = v
    out["nonfatal_by_age_2024"] = age24
    return out


# ---------------------------------------------------------------- press release
def parse_press():
    path = os.path.join(SRC, "HSA_fatalities_2025_press_release.html")
    html = open(path, encoding="utf-8", errors="replace").read()
    soup = BeautifulSoup(html, "lxml")
    tabs = soup.find_all("table")
    out = {}

    def cell_lines(td):
        parts = []
        for p in td.find_all(["p", "li"], recursive=True):
            txt = clean(p.get_text(" "))
            if txt and txt not in parts:
                parts.append(txt)
        if not parts:
            t = clean(td.get_text(" "))
            if t:
                parts.append(t)
        return parts

    # table 0: NACE
    rows = tabs[0].find_all("tr")
    nace = []
    for tr in rows[1:]:
        tds = tr.find_all("td")
        lab = clean(tds[0].get_text(" "))
        vals = [count_num(x) for x in cell_lines(tds[1])]
        if lab.startswith("Agriculture, Forestry"):
            nace.append({"row_label": "Agriculture, Forestry and Fishing", "values": [sum(vals)], "is_subrow": False})
            for sub, v in zip(["Agriculture", "Forestry", "Fishing"], vals):
                nace.append({"row_label": sub, "values": [v], "is_subrow": True})
        elif lab.upper() == "TOTAL":
            nace.append({"row_label": "TOTAL", "values": vals, "is_subrow": False})
        else:
            nace.append({"row_label": lab, "values": vals, "is_subrow": False})
    out["nace"] = nace
    # table 1: cause
    rows = tabs[1].find_all("tr")
    cause = []
    for tr in rows[1:]:
        tds = tr.find_all("td")
        cause.append({"cause": clean(tds[0].get_text(" ")), "fatalities": count_num(tds[1].get_text(" "))})
    out["cause"] = cause
    # table 2: age
    rows = tabs[2].find_all("tr")
    age = []
    for tr in rows[1:]:
        tds = tr.find_all("td")
        age.append({"age_group": clean(tds[0].get_text(" ")), "fatalities": count_num(tds[1].get_text(" "))})
    out["age"] = age
    # table 3: county
    rows = tabs[3].find_all("tr")
    county = []
    for tr in rows[1:]:
        tds = tr.find_all("td")
        county.append({"county": clean(tds[0].get_text(" ")), "fatalities": count_num(tds[1].get_text(" "))})
    out["county"] = county
    # table 4: rate series
    rows = tabs[4].find_all("tr")
    years = [clean(x.get_text(" ")) for x in rows[0].find_all(["td", "th"])[1:]]
    rates = [count_or_float(x.get_text(" ")) for x in rows[1].find_all(["td", "th"])[1:]]
    out["rate_series"] = {"years": years, "rates": rates}
    # publication date / as-of
    text = clean(soup.get_text(" "))
    m = re.search(r"Provisional figures as of ([0-9/]+)", text)
    out["as_of"] = m.group(1) if m else None
    m2 = re.search(r"Monday\s+5th\s+January\s+2026", text)
    out["date_check"] = bool(m2)
    return out


# ---------------------------------------------------------------- writers
def write_csv(name, fieldnames, rows):
    path = os.path.join(OUT, name)
    with io.open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


def main():
    checks = []
    results = {}

    # --- Table 3.3 across editions
    t33 = {
        "2022-2023": parse_table33("2022-2023", REVIEWS["2022-2023"], 37),
        "2023-2024": parse_table33("2023-2024", REVIEWS["2023-2024"], 35),
        "2024-2025": parse_table33("2024-2025", REVIEWS["2024-2025"], 35),
    }
    for ed, d in t33.items():
        for c in d["checks"]:
            c["edition"] = ed
            checks.append(c)
    latest = t33["2024-2025"]
    years = latest["years"]
    # panel 1
    fields = ["sector_code", "sector_label", "is_subrow"] + ["y" + y for y in years] + ["total_2016_2025"]
    rows = []
    for r in latest["rows"]:
        rec = {"sector_code": r["sector_code"], "sector_label": r["sector_label"], "is_subrow": r["is_subrow"]}
        for y in years:
            rec["y" + y] = r["values"][y]
        rec["total_2016_2025"] = r["year_total"]
        rows.append(rec)
    write_csv("ie_fatal_sector_2016_2025.csv", fields, rows)

    # panel 2 overlap across editions
    all_codes = [x[0] for x in NACE_ROW_ORDER]
    code_label = {x[0]: x[1] for x in NACE_ROW_ORDER}
    ov = []
    for y in ["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023"]:
        for code in all_codes:
            vals = {}
            for ed in t33:
                row = [r for r in t33[ed]["rows"] if r["sector_code"] == code][0]
                vals[ed] = row["values"].get(y)
            present = [v for v in vals.values() if v is not None]
            rec = {"year": y, "sector_code": code, "sector_label": code_label[code]}
            for ed in t33:
                rec["ed_" + ed.replace("-", "_")] = vals[ed]
            rec["max_minus_min"] = max(present) - min(present) if present else None
            rec["changed"] = len(set(present)) > 1
            ov.append(rec)
    write_csv("ie_fatal_sector_edition_overlap.csv",
              ["year", "sector_code", "sector_label", "ed_2022_2023", "ed_2023_2024", "ed_2024_2025", "max_minus_min", "changed"], ov)

    # --- headline series (verified phrases)
    vp = verify_phrases()
    checks.extend({"check": "headline_phrase_%s_%s_%s" % (x["kind"], x["edition"], x["key"]), "pass": x["found"], "detail": x["phrase"]} for x in vp)
    fatal_series = [
        {"year": "2016", "first_edition": "not in 2018-2019/2019-2020 reviews", "first_reported": None, "latest_reported": 48, "revision": None, "revision_pct": None, "footnote": "first appears in appendix Table 3.3 (2022-2023 edition), 2014-2023 series"},
        {"year": "2017", "first_edition": "not in 2018-2019/2019-2020 reviews", "first_reported": None, "latest_reported": 48, "revision": None, "revision_pct": None, "footnote": "first appears in appendix Table 3.3 (2022-2023 edition), 2014-2023 series"},
        {"year": "2018", "first_edition": "2018-2019", "first_reported": 39, "latest_reported": 39, "revision": 0, "revision_pct": 0.0, "footnote": "no change across editions"},
        {"year": "2019", "first_edition": "2018-2019", "first_reported": 47, "latest_reported": 49, "revision": 2, "revision_pct": round(2 / 47 * 100, 2), "footnote": "later appendix tables show 49; no edition-to-edition revision footnote located in reviewed texts"},
        {"year": "2020", "first_edition": "2019-2020", "first_reported": 53, "latest_reported": 54, "revision": 1, "revision_pct": round(1 / 53 * 100, 2), "footnote": "2020-2021 review: late reporting of an additional incident brought 53 to 54"},
        {"year": "2021", "first_edition": "2020-2021", "first_reported": 38, "latest_reported": 38, "revision": 0, "revision_pct": 0.0, "footnote": "no change across editions"},
        {"year": "2022", "first_edition": "2021-2022", "first_reported": 28, "latest_reported": 38, "revision": 10, "revision_pct": round(10 / 28 * 100, 2), "footnote": "2021-2022 review reported 28; 2022-2023 review and later appendix tables show 38; no revision footnote located"},
        {"year": "2023", "first_edition": "2022-2023", "first_reported": 43, "latest_reported": 44, "revision": 1, "revision_pct": round(1 / 43 * 100, 2), "footnote": "2024-2025 Table 3.3 shows 44; only Construction differs (10 -> 11); no revision footnote located"},
        {"year": "2024", "first_edition": "2023-2024", "first_reported": 36, "latest_reported": 36, "revision": 0, "revision_pct": 0.0, "footnote": "no change across editions"},
        {"year": "2025", "first_edition": "2026-01-05 press release (provisional as of 02/01/2026)", "first_reported": 58, "latest_reported": 63, "revision": 5, "revision_pct": round(5 / 58 * 100, 2), "footnote": "preliminary press release 58; 2024-2025 review final 63; five sectors +1 each (A,F,G,Q,R); age 45-54 +2, 55-64 +1, 65+ +2; self-employed 23 -> 25"},
    ]
    write_csv("ie_fatal_annual_revisions.csv",
              ["year", "first_edition", "first_reported", "latest_reported", "revision", "revision_pct", "footnote"], fatal_series)
    nonfatal_series = [
        {"year": "2019", "first_edition": "2018-2019", "first_reported": 9335, "latest_reported": 9335, "revision": 0, "revision_pct": 0.0, "footnote": "only first report available in reviewed editions"},
        {"year": "2020", "first_edition": "2019-2020", "first_reported": 7417, "latest_reported": 8279, "revision": 862, "revision_pct": round(862 / 7417 * 100, 2), "footnote": "2020-2021 review: late reporting of additional incidents brought 7,417 to 8,279"},
        {"year": "2021", "first_edition": "2020-2021", "first_reported": 8279, "latest_reported": 8371, "revision": 92, "revision_pct": round(92 / 8279 * 100, 2), "footnote": "2021-2022 review: late reporting brought 8,279 to 8,371"},
        {"year": "2022", "first_edition": "2021-2022", "first_reported": 9070, "latest_reported": 9092, "revision": 22, "revision_pct": round(22 / 9070 * 100, 2), "footnote": "2022-2023 review: late reporting brought 9,070 to 9,092"},
        {"year": "2023", "first_edition": "2022-2023", "first_reported": 10096, "latest_reported": 10113, "revision": 17, "revision_pct": round(17 / 10096 * 100, 2), "footnote": "2023-2024 review: late reporting brought 10,096 to 10,113"},
        {"year": "2024", "first_edition": "2023-2024", "first_reported": 10441, "latest_reported": 10437, "revision": -4, "revision_pct": round(-4 / 10441 * 100, 2), "footnote": "2024-2025 review: re-classification of a number of incidents brought 10,441 to 10,437"},
        {"year": "2025", "first_edition": "2024-2025", "first_reported": 11086, "latest_reported": 11086, "revision": 0, "revision_pct": 0.0, "footnote": "first report in 2024-2025 review"},
    ]
    write_csv("ie_nonfatal_annual_revisions.csv",
              ["year", "first_edition", "first_reported", "latest_reported", "revision", "revision_pct", "footnote"], nonfatal_series)

    # --- Table 3.4 2025 / 2024, 3.5, 3.6, 3.7
    t34_25 = parse_table34_2025()
    write_csv("ie_fatal_2025_by_sector_status.csv",
              ["sector", "employee", "self_employed", "family_worker", "worker_total", "worker_rate_per_100k", "non_worker", "total", "fatality_rate_per_100k"], t34_25)
    t34_24 = parse_table34_2024()
    write_csv("ie_fatal_2024_by_sector_status.csv",
              ["sector", "employee", "self_employed", "family_worker", "trainee", "worker_total", "worker_rate_per_100k", "non_worker", "total", "fatality_rate_per_100k"], t34_24)

    t35 = parse_table35(REVIEWS["2024-2025"], 36, "2025")
    age_rows = []
    for r in t35["sector_rows"]:
        rec = {"sector": r["sector"]}
        rec.update({k: v for k, v in r["age_counts"].items()})
        rec["total"] = r["total"]
        age_rows.append(rec)
    age_fields = ["sector"] + t35["header"][:-1] + ["total"]
    write_csv("ie_fatal_2025_age_sector.csv", age_fields, age_rows)
    write_csv("ie_fatal_2025_age_totals.csv", ["age_band", "count", "published_pct", "recomputed_pct"],
              [{"age_band": t35["header"][i], "count": t35["total_row"]["counts"][i],
                "published_pct": t35["total_row"]["pct"][i],
                "recomputed_pct": round(t35["total_row"]["counts"][i] / 63 * 100, 2)} for i in range(len(t35["header"]))])

    t36 = parse_table36()
    write_csv("ie_fatal_nationality_rates_2017_2025.csv", ["group"] + t36["years"],
              [dict({"group": r["group"]}, **{y: r["rates"][y] for y in t36["years"]}) for r in t36["rows"]])

    t37 = parse_table37()
    trig_rows = []
    for r in t37:
        rec = {"trigger": r["trigger"]}
        rec.update(r["sectors"])
        rec["total"] = r["total"]
        rec["pct"] = r["pct"]
        trig_rows.append(rec)
    trig_fields = ["trigger"] + list(t37[0]["sectors"].keys()) + ["total", "pct"]
    write_csv("ie_fatal_2025_trigger_sector.csv", trig_fields, trig_rows)

    # --- Table 1.1 / 1.2 for 2025 and 2024
    t11_25 = parse_table11("2024-2025", REVIEWS["2024-2025"], 11)
    write_csv("ie_nonfatal_2025_by_sector.csv",
              ["sector_code", "sector_label", "raw_label", "worker", "worker_pct", "non_worker", "non_worker_pct", "total", "total_pct"], t11_25)
    t12_25 = parse_table12("2024-2025", REVIEWS["2024-2025"], 12)
    write_csv("ie_nonfatal_2025_employment_status.csv", ["employment_status", "count", "pct"], t12_25)
    t11_24 = parse_table11("2023-2024", REVIEWS["2023-2024"], 11)
    write_csv("ie_nonfatal_2024_by_sector.csv",
              ["sector_code", "sector_label", "raw_label", "worker", "worker_pct", "non_worker", "non_worker_pct", "total", "total_pct"], t11_24)
    t12_24 = parse_table12("2023-2024", REVIEWS["2023-2024"], 12)
    write_csv("ie_nonfatal_2024_employment_status.csv", ["employment_status", "count", "pct"], t12_24)

    # --- CSO Table 3.2
    t32 = {
        "2022-2023": parse_table32("2022-2023", REVIEWS["2022-2023"], 36),
        "2023-2024": parse_table32("2023-2024", REVIEWS["2023-2024"], 34),
        "2024-2025": parse_table32("2024-2025", REVIEWS["2024-2025"], 34),
    }
    # merged panel 2016-2024: 2016-2017 from 2022-23; 2018-2024 from 2024-25
    merged = []
    for r in t32["2022-2023"]["rows"]:
        if r["year"] in ("2016", "2017"):
            rec = dict(r); rec["source_edition"] = "2022-2023"; merged.append(rec)
    for r in t32["2024-2025"]["rows"]:
        rec = dict(r); rec["source_edition"] = "2024-2025"; merged.append(rec)
    merged.sort(key=lambda r: r["year"])
    cols = ["source_edition"] + list(T32_COUNT_COLS.keys()) + list(T32_RATE_COLS.keys())
    write_csv("ie_cso_table32_2016_2024.csv", ["year"] + cols, merged)
    rev = cso_revisions(t32)
    write_csv("ie_cso_table32_edition_overlap.csv",
              ["year", "measure", "ed_2022_2023", "ed_2023_2024", "ed_2024_2025", "changed"], rev)
    ich = cso_internal_checks(t32["2024-2025"]["rows"])
    write_csv("ie_cso_table32_internal_checks.csv",
              ["year", "check", "published", "components_sum", "diff", "count", "employment", "recomputed_rate", "pass"], ich)
    ich_by_ed = {ed: cso_internal_checks(data["rows"]) for ed, data in t32.items()}
    ich_ed_rows = []
    for ed, items in ich_by_ed.items():
        for x in items:
            rec = {"edition": ed, "year": x["year"], "check": x["check"], "published": x.get("published"),
                   "components_sum": x.get("components_sum"), "diff": x.get("diff"),
                   "recomputed_rate": x.get("recomputed_rate"), "pass": x["pass"]}
            ich_ed_rows.append(rec)
    write_csv("ie_cso_table32_checks_by_edition.csv",
              ["edition", "year", "check", "published", "components_sum", "diff", "recomputed_rate", "pass"], ich_ed_rows)
    ich_counts = {ed: {"total": len(items), "fail": sum(1 for x in items if not x["pass"])} for ed, items in ich_by_ed.items()}

    # --- CSO QLF47
    qlf = parse_qlf47()
    write_csv("ie_cso_qlf47_quarterly_2021_2025.csv",
              ["year", "quarter", "period", "employment_thousand", "annual_mean_thousand", "complete_year"], qlf["rows"])

    # --- denominator recheck 2021-2025 (fatal totals from 2024-25 Table 3.3; workers 2024-25 from Table 3.4; earlier workers from text/Eurostat where available)
    total_by_year = {y: [r for r in latest["rows"] if r["sector_code"] == "Total"][0]["values"][y] for y in years}
    # employment series from CSO Table 3.2 merged + QLF47 2025
    emp_by_year = {r["year"]: r["employment"] for r in merged}
    emp_by_year["2025"] = round(qlf["annual"]["2025"]["mean"] * 1000)
    q4_by_year = {str(y): round(qlf["annual"][y]["q4"] * 1000) for y in qlf["annual"] if qlf["annual"][y]["q4"] is not None}
    # worker deaths from editions where published
    worker_by_year = {"2024": 29, "2025": 56}
    pub_overall_rate = {"2016": 2.3, "2017": 2.2, "2018": 1.7, "2019": 2.1, "2020": 2.4, "2021": 1.6, "2022": 1.5, "2023": 1.6, "2024": 1.3, "2025": 2.2}
    pub_worker_rate = {"2025": 2.0, "2024": 1.1}
    recheck = []
    for y in years:
        tot = total_by_year[y]
        emp = emp_by_year.get(y)
        rec = {"year": y, "total_fatal": tot, "worker_fatal": worker_by_year.get(y), "employment_annual_mean": emp,
               "employment_q4": q4_by_year.get(y),
               "recomputed_total_rate_annual_mean": round(tot / emp * 100000, 3) if emp else None,
               "recomputed_total_rate_q4": round(tot / q4_by_year[y] * 100000, 3) if q4_by_year.get(y) else None,
               "published_overall_rate": pub_overall_rate.get(y),
               "published_worker_rate": pub_worker_rate.get(y)}
        if worker_by_year.get(y) and emp:
            rec["recomputed_worker_rate_annual_mean"] = round(worker_by_year[y] / emp * 100000, 3)
        if worker_by_year.get(y) and q4_by_year.get(y):
            rec["recomputed_worker_rate_q4"] = round(worker_by_year[y] / q4_by_year[y] * 100000, 3)
        recheck.append(rec)
    write_csv("ie_denominator_recheck_2016_2025.csv",
              ["year", "total_fatal", "worker_fatal", "employment_annual_mean", "employment_q4",
               "recomputed_total_rate_annual_mean", "recomputed_total_rate_q4",
               "recomputed_worker_rate_annual_mean", "recomputed_worker_rate_q4",
               "published_overall_rate", "published_worker_rate"], recheck)

    # --- Eurostat
    es = parse_eurostat()
    fatal_rows = [{"year": y, "fatal_nr": es["fatal_total"][y].get("NR"), "fatal_rate_per_100k": es["fatal_total"][y].get("RT_INC")} for y in sorted(es["fatal_total"])]
    write_csv("ie_eurostat_fatal_2010_2024.csv", ["year", "fatal_nr", "fatal_rate_per_100k"], fatal_rows)
    nf_rows = [{"year": y, "nonfatal_nr": es["nonfatal_total"][y].get("NR"), "nonfatal_rate_per_100k": es["nonfatal_total"][y].get("RT_INC")} for y in sorted(es["nonfatal_total"])]
    write_csv("ie_eurostat_nonfatal_2010_2024.csv", ["year", "nonfatal_nr", "nonfatal_rate_per_100k"], nf_rows)
    # sector comparison 2024 (Eurostat NACE top sections available)
    sec_rows = []
    nace_lab = es["nace_labels"]
    for code in sorted(es["fatal_by_nace_2024"]):
        fr = es["fatal_by_nace_2024"][code]
        nr = es["nonfatal_by_nace_2024"].get(code, {})
        if fr.get("NR") is not None or nr.get("NR") is not None:
            sec_rows.append({"nace_code": code, "nace_label": nace_lab.get(code, code),
                             "fatal_2024_nr": fr.get("NR"), "fatal_2024_rate": fr.get("RT_INC"),
                             "nonfatal_2024_nr": nr.get("NR"), "nonfatal_2024_rate": nr.get("RT_INC")})
    write_csv("ie_eurostat_by_sector_2024.csv",
              ["nace_code", "nace_label", "fatal_2024_nr", "fatal_2024_rate", "nonfatal_2024_nr", "nonfatal_2024_rate"], sec_rows)

    # --- press release
    pr = parse_press()
    pr_nace_clean = []
    for item in pr["nace"]:
        if item["row_label"] == "TOTAL":
            continue
        pr_nace_clean.append({"sector": item["row_label"], "fatalities": item["values"][0],
                              "is_subrow": item.get("is_subrow", False)})
    write_csv("ie_prelim_2025_nace.csv", ["sector", "fatalities", "is_subrow"], pr_nace_clean)
    write_csv("ie_prelim_2025_cause.csv", ["cause", "fatalities"], pr["cause"])
    write_csv("ie_prelim_2025_age.csv", ["age_group", "fatalities"], pr["age"])
    write_csv("ie_prelim_2025_county.csv", ["county", "fatalities"], pr["county"])
    write_csv("ie_prelim_2025_rate_series.csv", ["year", "rate_per_100k"],
              [{"year": y, "rate_per_100k": r} for y, r in zip(pr["rate_series"]["years"], pr["rate_series"]["rates"])])

    # prelim vs final comparison
    final_nace = {
        "Agriculture, Forestry and Fishing": 27, "Administrative and Support Service Activities": 2,
        "Arts, Entertainment and Recreation": 3, "Construction": 11,
        "Human Health and Social Work Activities": 3, "Manufacturing": 5, "Mining and Quarrying": 1,
        "Public Administration and Defence; Compulsory Social Security": 1, "Transportation and Storage": 5,
        "Water Supply, Sewerage, Waste Management and Remediation Activities": 2,
        "Wholesale and Retail Trade": 2,
    }
    prelim_map = {}
    for r in pr_nace_clean:
        lab = r["sector"]
        prelim_map[lab] = prelim_map.get(lab, 0) + (r["fatalities"] or 0)
    cmp_rows = []
    for k, v in prelim_map.items():
        cmp_rows.append({"dimension": "NACE", "category": k, "preliminary": v, "final": None, "diff": None})
    # manual high-level comparison for the five changed sectors + other rows per final Table 3.4/3.3
    prelim_nace_norm = {
        "Agriculture, Forestry and Fishing": 26, "Construction": 10, "Wholesale and Retail Trade": 1,
        "Human Health and Social Work Activities": 2, "Arts, Entertainment and Recreation": 2,
        "Manufacturing": 5, "Mining and Quarrying": 1, "Public Administration and Defence; Compulsory Social Security": 1,
        "Transportation and Storage": 5, "Water Supply, Sewerage, Waste Management and Remediation Activities": 2,
        "Administrative and Support Service Activities": 2,
    }
    cmp2 = []
    for k, pv in prelim_nace_norm.items():
        fv = final_nace.get(k)
        cmp2.append({"dimension": "NACE", "category": k, "preliminary": pv, "final": fv,
                     "diff": (fv - pv) if fv is not None else None})
    # age comparison: prelim 65+ split (10+8+1=19) vs final 65+ 21; other bands same
    prelim_age = {r["age_group"]: r["fatalities"] for r in pr["age"]}
    final_age = {"0-17": 1, "18-24": 3, "25-34": 1, "35-44": 5, "45-54": 15, "55-64": 17, "65+": 21}
    prelim_age_agg = {"0-17": prelim_age.get("0-17"), "18-24": prelim_age.get("18-24"), "25-34": prelim_age.get("25-34"),
                      "35-44": prelim_age.get("35-44"), "45-54": prelim_age.get("45-54"), "55-64": prelim_age.get("55-64"),
                      "65+": sum(v for k, v in prelim_age.items() if k in ("65-74", "75-84", "85-94"))}
    for k in final_age:
        pv = prelim_age_agg.get(k); fv = final_age[k]
        cmp2.append({"dimension": "Age", "category": k, "preliminary": pv, "final": fv, "diff": (fv - pv) if pv is not None else None})
    # status
    cmp2.append({"dimension": "Employment status", "category": "Self-employed", "preliminary": 23, "final": 25, "diff": 2})
    write_csv("ie_prelim_vs_final_2025.csv", ["dimension", "category", "preliminary", "final", "diff"], cmp2)

    # --- validation checks
    # 3.3 latest totals
    def add(check, cond, **kw):
        d = {"check": check, "pass": bool(cond)}
        d.update(kw)
        checks.append(d)

    add("t33_latest_total_2025_63", [r for r in latest["rows"] if r["sector_code"] == "Total"][0]["values"]["2025"] == 63)
    add("t33_latest_total_2024_36", [r for r in latest["rows"] if r["sector_code"] == "Total"][0]["values"]["2024"] == 36)
    add("t34_2025_total_63", t34_25[-1]["total"] == 63, row=t34_25[-1])
    add("t34_2025_worker_56", t34_25[-1]["worker_total"] == 56)
    add("t34_2025_nonworker_7", t34_25[-1]["non_worker"] == 7)
    add("t34_2025_sector_total_sum_63", sum(r["total"] for r in t34_25[:-1]) == 63, val=sum(r["total"] for r in t34_25[:-1]))
    add("t34_2025_status_identity", all(r["employee"] + r["self_employed"] + r["family_worker"] == r["worker_total"] and r["worker_total"] + r["non_worker"] == r["total"] for r in t34_25))
    add("t34_2024_total_36", t34_24[-1]["total"] == 36, row=t34_24[-1])
    add("t34_2024_worker_29", t34_24[-1]["worker_total"] == 29)
    add("t34_2024_sector_total_sum_36", sum(r["total"] for r in t34_24[:-1]) == 36, val=sum(r["total"] for r in t34_24[:-1]))
    add("t34_2024_status_identity", all(r["employee"] + r["self_employed"] + r["family_worker"] + r["trainee"] == r["worker_total"] and r["worker_total"] + r["non_worker"] == r["total"] for r in t34_24))
    add("t35_2025_total_63", sum(r["total"] for r in t35["sector_rows"]) == 63, val=sum(r["total"] for r in t35["sector_rows"]))
    add("t35_2025_age_totals_63", sum(t35["total_row"]["counts"][:-1]) == 63, row=t35["total_row"])
    add("t35_2025_row_sums_eq_total", all(sum(r["age_counts"].values()) == r["total"] for r in t35["sector_rows"]))
    add("t36_2025_allworkers_printed_2_2", t36["rows"][2]["rates"]["2025"] == 2.2, val=t36["rows"][2]["rates"]["2025"])
    add("t37_2025_total_63", sum(r["total"] for r in t37[:-1]) == 63, val=[r["total"] for r in t37])
    add("t37_2025_row_sums_eq_total", all(sum(r["sectors"].values()) == r["total"] for r in t37[:-1]))
    add("t111_2025_total_11086", t11_25[-1]["total"] == 11086, row=t11_25[-1])
    add("t111_2025_worker_10664", t11_25[-1]["worker"] == 10664)
    add("t111_2025_nonworker_422", t11_25[-1]["non_worker"] == 422)
    add("t111_2025_sector_total_sum_11086", sum(r["total"] for r in t11_25[:-1]) == 11086, val=sum(r["total"] for r in t11_25[:-1]))
    add("t111_2025_worker_nonworker_eq_total", all(r["worker"] + r["non_worker"] == r["total"] for r in t11_25))
    add("t112_2025_total_11086", t12_25[-1]["count"] == 11086, rows=t12_25)
    add("t111_2024_total_10441", t11_24[-1]["total"] == 10441, row=t11_24[-1])
    add("t111_2024_sector_total_sum_10441", sum(r["total"] for r in t11_24[:-1]) == 10441)
    add("t112_2024_total_10441", t12_24[-1]["count"] == 10441)
    add("headline_phrases_all_found", all(x["found"] for x in vp), n=len(vp), missing=[x for x in vp if not x["found"]])
    add("press_as_of_02_01_2026", pr["as_of"] == "02/01/2026", as_of=pr["as_of"])
    add("press_date_monday_5_jan_2026", pr["date_check"])
    add("press_nace_top_sum_58", sum(x["fatalities"] or 0 for x in pr_nace_clean if not x["is_subrow"]) == 58,
        val=sum(x["fatalities"] or 0 for x in pr_nace_clean if not x["is_subrow"]))
    add("press_total_row_58", [x for x in pr["nace"] if x["row_label"] == "TOTAL"][0]["values"][0] == 58)
    add("press_cause_sum_58", sum(x["fatalities"] or 0 for x in pr["cause"] if not str(x["cause"]).lower().startswith("total")) == 58)
    add("press_age_sum_58", sum(x["fatalities"] or 0 for x in pr["age"] if not str(x["age_group"]).lower().startswith("total")) == 58)
    add("press_county_sum_56", sum(x["fatalities"] or 0 for x in pr["county"]) == 56, val=sum(x["fatalities"] or 0 for x in pr["county"]))
    add("press_county_24_rows", len(pr["county"]) == 24, n=len(pr["county"]))
    add("qlf_2024_mean_2757400", round(qlf["annual"]["2024"]["mean"] * 1000) == 2757400, val=qlf["annual"]["2024"]["mean"])
    add("qlf_2024_q4_2776400", round(qlf["annual"]["2024"]["q4"] * 1000) == 2776400, val=qlf["annual"]["2024"]["q4"])
    add("qlf_2025_mean_2817625", round(qlf["annual"]["2025"]["mean"] * 1000) == 2817625, val=qlf["annual"]["2025"]["mean"])
    add("qlf_2024q4_yoy_2_586pct", abs((qlf["annual"]["2024"]["q4"] / qlf["annual"]["2023"]["q4"] - 1) * 100 - 2.586) < 0.01,
        val=round((qlf["annual"]["2024"]["q4"] / qlf["annual"]["2023"]["q4"] - 1) * 100, 3))
    add("t32_merged_9_years", len(merged) == 9, n=len(merged))
    add("t32_2024_2025_7_years", len(t32["2024-2025"]["rows"]) == 7)
    add("t32_internal_checks", len(ich) > 0, n=len(ich), n_fail=sum(1 for x in ich if not x["pass"]))
    add("t32_2022_total_typo_1_264_000_corrected_in_2024_2025",
        [r for r in t32["2023-2024"]["rows"] if r["year"] == "2022"][0]["total_injury_or_illness"] == 1264000 and
        [r for r in t32["2024-2025"]["rows"] if r["year"] == "2022"][0]["total_injury_or_illness"] == 126400,
        old=1264000, new=126400)
    add("eurostat_fatal_2024_29", es["fatal_total"]["2024"].get("NR") == 29, val=es["fatal_total"]["2024"])
    add("eurostat_nonfatal_2024_22029", es["nonfatal_total"]["2024"].get("NR") == 22029, val=es["nonfatal_total"]["2024"])

    # rate rechecks flags (published vs recomputed)
    rate_flags = []
    # CSO table 3.2 internal failures list
    ich_fail = [x for x in ich if not x["pass"]]
    # 2018-2024 CSO 3.2 compare published rates vs recomputed more precisely
    # Table 3.6 2025 discrepancy
    worker_rate_2025 = [r for r in t34_25 if r["sector"] == "Total"][0]["worker_rate_per_100k"]
    total_rate_2025 = [r for r in t34_25 if r["sector"] == "Total"][0]["fatality_rate_per_100k"]
    add("t36_allworkers_2025_matches_table34_total_2_2_not_worker_2_0",
        t36["rows"][2]["rates"]["2025"] == total_rate_2025 and worker_rate_2025 == 2.0,
        table36=2.2, table34_worker_rate=worker_rate_2025, table34_total_rate=total_rate_2025,
        mean_2025=qlf["annual"]["2025"]["mean"], recomputed_worker=round(56 / (qlf["annual"]["2025"]["mean"] * 1000) * 100000, 3),
        recomputed_total=round(63 / (qlf["annual"]["2025"]["mean"] * 1000) * 100000, 3))

    summary = {
        "stage": "round-030 candidate 3 Ireland HSA stage 2",
        "date": "2026-12-31",
        "fatal_2025_total": 63, "fatal_2025_worker": 56, "fatal_2025_nonworker": 7,
        "fatal_2024_total": 36, "fatal_2024_worker": 29, "fatal_2024_nonworker": 7,
        "fatal_2025_headline_rate": 2.2, "fatal_2025_worker_rate": 2.0,
        "fatal_2024_headline_rate": 1.3, "fatal_2024_worker_rate": 1.1,
        "nonfatal_2025": 11086, "nonfatal_2024": 10437, "nonfatal_2023": 10113,
        "fatal_revisions": fatal_series, "nonfatal_revisions": nonfatal_series,
        "cso_internal_failures": ich_fail,
        "cso_internal_failure_count": len(ich_fail),
        "cso_internal_checks_total": len(ich),
        "cso_internal_failure_counts_by_edition": ich_counts,
        "cso_revision_changed_cells": sum(1 for r in rev if r["changed"]),
        "cso_revision_rows": len(rev),
        "table36_2025_allworkers_rate": t36["rows"][2]["rates"]["2025"],
        "table34_2025_worker_rate": worker_rate_2025,
        "table34_2025_total_rate": total_rate_2025,
        "qlf_annual": {str(k): v for k, v in qlf["annual"].items()},
        "denominator_recheck": recheck,
        "press": {"as_of": pr["as_of"], "date_ok": pr["date_check"],
                  "county_sum": sum(x["fatalities"] or 0 for x in pr["county"]),
                  "nace_rows_sum": sum(x["fatalities"] or 0 for x in pr_nace_clean if not x["is_subrow"]),
                  "rate_series": pr["rate_series"]},
        "eurostat": {"fatal_2024": es["fatal_total"]["2024"], "nonfatal_2024": es["nonfatal_total"]["2024"]},
    }
    with io.open(os.path.join(OUT, "stage2_ie_results.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with io.open(os.path.join(OUT, "stage2_ie_check.json"), "w", encoding="utf-8") as f:
        json.dump({"checks": checks, "n": len(checks),
                   "n_pass": sum(1 for c in checks if c["pass"]),
                   "n_fail": sum(1 for c in checks if not c["pass"]),
                   "failures": [c for c in checks if not c["pass"]],
                   "cso_internal_failures": ich_fail,
                   "headline_phrase_checks": vp,
                   "t33_checks_counts": {ed: {"n": len(t33[ed]["checks"]), "fail": [c for c in t33[ed]["checks"] if not c["pass"]]} for ed in t33},
                   "cso_revisions_changed": [r for r in rev if r["changed"]]}, f, ensure_ascii=False, indent=2)
    print("checks", len(checks), "pass", sum(1 for c in checks if c["pass"]), "fail", sum(1 for c in checks if not c["pass"]))
    for c in checks:
        if not c["pass"]:
            print("FAIL:", c.get("check"), json.dumps(c, ensure_ascii=False)[:400])
    print("CSO internal failures:", len(ich_fail))
    for x in ich_fail:
        print("  ", x["year"], x["check"], x.get("published"), x.get("components_sum"), x.get("recomputed_rate"), x.get("diff"))
    print("CSO revisions changed cells:", sum(1 for r in rev if r["changed"]))
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
