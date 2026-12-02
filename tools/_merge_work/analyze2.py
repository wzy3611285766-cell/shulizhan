# -*- coding: utf-8 -*-
"""更宽口径的重复候选：题干高相似 或 公式集合高重合。"""
import json, os, itertools
from analyze import load, norm_tex, norm_stem, jaccard, WORK

recs = load()
print("pages", sorted({r["page"] for r in recs}))
print("records", len(recs))

sigs = [" & ".join(sorted(norm_tex(x.get("latex", "")) for x in r.get("formulas", []))) for r in recs]
stems = [norm_stem(r.get("stem")) for r in recs]

out = []
n = len(recs)
for i in range(n):
    for j in range(i + 1, n):
        a, b = recs[i], recs[j]
        js = jaccard(stems[i], stems[j])
        fs = jaccard(sigs[i], sigs[j]) if sigs[i] and sigs[j] else 0.0
        if js >= 0.6 or (fs >= 0.8 and js >= 0.35):
            out.append((max(js, fs), js, fs, a, b))
out.sort(key=lambda x: -x[0])

with open(os.path.join(WORK, "dup_candidates2.txt"), "w", encoding="utf-8") as fh:
    for score, js, fs, a, b in out:
        fh.write("%.2f (stem %.2f / fml %.2f)\n  %s P%s [%s] %s\n     F: %s\n     A: %s\n  %s P%s [%s] %s\n     F: %s\n     A: %s\n" % (
            score, js, fs,
            a["index"], a["page"], a.get("section"), a.get("stem"),
            " || ".join(x.get("latex", "") for x in a.get("formulas", []))[:220], str(a.get("answer"))[:100],
            b["index"], b["page"], b.get("section"), b.get("stem"),
            " || ".join(x.get("latex", "") for x in b.get("formulas", []))[:220], str(b.get("answer"))[:100]))
print("candidates", len(out))
