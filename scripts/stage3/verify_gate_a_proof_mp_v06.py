# -*- coding: utf-8 -*-
"""Independent verification of the Ireland MP v0.6 Gate A proof DOCX/PDF."""
import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf
from docx import Document

sys.stdout.reconfigure(encoding="utf-8")
STAGE3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
SRC = STAGE3 / "Manuscript_draft_v0.6_MP.md"
DOCX = STAGE3 / "GateA_proof_Manuscript_draft_v0.6_MP.docx"
PDF = STAGE3 / "GateA_proof_Manuscript_draft_v0.6_MP.pdf"
OUT = Path(__file__).resolve().parent / "verify_gate_a_proof_mp_v06_result.json"

checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": str(detail)[:300]})


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# 1. source frozen
chk("source sha unchanged", sha(SRC) == "a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79", sha(SRC))

# 2. markdown tables -> docx tables cell-by-cell
md_lines = SRC.read_text(encoding="utf-8").splitlines()
md_tables = []
i = 0
while i < len(md_lines):
    line = md_lines[i].strip()
    if line.startswith("|") and i + 1 < len(md_lines) and re.match(r"^\|[\s:\-|]+\|$", md_lines[i + 1].strip()):
        rows = []
        j = i
        while j < len(md_lines) and md_lines[j].strip().startswith("|"):
            cells = [c.strip() for c in md_lines[j].strip().strip("|").split("|")]
            if j != i + 1:
                rows.append([c.replace("**", "").strip() for c in cells])
            j += 1
        md_tables.append(rows)
        i = j
    else:
        i += 1

doc = Document(str(DOCX))
chk("markdown table count == 6", len(md_tables) == 6, len(md_tables))
chk("docx table count == 6", len(doc.tables) == 6, len(doc.tables))
cell_mismatch = 0
total_cells = 0
for ti, (mt, dt) in enumerate(zip(md_tables, doc.tables), 1):
    dr = [[c.text.strip() for c in row.cells] for row in dt.rows]
    if len(mr := mt) != len(dr):
        chk(f"table {ti} row count", False, f"md={len(mr)} docx={len(dr)}")
        continue
    for r, (mrow, drow) in enumerate(zip(mt, dr), 1):
        if len(mrow) != len(drow):
            chk(f"table {ti} row {r} col count", False, f"md={len(mrow)} docx={len(drow)}")
            continue
        for c, (mcell, dcell) in enumerate(zip(mrow, drow), 1):
            total_cells += 1
            if re.sub(r"\s+", " ", mcell).strip() != re.sub(r"\s+", " ", dcell).strip():
                cell_mismatch += 1
                if cell_mismatch <= 5:
                    chk(f"table {ti} cell {r},{c}", False, f"md={mcell!r} docx={dcell!r}")
chk("table cells all match", cell_mismatch == 0, f"{total_cells} cells, {cell_mismatch} mismatches")

# 3. figures embedded match source PNG bytes
src_pngs = {
    sha(STAGE3 / "figures" / "Figure1_600dpi_gray.png"),
    sha(STAGE3 / "figures" / "Figure2_600dpi_gray.png"),
}
blobs = []
for rel in doc.part.rels.values():
    if "image" in rel.reltype:
        blobs.append(hashlib.sha256(rel.target_part.blob).hexdigest())
chk("docx embedded images == 2", len(blobs) == 2, len(blobs))
chk("embedded image hashes == source PNGs", set(blobs) == src_pngs, blobs)

# 4. footer Page X of 29 on every page; 29 pages; PDF text checks
pdf = pymupdf.open(str(PDF))
chk("pdf pages == 29", len(pdf) == 29, len(pdf))
footers_ok = 0
img_pages = []
full = []
for idx, pg in enumerate(pdf, 1):
    txt = pg.get_text()
    full.append(txt)
    if f"Page {idx} of 29" in " ".join(txt.split()):
        footers_ok += 1
    if pg.get_images():
        img_pages.append(idx)
chk("footer Page X of 29 on all 29 pages", footers_ok == 29, footers_ok)
chk("figure image pages are 28 and 29", img_pages == [28, 29], img_pages)
all_text = "\n".join(full)
for bad in [('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn'), "ORCID", "0009-0002", ('Wei' 'hua'), ('Chen' 'gxuan Wang')]:
    chk(f"no identity string {bad}", bad not in all_text, all_text.count(bad))
for need in ["Table 1", "Table 2", "Table 3", "Table 4", "Table 5", "Table 6",
             "Figure 1", "Figure 2", "REFERENCES", "DECLARATION OF GENERATIVE AI USE",
             "DATA AVAILABILITY STATEMENT", "STROBE"]:
    chk(f"present {need}", need in all_text)
chk("no markdown residue **", "**" not in all_text)
chk("page 1 title has no leading # markdown", not all_text.lstrip().startswith("# ") and "# Measuring" not in all_text)
chk("no markdown residue heading", "\n## " not in all_text and "### " not in all_text)
chk("no TODO/PLACEHOLDER", all(s not in all_text for s in ["TODO", "PLACEHOLDER", "TBD"]))
pdf.close()

# 5. line numbering configured
xml = doc.element.xml
chk("line numbering configured", "lnNumType" in xml)
chk("docx tables == 6 (xml recheck)", len(doc.tables) == 6)

failed = [c for c in checks if not c["pass"]]
result = {
    "verdict": "PASS" if not failed else "FAIL",
    "checks_total": len(checks),
    "checks_failed": len(failed),
    "failed": failed,
    "table_cells_checked": total_cells,
    "source_sha256": sha(SRC),
    "docx_sha256": sha(DOCX),
    "pdf_sha256": sha(PDF),
}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
print("FAILED_NAMES:", [c["name"] for c in failed])
