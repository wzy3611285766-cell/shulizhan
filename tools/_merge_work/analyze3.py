# -*- coding: utf-8 -*-
"""按"单条公式重合 + 题干弱相似"再扫一遍，捕捉跨页复述。"""
import os
from analyze import load, norm_tex, norm_stem, jaccard, WORK

recs = load()
sets = []
for r in recs:
    sets.append({norm_tex(x.get("latex", "")) for x in r.get("formulas", []) if norm_tex(x.get("latex", ""))})
stems = [norm_stem(r.get("stem")) for r in recs]

rows = []
for i in range(len(recs)):
    for j in range(i + 1, len(recs)):
        common = sets[i] & sets[j]
        if not common:
            continue
        # 忽略过于短小、无辨识度的公式
        common = {c for c in common if len(c) >= 12}
        if not common:
            continue
        js = jaccard(stems[i], stems[j])
        if js >= 0.3:
            rows.append((js, len(common), recs[i], recs[j], sorted(common)[0][:80]))
rows.sort(key=lambda x: (-x[0], -x[1]))
with open(os.path.join(WORK, "formula_overlap.txt"), "w", encoding="utf-8") as fh:
    for js, n, a, b, c in rows:
        fh.write("%.2f common=%d\n  %s P%s %s\n  %s P%s %s\n  e.g. %s\n" % (
            js, n, a["index"], a["page"], a.get("stem")[:70], b["index"], b["page"], b.get("stem")[:70], c))
print("rows", len(rows))
