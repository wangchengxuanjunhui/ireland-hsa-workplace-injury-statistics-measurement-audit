# -*- coding: utf-8 -*-
"""Build the Medycyna Pracy stage-6 submission package for the Ireland HSA
workplace injury statistics measurement audit, manuscript v0.6.

Inputs are frozen (SHA-256 verified before and after). Output:
  论文流水线/阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计/投稿包_MedycynaPracy_v0.6/
    Main_Manuscript_MedycynaPracy_v0.6_blinded.docx/.pdf
    Title_Page_MedycynaPracy_v0.6.docx/.pdf
    Highlights_MedycynaPracy_v0.6.docx/.pdf
    Cover_Letter_MedycynaPracy_v0.6.docx/.pdf
    STROBE_Checklist_en_v6.docx/.pdf
    Supplementary_Tables_S1_S7.docx/.pdf
    Figures/Figure1_600dpi_gray.tif, Figure2_600dpi_gray.tif, figure_captions.md
    UPLOAD_MANIFEST.json
and a verification JSON under _src/round030_ireland/stage3/.
"""
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import pymupdf
import win32com.client as win32
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
PIPE = ROOT / "论文流水线"
HERE = Path(__file__).resolve().parent
STAGE3 = PIPE / "阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
PKG = STAGE3 / "投稿包_MedycynaPracy_v0.6"
FIGDIR = PKG / "Figures"
PANDOC = r"C:\Users\ThinkBook\Tools\pandoc\pandoc.exe"
FONT = "Times New Roman"
BODY_PT = 12.0
LINE = 1.5

FROZEN = {
    "Manuscript_draft_v0.6_MP.md": "a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79",
    "Title_Page_MedycynaPracy_v0.6_IE.md": "0834de0f0fba0a5a6c2fe97d2f9fca321ba9ff286b36f4d0000c354a8d7b137f",
    "Highlights_MedycynaPracy_v0.6_IE.md": "84651addcb642b2b5f2d68c236e033af9117078df37479c7a90ffdbeebf5ea39",
    "Cover_Letter_MedycynaPracy_v0.6_IE.md": "3714710e96e1b5f2647f729ba824df4353c198979e93d0969527109df718cc11",
    "STROBE_checklist_en_v6_MP.md": "c070caa5c08c39b839e93702171e8c028942dd871bae6759327dc6d45df5e6ff",
    "Supplementary_Tables_S1_S7_IE.md": "111cc6ceb5ae143c995c9d6e0464dc160b8ee16166e47c8e7ad312c7aff55fa1",
    "figures/Figure1_600dpi_gray.tif": None,
    "figures/Figure2_600dpi_gray.tif": None,
    "figures/figure_captions.md": None,
}
WATCH_V05 = [
    "Manuscript_draft_v0.5_MP.md",
    "Title_Page_MedycynaPracy_v0.5_IE.md",
    "STROBE_checklist_en_v5_MP.md",
]
WATCH_V03 = [
    "Manuscript_draft_v0.3_MP.md",
    "Title_Page_MedycynaPracy_v0.3_IE.md",
    "Cover_Letter_MedycynaPracy_v0.3_IE.md",
    "STROBE_checklist_en_v3_MP.md",
]

ANON_TERMS = [('Chen' 'gxuan'), ('cumt.' 'edu.cn'), ('China Univers' 'ity of Mining'), "ORCID",
              ('wangchen' 'gxuanjunhui'), ('Xuz' 'hou')]
BLINDED_DOCS = ["Main_Manuscript_MedycynaPracy_v0.6_blinded.docx",
                "STROBE_Checklist_en_v6.docx",
                "Supplementary_Tables_S1_S7.docx",
                "Highlights_MedycynaPracy_v0.6.docx"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def set_run_font(run, size=BODY_PT, bold=None, italic=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(key), FONT)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Page ")
    set_run_font(r, 9)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)
    r2 = p.add_run(" of ")
    set_run_font(r2, 9)
    fld2 = OxmlElement("w:fldSimple")
    fld2.set(qn("w:instr"), "NUMPAGES")
    p._p.append(fld2)


def add_inline(par, text, size=BODY_PT, base_bold=False):
    pos = 0
    for m in re.finditer(r"\*\*([^*]+)\*\*", text):
        if m.start() > pos:
            r = par.add_run(text[pos:m.start()])
            set_run_font(r, size=size, bold=base_bold)
        r = par.add_run(m.group(1))
        set_run_font(r, size=size, bold=True)
        pos = m.end()
    if pos < len(text):
        r = par.add_run(text[pos:])
        set_run_font(r, size=size, bold=base_bold)


def build_simple_docx(md_path: Path, out_docx: Path, title_font=14, body_font=BODY_PT, line=LINE):
    """Deterministic md -> docx for title page / highlights / cover letter."""
    lines = md_path.read_text(encoding="utf-8-sig").splitlines()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, attr, Cm(2.54))
    add_page_number_footer(sec)
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(body_font)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    for raw in lines:
        line_txt = raw.strip()
        if not line_txt:
            continue
        if line_txt.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(10)
            add_inline(p, line_txt[2:].strip(), size=title_font, base_bold=True)
            continue
        if line_txt.startswith("## ") or line_txt.startswith("### "):
            lvl = 2 if line_txt.startswith("## ") else 3
            txt = line_txt[lvl + 1:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, txt, size=body_font, base_bold=True)
            continue
        if line_txt.startswith("- "):
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = line
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.left_indent = Cm(0.6)
            add_inline(p, "\u2022 " + line_txt[2:].strip(), size=body_font)
            continue
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = line
        p.paragraph_format.space_after = Pt(6)
        add_inline(p, line_txt, size=body_font)
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    doc.save(str(out_docx))
    return doc


def pandoc_to_docx(md_path: Path, out_docx: Path, landscape=False, table_pt=8.0):
    subprocess.run([PANDOC, str(md_path), "-o", str(out_docx)], check=True, capture_output=True, text=True, timeout=180)
    doc = Document(str(out_docx))
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(BODY_PT)
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(key), FONT)
    for sec in doc.sections:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
            setattr(sec, attr, Cm(2.0 if landscape else 2.54))
        if landscape:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        add_page_number_footer(sec)
    for p in doc.paragraphs:
        p.paragraph_format.line_spacing = LINE
        for r in p.runs:
            r.font.name = FONT
            if r.font.size is None:
                r.font.size = Pt(BODY_PT)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing = 1.0
                    for r in p.runs:
                        r.font.name = FONT
                        r.font.size = Pt(table_pt)
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    doc.save(str(out_docx))


def docx_to_pdf(docx_path: Path, pdf_path: Path):
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        d = word.Documents.Open(str(docx_path), ReadOnly=True, AddToRecentFiles=False)
        d.ExportAsFixedFormat(str(pdf_path), 17)
        pages = int(d.ComputeStatistics(2))
        words = int(d.ComputeStatistics(0))
        d.Close(False)
    finally:
        word.Quit()
    return {"pages": pages, "words": words}


def docx_text(path: Path) -> str:
    parts = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if re.match(r"word/(document|header\d*|footer\d*)\.xml$", name):
                xml = z.read(name).decode("utf-8", "ignore")
                xml = xml.replace("</w:p>", "\n")
                parts.append(re.sub(r"<[^>]+>", " ", xml))
    return "\n".join(parts)


def main():
    frozen_meta = {}
    for rel, expected in FROZEN.items():
        p = STAGE3 / rel
        if not p.exists():
            raise FileNotFoundError(p)
        h = sha256(p)
        if expected and h != expected:
            raise ValueError(f"frozen sha mismatch {rel}: {h}")
        frozen_meta[rel] = {"bytes": p.stat().st_size, "sha256": h}
    before = {rel: sha256(STAGE3 / rel) for rel in FROZEN}
    watch_before = {rel: sha256(STAGE3 / rel) for rel in WATCH_V03 if (STAGE3 / rel).exists()}
    watch_v05_before = {rel: sha256(STAGE3 / rel) for rel in WATCH_V05 if (STAGE3 / rel).exists()}

    if PKG.exists():
        shutil.rmtree(PKG)
    FIGDIR.mkdir(parents=True)

    # 2. main manuscript: reuse Gate A proof layout module without line numbers, 1.5 spacing
    spec = importlib.util.spec_from_file_location("gap_mp", HERE / "build_gate_a_proof_ie_v03_mp.py")
    gap = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gap)
    out_docx = PKG / "Main_Manuscript_MedycynaPracy_v0.6_blinded.docx"
    out_pdf = PKG / "Main_Manuscript_MedycynaPracy_v0.6_blinded.pdf"
    gap.SRC = STAGE3 / "Manuscript_draft_v0.6_MP.md"
    gap.SRC_SHA_EXPECTED = FROZEN["Manuscript_draft_v0.6_MP.md"]
    gap.OUT_DOCX = out_docx
    gap.OUT_PDF = out_pdf
    gap.META_JSON = HERE / "submission_pkg_mp_v06_build_meta.json"
    gap.add_line_numbers = lambda section: None
    gap.LINE_BODY = LINE
    _orig_paragraph = gap.paragraph

    def _paragraph_15(*args, **kwargs):
        kwargs.setdefault("line", LINE)
        return _orig_paragraph(*args, **kwargs)

    gap.paragraph = _paragraph_15
    build_info = gap.build()
    pdf_info = gap.convert_to_pdf()
    doc = Document(str(out_docx))
    doc.core_properties.title = ("Measuring Ireland's official workplace injury and fatality statistics: "
                                 "a cross-edition consistency and denominator audit of the 2016-2025 HSA annual reviews")
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.comments = ""
    doc.core_properties.keywords = ""
    doc.core_properties.subject = ""
    doc.save(str(out_docx))
    # re-export PDF after core property cleanup
    pdf_info = docx_to_pdf(out_docx, out_pdf)

    # 3. ancillary docs
    simple_docs = [
        ("Title_Page_MedycynaPracy_v0.6_IE.md", "Title_Page_MedycynaPracy_v0.6.docx"),
        ("Highlights_MedycynaPracy_v0.6_IE.md", "Highlights_MedycynaPracy_v0.6.docx"),
        ("Cover_Letter_MedycynaPracy_v0.6_IE.md", "Cover_Letter_MedycynaPracy_v0.6.docx"),
    ]
    ancillary = {}
    for src_name, out_name in simple_docs:
        dpath = PKG / out_name
        build_simple_docx(STAGE3 / src_name, dpath, title_font=14, body_font=BODY_PT)
        p = dpath.with_suffix(".pdf")
        info = docx_to_pdf(dpath, p)
        ancillary[out_name] = info
    for src_name, out_name, land in [
        ("STROBE_checklist_en_v6_MP.md", "STROBE_Checklist_en_v6.docx", False),
        ("Supplementary_Tables_S1_S7_IE.md", "Supplementary_Tables_S1_S7.docx", True),
    ]:
        dpath = PKG / out_name
        pandoc_to_docx(STAGE3 / src_name, dpath, landscape=land)
        p = dpath.with_suffix(".pdf")
        info = docx_to_pdf(dpath, p)
        ancillary[out_name] = info

    # 4. figures
    shutil.copy2(STAGE3 / "figures" / "Figure1_600dpi_gray.tif", FIGDIR / "Figure1_600dpi_gray.tif")
    shutil.copy2(STAGE3 / "figures" / "Figure2_600dpi_gray.tif", FIGDIR / "Figure2_600dpi_gray.tif")
    shutil.copy2(STAGE3 / "figures" / "figure_captions.md", FIGDIR / "figure_captions.md")

    # 5. manifest
    items = [
        (1, "Main manuscript (blinded for double-blind review; 1.5 spacing, TNR 12 pt; tables after references; figures embedded at end)", "Main_Manuscript_MedycynaPracy_v0.6_blinded.docx", "DOCX"),
        (2, "Title Page (author, affiliation, corresponding author, CRediT, declarations, repository address)", "Title_Page_MedycynaPracy_v0.6.docx", "DOCX"),
        (3, "Highlights (5 bullets)", "Highlights_MedycynaPracy_v0.6.docx", "DOCX"),
        (4, "Cover Letter", "Cover_Letter_MedycynaPracy_v0.6.docx", "DOCX"),
        (5, "STROBE checklist (adapted to aggregate official statistics)", "STROBE_Checklist_en_v6.docx", "DOCX"),
        (6, "Supplementary Tables S1-S7", "Supplementary_Tables_S1_S7.docx", "DOCX"),
        (7, "Figure 1", "Figures/Figure1_600dpi_gray.tif", "TIFF 600 dpi"),
        (8, "Figure 2", "Figures/Figure2_600dpi_gray.tif", "TIFF 600 dpi"),
        (9, "Figure captions", "Figures/figure_captions.md", "MD"),
        (10, "Main manuscript PDF proof", "Main_Manuscript_MedycynaPracy_v0.6_blinded.pdf", "PDF proof"),
    ]
    upload = []
    for order, item, rel, typ in items:
        p = PKG / rel
        upload.append({"order": order, "item": item, "file": rel, "type": typ,
                       "bytes": p.stat().st_size, "sha256": sha256(p)})
    manifest = {
        "journal": "Medycyna Pracy. Workers' Health and Safety",
        "publisher": "Nofer Institute of Occupational Medicine (Poland)",
        "article_type": "Original paper",
        "manuscript_version": "v0.6",
        "status_at_2027-01-01": "DRAFT submission package v0.6 generated; gate B v0.6 third-vendor review, v0.6 pre-submission check record / submission form / chain+AI records / public repo sync and author section-by-section reading still pending; NOT submitted, NOT locked",
        "repository": ('https://github.com/wangchen' 'gxuanjunhui/ireland-hsa-workplace-injury-statistics-measurement-audit'),
        "metrics": {"main_text_words_intro_to_conclusion": 4655,
                    "main_text_chars_intro_to_conclusion": 29914,
                    "abstract_words": 252, "keywords": 6, "tables_numbered": 6,
                    "figures": 2, "references": 30, "mp_self_citations": 4,
                    "supplementary_tables": 7, "strobe_reported_pct": 97.1},
        "pending": ["gate B v0.6 multi-vendor review (third vendor; P0 cleared)",
                    "pre-submission check record v0.6",
                    "submission system form v0.6",
                    "chain self-check and AI use record v0.6",
                    "public repository sync v0.6",
                    "author section-by-section reading (F1)",
                    "JCR quartile / Chinese Academy division / IF / acceptance rate / review speed to be verified (PENDING.md)"],
        "layout": {"font": "Times New Roman 12 pt", "line_spacing": LINE, "page": "A4", "table_pt": 8.0},
        "upload_items": upload,
        "pdf_proofs": {k: v for k, v in ancillary.items()},
        "manuscript_pdf_proof": pdf_info,
    }
    (PKG / "UPLOAD_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # 6. verification: frozen unchanged, identity scans
    changed = [rel for rel in FROZEN if sha256(STAGE3 / rel) != before[rel]]
    watch_changed = [rel for rel, h in watch_before.items() if sha256(STAGE3 / rel) != h]
    scans = {}
    for docx_file in sorted(PKG.glob("*.docx")):
        txt = docx_text(docx_file)
        hits = {t: txt.count(t) for t in ANON_TERMS if t in txt}
        scans[docx_file.name] = {"identity_terms": hits, "chars": len(txt)}
    blinded = {name: scans[name]["identity_terms"] for name in BLINDED_DOCS}
    pdf_pages = {}
    for pdf in sorted(PKG.glob("*.pdf")):
        d = pymupdf.open(str(pdf))
        first = d[0].get_text().strip().splitlines()
        pdf_pages[pdf.name] = {"pages": d.page_count, "first_line": first[0] if first else ""}
        d.close()
    watch_v05_changed = [rel for rel, h in watch_v05_before.items() if sha256(STAGE3 / rel) != h]
    pkg_files = sorted([p for p in PKG.rglob("*") if p.is_file()], key=lambda p: str(p))
    verify = {
        "built_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "package": str(PKG),
        "frozen_unchanged": len(changed) == 0,
        "changed": changed,
        "watch_v03_unchanged": len(watch_changed) == 0,
        "watch_v03_changed": watch_changed,
        "watch_v05_unchanged": len(watch_v05_changed) == 0,
        "watch_v05_changed": watch_v05_changed,
        "build_info": {"tables": build_info["tables"], "figures": build_info["figures"],
                       "source_unchanged": build_info["source_unchanged"]},
        "manuscript_pdf": pdf_info,
        "ancillary_pdf": ancillary,
        "identity_scans": scans,
        "blinded_docs_zero_hits": all(len(v) == 0 for v in blinded.values()),
        "blinded_docs_scans": blinded,
        "pdf_first_lines": pdf_pages,
        "file_count": len(pkg_files),
        "total_bytes": sum(p.stat().st_size for p in pkg_files),
    }
    (HERE / "submission_pkg_mp_v06_verify.json").write_text(json.dumps(verify, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(verify, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
