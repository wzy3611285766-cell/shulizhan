# -*- coding: utf-8 -*-
import json
p = r"e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs\merged_dedup.json"
d = json.load(open(p, encoding="utf-8"))
idx = {it["index"]: it for it in d["items"]}
low = [it["index"] for it in d["items"] if it["confidence"] == "low"]
print("low", len(low))
print(" ".join(low))
user = ("P44-06 P46-06 P54-06 P55-05 P55-07 P57-04 P58-04 P65-03 P65-07 P66-03 "
        "P66-04 P66-05 P66-06 P70-04 P70-05 P71-06 P72-05 P72-06 P80-04 P80-07 "
        "P84-07 P85-11 P87-09 P94-05 P95-05 P96-04 P98-03").split()
print("not low:", [x for x in user if x not in low])
print("merged away:", [x for x in user if x not in idx])
have = {it["page"] for it in d["items"]}
print("pages w/o items:", [x for x in range(4, 103) if x not in have])
