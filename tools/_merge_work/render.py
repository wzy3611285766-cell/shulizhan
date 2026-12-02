# -*- coding: utf-8 -*-
import fitz, os

PDF = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\preview.pdf"
OUT = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\shots"
os.makedirs(OUT, exist_ok=True)
doc = fitz.open(PDF)

targets = {}
for i, page in enumerate(doc):
    if i < 2:
        continue
    t = page.get_text()
    for key in ["第 22 章", "第 24 章", "第 26 章", "第 30 章", "第 31 章",
                "第 33 章", "第 35 章", "第 37 章", "附录 A", "附录 B", "附录 C"]:
        if key in t and key not in targets:
            targets[key] = i + 1
print(targets)

want = sorted(set(targets.values()))
for pno in want:
    page = doc[pno - 1]
    pix = page.get_pixmap(dpi=110)
    pix.save(os.path.join(OUT, "p%03d.png" % pno))
    print("rendered", pno)
