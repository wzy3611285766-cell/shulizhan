# -*- coding: utf-8 -*-
import fitz, os
PDF = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\preview.pdf"
OUT = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\shots"
doc = fitz.open(PDF)
print("pages", doc.page_count)
low = []
for i, page in enumerate(doc):
    blocks = [b for b in page.get_text("blocks") if b[4].strip()]
    # 去掉页脚（最后一个块通常是页码）
    body = blocks[:-1]
    h = max([b[3] for b in body], default=0) - min([b[1] for b in body], default=0)
    if h < 260:
        low.append((i + 1, round(h), len(body)))
print("short pages:", low)
for pno in (1, 2, 85, 100, 108, 109):
    doc[pno - 1].get_pixmap(dpi=110).save(os.path.join(OUT, "q%03d.png" % pno))
