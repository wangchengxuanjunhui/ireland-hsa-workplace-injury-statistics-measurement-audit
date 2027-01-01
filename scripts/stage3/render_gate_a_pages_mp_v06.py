# -*- coding: utf-8 -*-
"""Render the Ireland MP v0.6 Gate A proof pages at 110 dpi, build 2-page spreads, write inventory."""
import json
import os
import sys
from datetime import datetime
from PIL import Image
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-爱尔兰HSA工作场所伤亡统计测量审计"
PDF = os.path.join(STAGE3, "GateA_proof_Manuscript_draft_v0.6_MP.pdf")
OUT = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round030_ireland\stage3\gate_a_pages_mp_v06"
SPREAD = os.path.join(OUT, "spreads")
os.makedirs(SPREAD, exist_ok=True)

d = pymupdf.open(PDF)
files = []
pages = []
for i, pg in enumerate(d, 1):
    pix = pg.get_pixmap(dpi=110)
    p = os.path.join(OUT, f"page_{i:02d}.png")
    pix.save(p)
    files.append(p)
    txt = " ".join(pg.get_text().split())
    pages.append({"page": i, "width_pt": round(pg.rect.width, 1), "height_pt": round(pg.rect.height, 1),
                  "png": pix.width, "x": pix.height, "chars": len(txt), "head": txt[:90],
                  "images": len(pg.get_images())})
    print(i, round(pg.rect.width, 1), round(pg.rect.height, 1), pix.width, pix.height, len(txt), len(pg.get_images()))
d.close()

spreads = []
for k in range(0, len(files), 2):
    imgs = [Image.open(f).convert("RGB") for f in files[k:k + 2]]
    h = max(im.height for im in imgs)
    w = sum(im.width for im in imgs) + 20 * (len(imgs) - 1)
    canvas = Image.new("RGB", (w, h), "white")
    x = 0
    for im in imgs:
        canvas.paste(im, (x, 0))
        x += im.width + 20
    sp = os.path.join(SPREAD, f"spread_{k + 1:02d}_{min(k + 2, len(files)):02d}.png")
    canvas.save(sp)
    spreads.append({"file": sp, "pages": [k + 1, min(k + 2, len(files))], "size": list(canvas.size)})
    print("spread", sp, canvas.size)

inv = {"generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pdf": PDF,
       "dpi": 110, "pages": pages, "spreads": spreads,
       "spread_count": len(spreads), "page_count": len(pages)}
with open(os.path.join(OUT, "gate_a_pages_inventory_mp_v06.json"), "w", encoding="utf-8") as f:
    json.dump(inv, f, ensure_ascii=False, indent=2)
print("DONE", len(pages), len(spreads))

