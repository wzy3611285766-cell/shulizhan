# -*- coding: utf-8 -*-
"""全量转换自检：检查残留 LaTeX 记号、空公式、异常字符。"""
import json, os, re, sys
from tex2uni import convert, seg_text, to_text

P = r"e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs\merged_dedup.json"
d = json.load(open(P, encoding="utf-8"))
bad = []
empties = 0
total = 0
for it in d["items"]:
    for f in it["formulas"]:
        raw = f.get("latex", "")
        total += 1
        units = convert(raw)
        texts = []
        for u in units:
            if u["kind"] == "lines":
                texts += [seg_text(l) for l in u["lines"]]
            else:
                for row in u["rows"]:
                    texts += [seg_text(c) for c, _ in row]
        joined = " ".join(texts)
        if not joined.strip():
            empties += 1
            bad.append(("EMPTY", it["index"], raw))
            continue
        if re.search(r"\\[a-zA-Z]", joined) or "{" in joined or "}" in joined or "$" in joined:
            bad.append(("LEFTOVER", it["index"], raw + "  =>  " + joined))
print("formulas", total, "bad", len(bad), "empty", empties)
for x in bad[:60]:
    print(x[0], x[1], "|", x[2][:200])
