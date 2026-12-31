# -*- coding: utf-8 -*-
"""Independent verification for round-030 Ireland stage 2.

Uses raw PDF page text, raw JSON-stat values and output CSV rows directly,
without importing the panel builder. Verifies key headline numbers, footnote
phrases, table totals, press-release table sums and external series values.
"""
import os, re, json, csv, io, sys
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(BASE, "..", "sources"))
TXT = os.path.abspath(os.path.join(BASE, "..", "text"))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"))

checks = []


def add(name, ok, **kw):
    rec = {"check": name, "pass": bool(ok)}
    rec.update(kw)
    checks.append(rec)


def nt(s):
    return re.sub(r"\s+", " ", s).strip()


def text_of(ed):
    return nt(open(os.path.join(TXT, "HSA_annual_review_%s.txt" % ed.replace("-", "_")), encoding="utf-8").read())


def read_csv(name):
    return list(csv.DictReader(open(os.path.join(OUT, name), encoding="utf-8-sig")))


def pdf_page_text(fn, page):
    return nt(pymupdf.open(os.path.join(SRC, fn))[page - 1].get_text("text"))


def main():
    # 1. Headline phrases from raw text
    phrases = {
        "2018-2019": ["47 fatal work-related accidents in 2019", "39 fatal accidents in 2018", "9,335 non-fatal injuries"],
        "2019-2020": ["53 fatal work-related incidents in Ireland in 2020", "7,417 non-fatal incidents"],
        "2020-2021": ["There were 38 work-related fatal incidents in 2021", "8,279 non-fatal incidents",
                       "reported as 53", "brought this to 54"],
        "2021-2022": ["28 work-related fatal incidents in 2022", "Three fatal incidents occurred to non-workers in 2022",
                       "9,070 non-fatal injuries", "reported as 8,279", "brought this to 8,371", "with 38 fatal incidents occurring that year"],
        "2022-2023": ["43 fatal work-related incidents in Ireland in 2023", "figure of 38 fatal accidents recorded in 2022",
                       "10,096 non-fatal injuries", "reported as 9,070", "brought this to 9,092"],
        "2023-2024": ["36 fatal work-related incidents in Ireland in 2024", "figure of 43 fatal accidents recorded in 2023",
                       "10,441 non-fatal incidents", "reported as 10,096", "brought this to 10,113"],
        "2024-2025": ["63 fatal work-related incidents in Ireland in 2025", "figure of 36 fatal incidents recorded in 2024",
                       "11,086 non-fatal injuries", "reported as 10,441", "brought this to 10,437", "re-classification"],
    }
    for ed, ps in phrases.items():
        t = text_of(ed)
        for p in ps:
            add("phrase_%s_%s" % (ed, p[:24]), nt(p) in t, phrase=p)

    # 2. Raw PDF appendix facts
    p35 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 35)
    add("raw_2425_p35_total_sequence", "Total 48 48 39 49 54 38 38 44 36 63 457" in p35)
    p34 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 34)
    for num in ["2,757,400", "37,300", "69,900", "107,200", "104,100", "25.6", "26,700", "12.4", "46,300", "40,100", "29,500"]:
        add("raw_2425_p34_%s" % num, num in p34)
    p36 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 36)
    add("raw_2425_p36_table34_total", "30 25 1 56 2.0 7 63 2.2" in p36, found="Total 30 25 1 56" in p36)
    add("raw_2425_p36_age_counts", "1 3 1 5 15 17 21 63" in p36)
    p37 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 37)
    add("raw_2425_p37_allworkers_last_2_2", "All Workers 1.9 1.5 1.9 1.8 1.4 1.1 1.5 1.1 2.2" in p37)
    p11 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 11)
    add("raw_2425_p11_total_11086", "10,664 96% 422 4% 11,086 100%" in p11)
    p12 = pdf_page_text("HSA_annual_review_2024_2025.pdf", 12)
    add("raw_2425_p12_total_11086", "11,086 100%" in p12)

    p34_2324 = pdf_page_text("HSA_annual_review_2023_2024.pdf", 34)
    add("raw_2324_p34_2022_total_1_264_000", "1,264,000" in p34_2324)
    p35_2324 = pdf_page_text("HSA_annual_review_2023_2024.pdf", 35)
    add("raw_2324_p35_total_2023_43", "Total 56 48 48 39 49 54 38 38 43 36 449" in p35_2324)
    p36_2324 = pdf_page_text("HSA_annual_review_2023_2024.pdf", 36)
    add("raw_2324_p36_total_36", "11 18 0 0 29 1.1 7 36 1.3" in p36_2324)
    p36_2223 = pdf_page_text("HSA_annual_review_2022_2023.pdf", 36)
    add("raw_2223_p36_emp_2016_2017", "2,132,200" in p36_2223 and "2,199,300" in p36_2223)
    p37_2223 = pdf_page_text("HSA_annual_review_2022_2023.pdf", 37)
    add("raw_2223_p37_total_row", "Total 55 56 48 48 39 49 54 38 38 43 468" in p37_2223)

    # 3. Output CSV spot checks
    fr = {r["year"]: r for r in read_csv("ie_fatal_annual_revisions.csv")}
    for y, first, latest, rev in [("2018", "39", "39", "0"), ("2019", "47", "49", "2"), ("2020", "53", "54", "1"),
                                  ("2021", "38", "38", "0"), ("2022", "28", "38", "10"), ("2023", "43", "44", "1"),
                                  ("2024", "36", "36", "0"), ("2025", "58", "63", "5")]:
        add("csv_fatal_rev_%s" % y, fr[y]["first_reported"] == first and fr[y]["latest_reported"] == latest and fr[y]["revision"] == rev)
    nfr = {r["year"]: r for r in read_csv("ie_nonfatal_annual_revisions.csv")}
    for y, first, latest, rev in [("2020", "7417", "8279", "862"), ("2021", "8279", "8371", "92"),
                                  ("2022", "9070", "9092", "22"), ("2023", "10096", "10113", "17"),
                                  ("2024", "10441", "10437", "-4"), ("2025", "11086", "11086", "0")]:
        add("csv_nonfatal_rev_%s" % y, nfr[y]["first_reported"] == first and nfr[y]["latest_reported"] == latest and nfr[y]["revision"] == rev)

    fs = read_csv("ie_fatal_sector_2016_2025.csv")
    top = [r for r in fs if r["is_subrow"] == "False" and r["sector_code"] != "Total"]
    add("csv_fatal_sector_sum_2025", sum(int(r["y2025"]) for r in top) == 63)
    add("csv_fatal_sector_sum_2024", sum(int(r["y2024"]) for r in top) == 36)
    tot = [r for r in fs if r["sector_code"] == "Total"][0]
    add("csv_fatal_total_row", tot["y2025"] == "63" and tot["total_2016_2025"] == "457")
    t34 = read_csv("ie_fatal_2025_by_sector_status.csv")
    t34t = [r for r in t34 if r["sector"] == "Total"][0]
    add("csv_t34_total", t34t["worker_total"] == "56" and t34t["non_worker"] == "7" and t34t["total"] == "63" and float(t34t["worker_rate_per_100k"]) == 2.0 and float(t34t["fatality_rate_per_100k"]) == 2.2)
    nf = read_csv("ie_nonfatal_2025_by_sector.csv")
    nft = [r for r in nf if r["sector_code"] == "Total"][0]
    add("csv_nonfatal_total", nft["worker"] == "10664" and nft["non_worker"] == "422" and nft["total"] == "11086")

    ich = read_csv("ie_cso_table32_internal_checks.csv")
    fails = [r for r in ich if r["pass"] == "False"]
    add("csv_cso_checks_91_13", len(ich) == 91 and len(fails) == 13, n=len(ich), nfail=len(fails))
    revs = read_csv("ie_cso_table32_edition_overlap.csv")
    changed = [r for r in revs if r["changed"] == "True"]
    add("csv_cso_revisions_32", len(revs) == 180 and len(changed) == 32, n=len(revs), nchanged=len(changed))

    pv = read_csv("ie_prelim_vs_final_2025.csv")
    dims = {(r["dimension"], r["category"]): r for r in pv}
    add("csv_prelim_final_nace_5x1", sum(1 for k, r in dims.items() if k[0] == "NACE" and r["diff"] == "1") == 5)
    add("csv_prelim_final_age", dims[("Age", "45-54")]["diff"] == "2" and dims[("Age", "55-64")]["diff"] == "1" and dims[("Age", "65+")]["diff"] == "2")
    add("csv_prelim_final_selfemp", dims[("Employment status", "Self-employed")]["diff"] == "2")

    # 4. QLF47 raw JSON values
    q = json.load(open(os.path.join(SRC, "CSO_QLF47_employment.json"), encoding="utf-8"))
    dims_j = q["dimension"]
    ids = q["id"]
    sizes = q["size"]
    inv = {}
    for d in ids:
        idx = dims_j[d]["category"]["index"]
        inv[d] = {v: k for k, v in idx.items()} if isinstance(idx, dict) else {i: k for i, k in enumerate(idx)}
    strides = []
    st = 1
    for s in reversed(sizes):
        strides.append(st); st *= s
    strides = list(reversed(strides))
    vals = {}
    qitems = q["value"].items() if isinstance(q["value"], dict) else enumerate(q["value"])
    for flat, v in qitems:
        flat = int(flat)
        codes = [inv[ids[i]][(flat // strides[i]) % sizes[i]] for i in range(len(ids))]
        if codes[2] == "-" and codes[3] == "-":
            vals[codes[1]] = v
    mean24 = sum(vals["2024" + str(k)] for k in range(1, 5)) / 4 * 1000
    mean25 = sum(vals["2025" + str(k)] for k in range(1, 5)) / 4 * 1000
    add("raw_qlf_2024_mean", round(mean24) == 2757400, val=mean24)
    add("raw_qlf_2024_q4", round(vals["20244"] * 1000) == 2776400, val=vals["20244"] * 1000)
    add("raw_qlf_2025_mean", round(mean25) == 2817625, val=mean25)

    # 5. Eurostat raw JSON values
    def jstat_total(fn, nace="TOTAL", sex=None):
        j = json.load(open(os.path.join(SRC, fn), encoding="utf-8"))
        dims_j = j["dimension"]; ids = j["id"]; sizes = j["size"]
        inv = {}
        for d in ids:
            idx = dims_j[d]["category"]["index"]
            inv[d] = {v: k for k, v in idx.items()} if isinstance(idx, dict) else {i: k for i, k in enumerate(idx)}
        strides = []; st = 1
        for s in reversed(sizes):
            strides.append(st); st *= s
        strides = list(reversed(strides))
        out = {}
        jitems = j["value"].items() if isinstance(j["value"], dict) else enumerate(j["value"])
        for flat, v in jitems:
            if v is None: continue
            flat = int(flat)
            codes = [inv[ids[i]][(flat // strides[i]) % sizes[i]] for i in range(len(ids))]
            cd = dict(zip(ids, codes))
            if cd.get("nace_r2") == nace and (sex is None or cd.get("sex") == sex):
                out.setdefault(cd["time"], {})[cd["unit"]] = v
        return out
    ef = jstat_total("Eurostat_hsw_n2_02.json")
    en = jstat_total("Eurostat_hsw_n2_01.json", sex="T")
    add("raw_eurostat_fatal_2024", ef["2024"]["NR"] == 29 and ef["2024"]["RT_INC"] == 1.06, val=ef["2024"])
    add("raw_eurostat_fatal_2022", ef["2022"]["NR"] == 25, val=ef["2022"])
    add("raw_eurostat_nonfatal_2024", en["2024"]["NR"] == 22029 and en["2024"]["RT_INC"] == 804.4, val=en["2024"])

    # 6. Press release HTML
    html = open(os.path.join(SRC, "HSA_fatalities_2025_press_release.html"), encoding="utf-8", errors="replace").read()
    add("raw_press_title_date", "sharp rise in work-related fatalities in 2025" in html and "Monday 5th January 2026" in nt(html))
    add("raw_press_as_of", "Provisional figures as of 02/01/2026" in nt(html))
    add("raw_press_total_58", ">TOTAL<" in html)
    cty = read_csv("ie_prelim_2025_county.csv")
    add("csv_press_county_24_sum_56", len(cty) == 24 and sum(int(r["fatalities"]) for r in cty) == 56, n=len(cty), s=sum(int(r["fatalities"]) for r in cty))
    pn = read_csv("ie_prelim_2025_nace.csv")
    add("csv_press_nace_top_sum_58", sum(int(r["fatalities"]) for r in pn if r["is_subrow"] == "False") == 58)
    pa = read_csv("ie_prelim_2025_age.csv")
    add("csv_press_age_sum_58", sum(int(r["fatalities"]) for r in pa if r["age_group"].upper() != "TOTAL") == 58)
    pc = read_csv("ie_prelim_2025_cause.csv")
    add("csv_press_cause_sum_58", sum(int(r["fatalities"]) for r in pc if r["cause"].upper() != "TOTAL") == 58)

    n = len(checks)
    npass = sum(1 for c in checks if c["pass"])
    out = {"stage": "round-030 candidate 3 Ireland stage 2 independent verification",
           "date": "2026-12-31", "n": n, "n_pass": npass, "n_fail": n - npass,
           "failures": [c for c in checks if not c["pass"]], "checks": checks}
    with io.open(os.path.join(OUT, "stage2_ie_verify.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("verify checks", n, "pass", npass, "fail", n - npass)
    for c in checks:
        if not c["pass"]:
            print("FAIL", c)
    return 0 if npass == n else 1


if __name__ == "__main__":
    sys.exit(main())
