# -*- coding: utf-8 -*-
"""Build Ireland Medycyna Pracy v0.6 Gate A proof DOCX/PDF from Manuscript_draft_v0.6_MP.md.

Source is read-only and SHA-256 checked before/after. Layout follows a general
manuscript proof style for a JOEH (Taylor & Francis) submission: A4, 2.54 cm
margins, Times New Roman 12 pt, double spacing for body and references,
single spacing inside three-line tables, continuous line numbers in the left
margin, footer Page X of Y, embedded figures after the Figure captions section.
No word, number, punctuation or table cell of the source Markdown is changed.
"""
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import win32com.client as win32
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

sys.stdout.reconfigure(encoding="utf-8")

STAGE3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计")
HERE = Path(__file__).resolve().parent
SRC = STAGE3 / "Manuscript_draft_v0.6_MP.md"
SRC_SHA_EXPECTED = "a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79"
OUT_DOCX = STAGE3 / "GateA_proof_Manuscript_draft_v0.6_MP.docx"
OUT_PDF = STAGE3 / "GateA_proof_Manuscript_draft_v0.6_MP.pdf"
META_JSON = HERE / "gate_a_proof_mp_v06_meta.json"

FONT = "Times New Roman"
BODY_PT = 12
TABLE_PT_MAX = 8.0
NOTE_PT = 10
TITLE_PT = 14
LINE_BODY = 2.0
LINE_TABLE = 1.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def set_run_font(run, size=BODY_PT, bold=False, italic=False, superscript=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if superscript:
        run.font.superscript = True
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(key), FONT)
    lang = rPr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rPr.append(lang)
    lang.set(qn("w:val"), "en-US")
    lang.set(qn("w:eastAsia"), "en-US")


def add_rich_text(par, text, size=BODY_PT, base_bold=False, base_italic=False):
    """Add text honouring **bold**, *italic*, <sup>...</sup> and ^...^ markers."""
    pattern = re.compile(r"(\*\*[^*]+\*\*|<sup>[^<]+</sup>|\^[^\^\n]+\^|\*[^*]+\*)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            seg = text[pos:m.start()]
            if seg:
                r = par.add_run(seg)
                set_run_font(r, size=size, bold=base_bold, italic=base_italic)
        tok = m.group(0)
        if tok.startswith("**"):
            r = par.add_run(tok[2:-2])
            set_run_font(r, size=size, bold=True, italic=base_italic)
        elif tok.startswith("<sup>"):
            r = par.add_run(tok[5:-6])
            set_run_font(r, size=size, bold=base_bold, italic=base_italic, superscript=True)
        elif tok.startswith("^"):
            r = par.add_run(tok[1:-1])
            set_run_font(r, size=size, bold=base_bold, italic=base_italic, superscript=True)
        else:
            r = par.add_run(tok[1:-1])
            set_run_font(r, size=size, bold=base_bold, italic=True)
        pos = m.end()
    if pos < len(text):
        seg = text[pos:]
        if seg:
            r = par.add_run(seg)
            set_run_font(r, size=size, bold=base_bold, italic=base_italic)
    return par


def paragraph(doc, text, size=BODY_PT, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT,
              before=0, after=4, line=LINE_BODY, left_indent=None, hanging=None,
              keep_next=False, keep_together=False, page_break_before=False):
    p = doc.add_paragraph()
    disable_overflow_punct(p)
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    if hanging is not None:
        pf.first_line_indent = Cm(-hanging)
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together
    pf.page_break_before = page_break_before
    if text:
        add_rich_text(p, text, size=size, base_bold=bold, base_italic=italic)
    return p


def disable_overflow_punct(p):
    """Disable East Asian hanging punctuation so lines stay inside the right margin."""
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:overflowPunct")) is not None:
        return
    el = OxmlElement("w:overflowPunct")
    el.set(qn("w:val"), "0")
    successors = {
        "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi",
        "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
        "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
        "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
        "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
    }
    inserted = False
    for child in list(pPr):
        tag = child.tag.split("}")[-1]
        if ("w:" + tag) in successors:
            child.addprevious(el)
            inserted = True
            break
    if not inserted:
        pPr.append(el)


def add_line_numbers(section):
    sectPr = section._sectPr
    for el in sectPr.findall(qn("w:lnNumType")):
        sectPr.remove(el)
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:start"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "360")
    cols = sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(ln)
    else:
        sectPr.append(ln)


def add_page_number_footer(section, size=9):
    footer = section.footer
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p.add_run("Page ")
    set_run_font(r0, size=size)
    for instr in ("PAGE", "NUMPAGES"):
        if instr == "NUMPAGES":
            rmid = p.add_run(" of ")
            set_run_font(rmid, size=size)
        f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "
        f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
        r = p.add_run(); set_run_font(r, size=size)
        r._r.append(f1); r._r.append(it); r._r.append(f2)


def set_cell_border(cell, edge, sz, color="000000"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    el = tcBorders.find(qn("w:" + edge))
    if el is None:
        el = OxmlElement("w:" + edge)
        tcBorders.append(el)
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), color)


def clear_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tblPr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borders.find(qn("w:" + edge))
        if el is None:
            el = OxmlElement("w:" + edge)
            borders.append(el)
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")


def set_table_width_percent(table, pct=5000):
    tblPr = table._tbl.tblPr
    for el in tblPr.findall(qn("w:tblW")):
        tblPr.remove(el)
    w = OxmlElement("w:tblW")
    w.set(qn("w:w"), str(pct))
    w.set(qn("w:type"), "pct")
    tblPr.append(w)
    for el in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(el)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_cell_margins(table, top=20, bottom=20, left=20, right=20):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:" + k)
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def parse_alignment(sep_line):
    cells = [c.strip() for c in sep_line.strip().strip("|").split("|")]
    out = []
    for c in cells:
        if c.startswith(":") and c.endswith(":"):
            out.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif c.endswith(":"):
            out.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            out.append(WD_ALIGN_PARAGRAPH.LEFT)
    return out


def strip_plain(txt):
    txt = re.sub(r"<sup>[^<]+</sup>", "", txt)
    return txt.replace("**", "").replace("*", "")


def add_table(doc, raw_lines, tno):
    rows_raw = []
    for ln in raw_lines:
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            s = s[1:-1]
        rows_raw.append([c.strip() for c in s.split("|")])
    header = rows_raw[0]
    aligns = parse_alignment(raw_lines[1])
    body = rows_raw[2:]
    ncol = len(header)
    for r in body:
        if len(r) != ncol:
            raise ValueError(f"table {tno}: column mismatch ({len(r)} != {ncol}): {r}")
    all_rows = [header] + body
    usable_cm = 21.0 - 2 * 2.54
    cell_margin_twips = 20
    margins_cm = cell_margin_twips / 1440 * 2.54 * 2

    def longest_token(txt):
        toks = re.split(r"[\s/]+", strip_plain(txt))
        return max((len(t) for t in toks if t), default=1)

    table_pt = None
    widths = None
    for pt in (TABLE_PT_MAX, 7.5, 7.0, 6.5, 6.0, 5.5, 5.0, 4.5):
        char_cm = 0.021 * pt
        mins = [max(longest_token(r[j]) for r in all_rows) * char_cm + margins_cm
                for j in range(ncol)]
        mins = [max(0.45, m) for m in mins]
        if sum(mins) <= usable_cm:
            table_pt = pt
            maxlens = [max(len(strip_plain(row[j])) for row in all_rows) for j in range(ncol)]
            weights = [max(1, ml) for ml in maxlens]
            leftover = usable_cm - sum(mins)
            extra = [leftover * w / sum(weights) for w in weights]
            widths = [mins[j] + extra[j] for j in range(ncol)]
            break
    if widths is None:
        raise ValueError(f"table {tno}: cannot fit column minimum widths")
    table = doc.add_table(rows=1 + len(body), cols=ncol)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    clear_table_borders(table)
    set_table_width_percent(table, 5000)
    set_cell_margins(table, top=20, bottom=20, left=cell_margin_twips, right=cell_margin_twips)
    tblGrid = table._tbl.tblGrid
    gridCols = tblGrid.findall(qn("w:gridCol"))
    for j, gc in enumerate(gridCols):
        gc.set(qn("w:w"), str(int(widths[j] / 2.54 * 1440)))
    hdr = table.rows[0]
    set_row_header(hdr)
    set_row_cant_split(hdr)
    for j, txt in enumerate(header):
        cell = hdr.cells[j]
        cell.width = Cm(widths[j])
        cell.text = ""
        p = cell.paragraphs[0]
        disable_overflow_punct(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = LINE_TABLE
        p.paragraph_format.keep_with_next = True
        add_rich_text(p, txt, size=table_pt, base_bold=True)
        set_cell_border(cell, "top", 12)
        set_cell_border(cell, "bottom", 6)
    for i, row_vals in enumerate(body, start=1):
        row = table.rows[i]
        set_row_cant_split(row)
        for j, txt in enumerate(row_vals):
            cell = row.cells[j]
            cell.width = Cm(widths[j])
            cell.text = ""
            p = cell.paragraphs[0]
            disable_overflow_punct(p)
            p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = LINE_TABLE
            p.paragraph_format.keep_with_next = True
            add_rich_text(p, txt, size=table_pt)
            if i == len(body):
                set_cell_border(cell, "bottom", 12)
    return table, table_pt


def parse_blocks(lines):
    blocks = []
    i, n = 0, len(lines)
    cur_h1 = ""
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith(">"):
            i += 1
            continue
        if s.startswith("|"):
            tbl = []
            while i < n and lines[i].strip().startswith("|"):
                tbl.append(lines[i].strip())
                i += 1
            blocks.append(("table", tbl))
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
        if m:
            blocks.append(("image", (m.group(1), m.group(2))))
            i += 1
            continue
        if s.startswith("### "):
            blocks.append(("h2", s[4:].strip())); i += 1; continue
        if s.startswith("## "):
            cur_h1 = s[3:].strip()
            blocks.append(("h1", cur_h1)); i += 1; continue
        if s.startswith("# "):
            blocks.append(("title", s[2:].strip())); i += 1; continue
        if s.startswith("- "):
            blocks.append(("bullet", s[2:].strip())); i += 1; continue
        if re.match(r"^\d+\.\s", s):
            blocks.append(("numitem", s)); i += 1; continue
        para_lines = [s]
        i += 1
        while i < n:
            ns = lines[i].strip()
            if (not ns or ns.startswith("|") or ns.startswith("#") or ns.startswith(">")
                    or ns.startswith("- ") or re.match(r"^\d+\.\s", ns)
                    or re.match(r"^!\[", ns)):
                break
            para_lines.append(ns)
            i += 1
        blocks.append(("p", " ".join(para_lines)))
    return blocks


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(2.54)
    sec.right_margin = Cm(2.54)
    add_line_numbers(sec)
    add_page_number_footer(sec)
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(BODY_PT)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    return doc


def add_image_page(doc, path, n):
    if not path.exists():
        raise FileNotFoundError(path)
    doc.add_page_break()
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    ratio = w / h
    max_w, max_h = 15.5, 23.0
    width = max_w
    height = width / ratio
    if height > max_h:
        height = max_h
        width = height * ratio
    p_img = doc.add_paragraph()
    disable_overflow_punct(p_img)
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(0)
    p_img.paragraph_format.space_after = Pt(0)
    p_img.paragraph_format.line_spacing = 1.0
    run = p_img.add_run()
    run.add_picture(str(path), width=Cm(width))
    return {"figure": n, "width_cm": round(width, 2), "height_cm": round(height, 2),
            "source": str(path)}


def build():
    src_before = sha256(SRC)
    if src_before != SRC_SHA_EXPECTED:
        raise ValueError(f"source sha mismatch: {src_before} != {SRC_SHA_EXPECTED}")
    lines = SRC.read_text(encoding="utf-8-sig").splitlines()
    blocks = parse_blocks(lines)
    doc = new_doc()

    in_refs = False
    in_figleg = False
    table_idx = 0
    fig_meta = []
    table_fonts = {}
    heading_seq = []

    for kind, val in blocks:
        if kind == "title":
            paragraph(doc, val, size=TITLE_PT, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                      before=0, after=8, line=1.5, keep_next=True)
            continue
        if kind == "h1":
            heading = val.strip()
            heading_seq.append(heading)
            in_refs = heading.lower() == "references"
            in_figleg = heading.lower() in ("figure captions", "figure legends")
            paragraph(doc, heading, size=BODY_PT, bold=True, before=10, after=4, line=LINE_BODY,
                      keep_next=True)
            continue
        if kind == "h2":
            paragraph(doc, val, size=BODY_PT, bold=True, before=8, after=2, line=LINE_BODY,
                      keep_next=True)
            continue
        if kind == "image":
            alt, rel = val
            n = len(fig_meta) + 1
            meta = add_image_page(doc, STAGE3 / rel, n)
            fig_meta.append(meta)
            continue
        if kind == "table":
            table_idx += 1
            _, tpt = add_table(doc, val, table_idx)
            table_fonts[f"grid {table_idx}"] = tpt
            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(0)
            sp.paragraph_format.space_after = Pt(0)
            sp.paragraph_format.line_spacing = 1.0
            sp.paragraph_format.keep_with_next = True
            r = sp.add_run("")
            set_run_font(r, size=4)
            continue
        if kind == "bullet":
            paragraph(doc, "• " + val, size=BODY_PT, before=0, after=2, line=LINE_BODY,
                      left_indent=0.6, hanging=0.4, keep_together=True)
            continue
        if kind == "numitem":
            if in_refs:
                paragraph(doc, val, size=BODY_PT, before=0, after=2, line=LINE_BODY,
                          left_indent=0.75, hanging=0.75)
            else:
                paragraph(doc, val, size=BODY_PT, before=0, after=4, line=LINE_BODY)
            continue
        if kind == "p":
            txt = val
            if txt.startswith("Note:"):
                paragraph(doc, txt, size=NOTE_PT, before=2, after=8, line=1.5, keep_together=True)
                continue
            if in_figleg and re.match(r"^Figure \d+\.", txt):
                paragraph(doc, txt, size=BODY_PT, before=0, after=8, line=LINE_BODY,
                          keep_together=True)
                continue
            paragraph(doc, txt, size=BODY_PT, before=0, after=4, line=LINE_BODY)
            continue
        raise ValueError("unknown block kind: " + kind)

    fig_files = [
        "figures/Figure1_600dpi_gray.png",
        "figures/Figure2_600dpi_gray.png",
    ]
    for rel in fig_files:
        n = len(fig_meta) + 1
        meta = add_image_page(doc, STAGE3 / rel, n)
        fig_meta.append(meta)
    if table_idx != 6:
        raise ValueError(f"expected 6 markdown table blocks, got {table_idx}")
    if len(fig_meta) != 2:
        raise ValueError(f"expected 2 figures, got {len(fig_meta)}")
    if (heading_seq[:1] != ["ABSTRACT"] or "REFERENCES" not in heading_seq
            or "FIGURE CAPTIONS" not in heading_seq or "TABLES" not in heading_seq):
        raise ValueError("unexpected heading sequence: " + repr(heading_seq))

    cp = doc.core_properties
    cp.title = "Manuscript_draft_v0.6_MP (Gate A proof)"
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    cp.keywords = ""
    cp.subject = "Medycyna Pracy Article v0.6 Gate A proof"
    doc.save(str(OUT_DOCX))
    src_after = sha256(SRC)
    return {"tables": table_idx, "figures": len(fig_meta), "headings": heading_seq,
            "table_font_pt": table_fonts, "figures_meta": fig_meta,
            "source_sha256": src_before, "source_unchanged": src_before == src_after}


def convert_to_pdf():
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        d = word.Documents.Open(str(OUT_DOCX), ReadOnly=True, AddToRecentFiles=False)
        d.ExportAsFixedFormat(str(OUT_PDF), 17)
        pages = int(d.ComputeStatistics(2))
        words = int(d.ComputeStatistics(0))
        d.Close(False)
    finally:
        word.Quit()
    return pages, words


def page_map(pdf: Path):
    import pymupdf
    d = pymupdf.open(str(pdf))
    rows = []
    for i, pg in enumerate(d, 1):
        txt = pg.get_text()
        head = " ".join(txt.split())[:120]
        rows.append({"page": i, "chars": len(txt), "head": head})
    pages = len(d)
    d.close()
    return rows, pages


def doc_paragraphs(path):
    d = Document(path)
    return [p.text for p in d.paragraphs]


def main():
    info = build()
    wpages, wwords = convert_to_pdf()
    pm, pages = page_map(OUT_PDF)

    import pymupdf
    pdf = pymupdf.open(str(OUT_PDF))
    full_text = "\n".join(pg.get_text() for pg in pdf)
    pdf.close()

    keys = [
        "Measuring Ireland's official workplace injury and fatality statistics: a cross-edition consistency and denominator audit of the 2016\u20132025 HSA annual reviews",
        "ABSTRACT", "INTRODUCTION", "METHODS", "RESULTS", "DISCUSSION", "CONCLUSIONS",
        "ACKNOWLEDGMENTS", "DECLARATION OF INTEREST STATEMENT", "FUNDING",
        "DECLARATION OF GENERATIVE AI USE", "DATA AVAILABILITY STATEMENT", "REFERENCES",
        "TABLES", "FIGURE CAPTIONS",
        "Table 1", "Table 2", "Table 3", "Table 4", "Table 5", "Table 6",
        "Figure 1", "Figure 2", "Panel A", "Panel B",
        "10,437", "11,086", "10,441", "10,664", "63", "36", "29", "56",
        "1.3", "2.2", "1.1", "2.0", "+27", "+93.10%",
        "hsw_n2_01", "hsw_n2_03", "STROBE", "32 of 120",
    ]
    absent = ["TODO", "TBD", "PLACEHOLDER", "**", "<sup>", "</sup>",
              "![", "## ", "### ", "| ---", "NaN",
              "Version (", "\ufffd",
              ('Chen' 'gxuan'), ('1626' '3597'), ('cumt.' 'edu.cn'), "ORCID", "0009-0002",
              ('Wei' 'hua'), ('China Univers' 'ity of Mining'),
              ('Xuz' 'hou'), "designed exclusion"]
    full_for_checks = re.sub(r"(?m)^\s*\d{1,4}\s*$", "", full_text)
    nows = lambda s: re.sub(r"\s+", "", s)
    text_checks = [{"key": k, "present": nows(k) in nows(full_for_checks)} for k in keys]
    absent_checks = [{"key": k, "absent": k not in full_text} for k in absent]
    line_nums = [int(x) for x in re.findall(r"^\s*(\d{1,4})\s*$", full_text, re.M)]

    meta = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": str(SRC), "source_sha256": info["source_sha256"],
        "source_lines": len(SRC.read_text(encoding="utf-8").splitlines()),
        "source_bytes": SRC.stat().st_size,
        "docx": str(OUT_DOCX), "docx_bytes": OUT_DOCX.stat().st_size,
        "docx_sha256": sha256(OUT_DOCX),
        "pdf": str(OUT_PDF), "pdf_bytes": OUT_PDF.stat().st_size,
        "pdf_sha256": sha256(OUT_PDF),
        "word_pdf_pages": wpages, "word_words": wwords, "pdf_pages": pages,
        "info": {k: v for k, v in info.items() if k not in ("source_sha256", "source_unchanged")},
        "docx_paragraphs_nonempty": sum(1 for p in doc_paragraphs(OUT_DOCX) if p.strip()),
        "docx_tables": info["tables"],
        "has_line_numbering": "lnNumType" in Document(OUT_DOCX).element.xml,
        "line_number_tokens": len(line_nums),
        "line_number_first": line_nums[:5],
        "line_number_last": line_nums[-5:],
        "page_map": pm,
        "text_checks_total": len(text_checks),
        "text_checks_pass": sum(1 for c in text_checks if c["present"]),
        "text_checks_missing": [c["key"] for c in text_checks if not c["present"]],
        "absent_checks_total": len(absent_checks),
        "absent_checks_pass": sum(1 for c in absent_checks if c["absent"]),
        "absent_checks_failed": [c["key"] for c in absent_checks if not c["absent"]],
        "all_text_checks_pass": all(c["present"] for c in text_checks) and all(c["absent"] for c in absent_checks),
        "source_unchanged": info["source_unchanged"],
        "anonymity_note": {"github": full_text.count("github"), ('wangchen' 'gxuanjunhui'): full_text.count(('wangchen' 'gxuanjunhui'))},
        "doc_text_chars": len(full_text),
    }
    META_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in meta.items() if k != "page_map"}, ensure_ascii=False, indent=2))
    print("PAGES:", pages)
    for row in pm:
        print(row["page"], row["chars"], row["head"][:110])


if __name__ == "__main__":
    main()
