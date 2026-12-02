# -*- coding: utf-8 -*-
import fitz, os
PDF = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\preview.pdf"
OUT = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\shots"
doc = fitz.open(PDF)
for pno in (1, 69, 73, 76, 92, 96, 100, 108, 109):
    doc[pno - 1].get_pixmap(dpi=110).save(os.path.join(OUT, "p%03d.png" % pno))
print("ok")
