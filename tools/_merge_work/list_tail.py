# -*- coding: utf-8 -*-
import os
from analyze import load, WORK

recs = load()
with open(os.path.join(WORK, "tail79_102.txt"), "w", encoding="utf-8") as fh:
    for r in recs:
        if r["page"] < 79:
            continue
        fh.write("%s [%s] %s | %s | %s\n" % (
            r["index"], r.get("confidence"), r.get("section"), r.get("stem"),
            r.get("answer")))
        for x in r.get("formulas", []):
            fh.write("   F: %s\n" % x.get("latex", "").replace("\n", " "))
        if r.get("notes"):
            fh.write("   N: %s\n" % r.get("notes"))
        fh.write("\n")
print("ok")
