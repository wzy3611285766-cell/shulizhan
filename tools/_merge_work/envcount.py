# -*- coding: utf-8 -*-
import json, os, re, collections
from analyze import FILES, BASE

c = collections.Counter()
for f in FILES:
    d = json.load(open(os.path.join(BASE, f), encoding="utf-8"))
    for p in d["pages"]:
        for it in p.get("items", []):
            for x in it.get("formulas", []):
                l = x.get("latex", "")
                for m in re.findall(r"\\begin\{(\w+)\}", l):
                    c[m] += 1
                if r"\\" in l:
                    c["rowbreak"] += 1
print(c)
print("total formulas", sum(len(it.get("formulas", [])) for f in FILES
      for p in json.load(open(os.path.join(BASE, f), encoding="utf-8"))["pages"]
      for it in p.get("items", [])))
