# -*- coding: utf-8 -*-
import os
from analyze import load, WORK

recs = load()
with open(os.path.join(WORK, "compact.txt"), "w", encoding="utf-8") as fh:
    for r in recs:
        f0 = ""
        for x in r.get("formulas", []):
            f0 = x.get("latex", "")
            if f0:
                break
        fh.write("%s\t%s\t%s\t%s\t%s\n" % (
            r["index"], r.get("confidence"), (r.get("stem") or "").replace("\n", " "),
            f0[:90].replace("\n", " "), (r.get("answer") or "")[:40].replace("\n", " ")))
print("ok")
