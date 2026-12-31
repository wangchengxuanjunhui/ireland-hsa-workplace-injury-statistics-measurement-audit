# -*- coding: utf-8 -*-
"""Build Figure 1 and Figure 2 for the Ireland HSA workplace injury and fatality statistics measurement audit.

Outputs 600 dpi grayscale PNG/TIFF and 1200 dpi line-art PNG/TIFF (LZW TIFF),
figure source CSV files, captions and a source manifest into the stage-3 figures folder.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-爱尔兰HSA工作场所伤亡统计测量审计"
S3 = BASE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
FIG = S3 / "figures"
FIG.mkdir(parents=True, exist_ok=True)

SHORT = {
    "Agriculture, forestry and fishing": "Agriculture, forestry, fishing",
    "Mining and quarrying": "Mining and quarrying",
    "Manufacturing": "Manufacturing",
    "Electricity; gas, steam and air conditioning supply": "Electricity, gas, steam",
    "Water supply, sewerage, waste management and remediation activities": "Water supply, waste management",
    "Construction": "Construction",
    "Wholesale and retail trade; repair of motor vehicles and motorcycles": "Wholesale and retail trade",
    "Transportation and storage": "Transportation and storage",
    "Accommodation and food service activities": "Accommodation and food service",
    "Information and communication": "Information and communication",
    "Financial and insurance activities": "Financial and insurance",
    "Real estate activities": "Real estate",
    "Professional, scientific and technical activities": "Professional, scientific",
    "Administrative and support service activities": "Administrative and support",
    "Public administration and defence; compulsory social security": "Public administration, defence",
    "Education": "Education",
    "Human health and social work activities": "Human health and social work",
    "Arts, entertainment and recreation": "Arts, entertainment and recreation",
    "Other service activities": "Other services",
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_gray(fig, stem, dpi, is_line):
    raw = FIG / f"_{stem}_{dpi}dpi_raw.png"
    fig.savefig(raw, dpi=dpi, facecolor="white", edgecolor="none")
    img = Image.open(raw).convert("L")
    png = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.png"
    tif = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.tif"
    img.save(png, format="PNG", dpi=(dpi, dpi))
    img.save(tif, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    raw.unlink()
    a = Image.open(png)
    b = Image.open(tif)
    assert a.mode == "L" and b.mode == "L", (a.mode, b.mode)
    assert a.size == b.size, (a.size, b.size)
    assert list(a.getdata()) == list(b.getdata()), "PNG/TIFF pixel mismatch"
    return {
        "png": png.name, "tif": tif.name, "pixels": list(a.size), "dpi": dpi,
        "mode": a.mode, "png_bytes": png.stat().st_size, "tif_bytes": tif.stat().st_size,
        "png_sha256": sha256(png), "tif_sha256": sha256(tif),
    }


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 7.5,
    "axes.titlesize": 8,
    "axes.labelsize": 7.5,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.5,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.4,
    "lines.markersize": 4.5,
    "savefig.facecolor": "white",
})

# ---------------- data ----------------
sector = read_csv(S2 / "ie_fatal_sector_2016_2025.csv")
rev = read_csv(S2 / "ie_fatal_annual_revisions.csv")
status25 = read_csv(S2 / "ie_fatal_2025_by_sector_status.csv")
status24 = read_csv(S2 / "ie_fatal_2024_by_sector_status.csv")
prelim = read_csv(S2 / "ie_prelim_2025_rate_series.csv")

total_row = [r for r in sector if r["sector_code"] == "Total"][0]
sec_rows = [r for r in sector if r["sector_code"] != "Total" and r["is_subrow"] == "False"]
assert len(sec_rows) == 19, len(sec_rows)

years = list(range(2016, 2026))
fatal_total = [int(total_row[f"y{y}"]) for y in years]
assert fatal_total == [48, 48, 39, 49, 54, 38, 38, 44, 36, 63], fatal_total
assert sum(fatal_total) == int(total_row["total_2016_2025"]) == 457

s25_total = [r for r in status25 if r["sector"] == "Total"][0]
s24_total = [r for r in status24 if r["sector"] == "Total"][0]
assert int(s25_total["total"]) == 63 and int(s25_total["worker_total"]) == 56 and int(s25_total["non_worker"]) == 7
assert int(s24_total["total"]) == 36 and int(s24_total["worker_total"]) == 29 and int(s24_total["non_worker"]) == 7

prelim_rows = [r for r in read_csv(S2 / "ie_prelim_2025_nace.csv") if r["is_subrow"] == "False"]
prelim_2025_total = sum(int(r["fatalities"]) for r in prelim_rows)
assert len(prelim_rows) == 12
assert prelim_2025_total == 58, prelim_2025_total
assert [int(r["rate_per_100k"]) if float(r["rate_per_100k"]).is_integer() else float(r["rate_per_100k"])
        for r in prelim if r["year"] == "2025"][0] == 2.1

rev_by_year = {int(r["year"]): r for r in rev}
rev_years = list(range(2018, 2026))
first_vals = [int(rev_by_year[y]["first_reported"]) for y in rev_years]
latest_vals = [int(rev_by_year[y]["latest_reported"]) for y in rev_years]
revision_vals = [int(rev_by_year[y]["revision"]) for y in rev_years]
revision_pcts = [float(rev_by_year[y]["revision_pct"]) for y in rev_years]
assert first_vals == [39, 47, 53, 38, 28, 43, 36, 58], first_vals
assert latest_vals == [39, 49, 54, 38, 38, 44, 36, 63], latest_vals
assert revision_vals == [0, 2, 1, 0, 10, 1, 0, 5], revision_vals

# Figure 2 source data
sec25 = sorted([(SHORT[r["sector_label"]], int(r["y2025"])) for r in sec_rows], key=lambda x: (-x[1], x[0]))
assert sum(v for _, v in sec25) == 63
assert sec25[0] == ("Agriculture, forestry, fishing", 27)
assert sec25[1] == ("Construction", 11)
share = {name: round(v / 63 * 100, 2) for name, v in sec25}

# Three non-fatal sources for 2024: HSA reported (2024-2025 edition revised value),
# CSO LFS 4+ days (Table 3.2 2024), Eurostat ESAW (hsw_n2_01 2024).
cso = [r for r in read_csv(S2 / "ie_cso_table32_2016_2024.csv") if r["year"] == "2024"][0]
euro_nf = [r for r in read_csv(S2 / "ie_eurostat_nonfatal_2010_2024.csv") if r["year"] == "2024"][0]
nonfatal_2024_hsa = 10437
nonfatal_2024_lfs = int(cso["injury_4plus"])
nonfatal_2024_esaw = int(euro_nf["nonfatal_nr"])
assert nonfatal_2024_lfs == 18100, nonfatal_2024_lfs
assert nonfatal_2024_esaw == 22029, nonfatal_2024_esaw
employment_2024 = int(cso["employment"])
assert employment_2024 == 2757400
rate_hsa = round(nonfatal_2024_hsa / employment_2024 * 1000, 2)
rate_lfs = float(cso["injury_4plus_rate"])
rate_esaw = round(float(euro_nf["nonfatal_rate_per_100k"]) / 100, 2)
assert rate_lfs == 6.6, rate_lfs
assert round(rate_esaw, 2) == 8.04, rate_esaw
assert round(nonfatal_2024_esaw / nonfatal_2024_hsa, 2) == 2.11
assert round(nonfatal_2024_lfs / nonfatal_2024_hsa, 2) == 1.73
assert round(nonfatal_2024_esaw / nonfatal_2024_lfs, 2) == 1.22

# Figure 1 source
f1_rows = []
for y, v in zip(years, fatal_total):
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, total (latest edition)",
                    "year": y, "value": v, "note": "2024-2025 edition Table 3.3"})
f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, workers",
                "year": 2024, "value": int(s24_total["worker_total"]), "note": "2024-2025 edition Table 3.4"})
f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, workers",
                "year": 2025, "value": int(s25_total["worker_total"]), "note": "2024-2025 edition Table 3.4"})
f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, non-workers",
                "year": 2024, "value": int(s24_total["non_worker"]), "note": "2024-2025 edition Table 3.4"})
f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, non-workers",
                "year": 2025, "value": int(s25_total["non_worker"]), "note": "2024-2025 edition Table 3.4"})
f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Fatal deaths, 2025 preliminary",
                "year": 2025, "value": 58, "note": "press release 2026-01-05, as of 02/01/2026"})
for y, a, b, d, p in zip(rev_years, first_vals, latest_vals, revision_vals, revision_pcts):
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "First reported",
                    "year": y, "value": a, "note": rev_by_year[y]["first_edition"]})
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "Latest reported",
                    "year": y, "value": b, "note": "latest reviewed edition"})
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "Revision (latest minus first)",
                    "year": y, "value": d, "note": f"{p:.2f}%"})
with open(FIG / "Figure1_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "year", "value", "note"])
    w.writeheader()
    w.writerows(f1_rows)

# Figure 2 source
f2_rows = []
for name, v in sec25:
    f2_rows.append({"figure": "Figure2", "panel": "A", "series": "Fatal deaths by NACE section 2025",
                    "category": name, "value": v, "share_pct": f"{share[name]:.2f}",
                    "rate_per_1000": "", "ratio_to_hsa": "",
                    "note": "2024-2025 edition Table 3.3"})
for label, v, rate, ratio in (
    ("HSA reported injuries", nonfatal_2024_hsa, rate_hsa, 1.00),
    ("CSO LFS 4+ days", nonfatal_2024_lfs, rate_lfs, round(nonfatal_2024_lfs / nonfatal_2024_hsa, 2)),
    ("Eurostat ESAW", nonfatal_2024_esaw, rate_esaw, round(nonfatal_2024_esaw / nonfatal_2024_hsa, 2)),
):
    f2_rows.append({"figure": "Figure2", "panel": "B", "series": "Non-fatal injuries 2024",
                    "category": label, "value": v, "share_pct": "",
                    "rate_per_1000": f"{rate:.2f}", "ratio_to_hsa": f"{ratio:.2f}",
                    "note": "HSA 2024-2025 edition Table 1.1; CSO Table 3.2; Eurostat hsw_n2_01"})
with open(FIG / "Figure2_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "category", "value",
                                       "share_pct", "rate_per_1000", "ratio_to_hsa", "note"])
    w.writeheader()
    w.writerows(f2_rows)

# ---------------- Figure 1 ----------------
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(6.2, 5.4), gridspec_kw={"height_ratios": [1.15, 1.0], "hspace": 0.52}
)

# Panel A: fatal totals 2016-2025 with worker/non-worker split for 2024 and 2025,
# and the 2025 preliminary value from the 2026-01-05 press release.
x = list(years)
for i, (y, v) in enumerate(zip(years, fatal_total)):
    if y == 2024:
        ax1.bar(y, 29, width=0.68, color="0.35", edgecolor="black", linewidth=0.6)
        ax1.bar(y, 7, width=0.68, bottom=29, color="0.80", edgecolor="black", linewidth=0.6, hatch="//")
        ax1.text(y, 29 / 2, "29", ha="center", va="center", fontsize=6.2, color="white")
        ax1.text(y, 29 + 7 / 2, "7", ha="center", va="center", fontsize=6.2)
        ax1.text(y, 36 + 1.6, "36", ha="center", va="bottom", fontsize=6.6)
    elif y == 2025:
        ax1.bar(y, 56, width=0.68, color="0.35", edgecolor="black", linewidth=0.6)
        ax1.bar(y, 7, width=0.68, bottom=56, color="0.80", edgecolor="black", linewidth=0.6, hatch="//")
        ax1.text(y, 56 / 2, "56", ha="center", va="center", fontsize=6.2, color="white")
        ax1.text(y, 56 + 7 / 2, "7", ha="center", va="center", fontsize=6.2)
        ax1.text(y, 63 + 1.6, "63", ha="center", va="bottom", fontsize=6.6, fontweight="bold")
    else:
        ax1.bar(y, v, width=0.68, color="0.62", edgecolor="black", linewidth=0.6)
        ax1.text(y, v + 1.6, f"{v}", ha="center", va="bottom", fontsize=6.4)

ax1.plot([2024.68, 2025.32], [58, 58], color="black", linewidth=1.0, linestyle=(0, (2, 1.4)), zorder=6)
ax1.scatter([2025], [58], marker="D", s=16, facecolors="white", edgecolors="black", linewidths=0.8, zorder=7)
ax1.annotate("2025 preliminary: 58", xy=(2025, 58), xytext=(2023.0, 73),
             fontsize=6.4, ha="left",
             arrowprops=dict(arrowstyle="->", linewidth=0.7, color="black"))
ax1.set_xlim(2015.3, 2025.9)
ax1.set_ylim(0, 78)
ax1.set_xticks(years)
ax1.set_xlabel("Year")
ax1.set_ylabel("Fatalities (n)")
ax1.grid(axis="y", color="0.88", linewidth=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.set_title("Fatal workplace deaths, 2016-2025", fontsize=8)
ax1.legend(handles=[
    Patch(facecolor="0.62", edgecolor="black", linewidth=0.6, label="Total deaths (worker/non-worker split not published)"),
    Patch(facecolor="0.35", edgecolor="black", linewidth=0.6, label="Workers (2024, 2025)"),
    Patch(facecolor="0.80", edgecolor="black", linewidth=0.6, hatch="//", label="Non-workers (2024, 2025)"),
    Line2D([0], [0], marker="_", color="black", linestyle="none", markersize=10, label="2025 preliminary (press release)"),
], loc="upper left", frameon=False, fontsize=5.6, handlelength=1.6, borderaxespad=0.3)

# Panel B: cross-edition fatal revisions (first reported vs latest)
for y, a, b in zip(rev_years, first_vals, latest_vals):
    ax2.plot([y, y], [a, b], color="0.55", linewidth=1.0, zorder=1)
ax2.scatter(rev_years, first_vals, marker="o", facecolors="white", edgecolors="black",
            linewidths=0.9, s=34, zorder=3, label="First reported")
ax2.scatter(rev_years, latest_vals, marker="o", facecolors="black", edgecolors="black",
            linewidths=0.9, s=16, zorder=4, label="Latest reported")
for y, a, b, d, p in zip(rev_years, first_vals, latest_vals, revision_vals, revision_pcts):
    if d > 0:
        if y == 2025:
            ax2.annotate(f"+{d}\n({p:.2f}%)", xy=(y - 0.10, (a + b) / 2), xytext=(0, 0),
                         textcoords="offset points", ha="right", va="center", fontsize=5.9)
        else:
            ax2.annotate(f"+{d}\n({p:.2f}%)", xy=(y + 0.10, (a + b) / 2), xytext=(0, 0),
                         textcoords="offset points", ha="left", va="center", fontsize=5.9)
ax2.set_xticks(rev_years)
ax2.set_xlim(2017.4, 2025.6)
ax2.set_ylim(24, 68)
ax2.set_xlabel("Year")
ax2.set_ylabel("Fatal deaths (n)")
ax2.grid(axis="y", color="0.88", linewidth=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.set_title("Cross-edition fatal revisions: first reported vs latest", fontsize=8)
ax2.legend(loc="upper left", frameon=False, fontsize=6.0, handletextpad=0.4)
ax2.text(2017.5, 25.0, "2016 and 2017 had no earlier first report in the reviewed editions",
         fontsize=5.5, color="0.35")

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.12, 1.07, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.105, right=0.975, top=0.945, bottom=0.095)
fig1_meta = {
    "600_gray": save_gray(fig, "Figure1", 600, False),
    "1200_line": save_gray(fig, "Figure1", 1200, True),
}
plt.close(fig)

# ---------------- Figure 2 ----------------
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(6.8, 6.6), gridspec_kw={"height_ratios": [2.35, 0.9], "hspace": 0.42}
)

names1 = [n for n, _ in sec25][::-1]
vals1 = [v for _, v in sec25][::-1]
ax1.barh(names1, vals1, color="0.65", edgecolor="black", linewidth=0.5, height=0.72)
for yy, (name, val) in enumerate(zip(names1, vals1)):
    ax1.text(val + 0.4, yy, f"{val} ({share[name]:.1f}%)", va="center", fontsize=5.8)
ax1.set_xlim(0, 33)
ax1.set_xlabel("Fatal deaths in 2025 (n, share of 63)")
ax1.set_yticks(range(len(names1)))
ax1.set_yticklabels(names1, fontsize=5.8)
ax1.tick_params(axis="y", length=2)
ax1.grid(axis="x", color="0.88", linewidth=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.set_title("Fatal workplace deaths by NACE section, 2025 (n = 63)", fontsize=8)

# Panel B: three non-fatal sources for 2024 (counts and rate per 1,000)
labels2 = ["HSA reported injuries", "CSO LFS 4+ days", "Eurostat ESAW"]
vals2 = [nonfatal_2024_hsa, nonfatal_2024_lfs, nonfatal_2024_esaw]
rates2 = [rate_hsa, rate_lfs, rate_esaw]
ratios2 = [1.00, round(nonfatal_2024_lfs / nonfatal_2024_hsa, 2),
           round(nonfatal_2024_esaw / nonfatal_2024_hsa, 2)]
bars = ax2.barh(labels2[::-1], vals2[::-1], color=["0.82", "0.62", "0.40"], edgecolor="black",
                linewidth=0.5, height=0.55)
for yy, (v, r, q) in enumerate(zip(vals2[::-1], rates2[::-1], ratios2[::-1])):
    ax2.text(v + 250, yy, f"{v:,}  ({r:.2f} per 1,000; {q:.2f}x HSA)", va="center", fontsize=5.9)
ax2.set_xlim(0, 34000)
ax2.set_xlabel("Non-fatal injuries reported for 2024 (n)")
ax2.tick_params(axis="y", labelsize=6.2)
ax2.tick_params(axis="x", labelsize=6.2)
ax2.grid(axis="x", color="0.88", linewidth=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.set_title("Three non-fatal count sources, 2024", fontsize=8)

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.135, 1.055, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.245, right=0.98, top=0.955, bottom=0.075)
fig2_meta = {
    "600_gray": save_gray(fig, "Figure2", 600, False),
    "1200_line": save_gray(fig, "Figure2", 1200, True),
}
plt.close(fig)

captions = """# Figure captions

Figure 1. Fatal workplace deaths and cross-edition revisions in Ireland, 2016-2025. Panel A shows total fatal deaths by year from the 2024-2025 HSA annual review (Table 3.3). Bars for 2024 and 2025 are stacked into workers and non-workers using Table 3.4; the latest worker/non-worker split is not published for 2016-2023 in the reviewed editions, although the 2022 first report published 25 workers and 3 non-workers and the 2023-2024 edition reported 39 workers among 43 deaths. The horizontal tick at 2025 marks the preliminary total of 58 reported in the HSA press release of 5 January 2026 (provisional figures as of 02/01/2026). Panel B shows, for 2018-2025, the value first reported in an annual review or press release (open circles) and the latest value in the 2024-2025 review (filled circles); years with a revision show the absolute change and percentage of the first-reported value. Data are from HSA (2019, 2020, 2021, 2022, 2024, 2025, 2026a, 2026b).

Figure 2. NACE section distribution of fatal deaths in 2025 and three non-fatal count sources for 2024. Panel A shows fatal deaths by NACE section in 2025 from Table 3.3 of the 2024-2025 HSA annual review (n = 63), with share of the 63 total in parentheses. Panel B shows three 2024 non-fatal counts from different reporting systems: HSA employer-reported injuries (10,437, 2024-2025 review Table 1.1), CSO Labour Force Survey self-reported injuries with 4 or more days absence (18,100, Table 3.2), and Eurostat ESAW non-fatal accidents (22,029, hsw_n2_01); labels give counts, rate per 1,000 in employment (HSA rate calculated using the 2024 annual-mean employment of 2,757,400; CSO and ESAW rates as published) and the ratio to the HSA count. The ESAW rate of 8.04 per 1,000 implies a denominator of about 2.74 million (22,029/8.044 per 1,000), so the three rates use mixed bases. Data are from HSA (2026a), CSO (2026) and Eurostat (2026).
"""
(FIG / "figure_captions.md").write_text(captions, encoding="utf-8")

sources = {
    "generated_at": "2026-12-31",
    "script": str(Path(__file__).resolve().relative_to(BASE)),
    "script_sha256": sha256(Path(__file__)),
    "input_panels": {
        n: {"bytes": (S2 / n).stat().st_size, "sha256": sha256(S2 / n)}
        for n in [
            "ie_fatal_sector_2016_2025.csv",
            "ie_fatal_2025_by_sector_status.csv",
            "ie_fatal_2024_by_sector_status.csv",
            "ie_fatal_annual_revisions.csv",
            "ie_prelim_2025_rate_series.csv",
            "ie_prelim_2025_nace.csv",
            "ie_cso_table32_2016_2024.csv",
            "ie_eurostat_nonfatal_2010_2024.csv",
        ]
    },
    "source_csv": {
        n: {"rows": (FIG / n).read_text(encoding="utf-8").count("\n"),
            "bytes": (FIG / n).stat().st_size, "sha256": sha256(FIG / n)}
        for n in ["Figure1_source.csv", "Figure2_source.csv"]
    },
    "captions": {"bytes": (FIG / "figure_captions.md").stat().st_size,
                 "sha256": sha256(FIG / "figure_captions.md")},
    "Figure1": fig1_meta,
    "Figure2": fig2_meta,
}
(FIG / "figure_sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for figname, meta in (("Figure1", fig1_meta), ("Figure2", fig2_meta)):
    for key, m in meta.items():
        print(figname, key, m["pixels"], m["mode"], m["png_bytes"], m["tif_bytes"])
print("captions bytes", sources["captions"]["bytes"])
print("done")
