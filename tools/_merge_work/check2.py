# -*- coding: utf-8 -*-
"""扫描转换结果中可能残留的 LaTeX 痕迹。"""
import json, re
from tex2uni import convert, seg_text

P = r"e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs\merged_dedup.json"
d = json.load(open(P, encoding="utf-8"))
KEYS = ["frac", "sqrt", "begin", "end", "hline", "right", "left", "quad",
        "infty", "cdot", "times", "text", "mathbb", "pm ", "le ", "ge ",
        "\\\\", "$$", "&", "pt]"]
hits = []
for it in d["items"]:
    for f in it["formulas"]:
        units = convert(f.get("latex", ""))
        texts = []
        for u in units:
            if u["kind"] == "lines":
                texts += [seg_text(l) for l in u["lines"]]
            else:
                for row in u["rows"]:
                    texts += [seg_text(c) for c, _ in row]
        joined = " ".join(texts)
        for k in KEYS:
            if k in joined:
                hits.append((it["index"], k, joined[:160]))
                break
print("hits", len(hits))
for h in hits[:40]:
    print(h)
