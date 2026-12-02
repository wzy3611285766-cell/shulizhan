# -*- coding: utf-8 -*-
"""加载全部批次，输出大纲与重复候选，供人工确认去重规则。"""
import json, os, re, unicodedata, itertools, sys

BASE = r"e:\MovedFromC\workbuddyE\数理斩\tools\extracted"
FILES = [
    "sample_pages_001_006.json", "pages_007_018.json", "pages_019_030.json",
    "pages_031_042.json", "pages_043_048.json", "pages_049_054.json",
    "pages_055_060.json", "pages_061_066.json", "pages_067_072.json",
    "pages_073_078.json", "pages_079_084.json", "pages_085_090.json",
    "pages_091_096.json", "pages_097_102.json",
]
WORK = r"e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work"


def halfwidth(s):
    return "".join(
        chr(ord(c) - 0xFEE0) if 0xFF01 <= ord(c) <= 0xFF5E else
        (" " if c == "\u3000" else c) for c in s)


def norm_tex(s):
    s = halfwidth(s or "")
    s = s.replace("$", "")
    s = re.sub(r"\\(dfrac|tfrac|cfrac|frac)\b", "frac", s)
    s = re.sub(r"\\(left|right|big|Big|bigg|Bigg)\b", "", s)
    s = re.sub(r"\\(quad|qquad|,|;|:|!| )", "", s)
    s = re.sub(r"\\(displaystyle|textstyle|limits)", "", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", "", s)
    s = s.lower()
    s = s.replace("cdot", "*").replace("times", "*").replace("÷", "/")
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = re.sub(r"\\text\{?([^}]*)\}?", r"\1", s)
    return s


def norm_stem(s):
    s = halfwidth(s or "")
    s = re.sub(r"[\s，。、；：？！“”‘’（）()\[\]【】,.;:?!\"'`~·…—\-_/\\|]", "", s)
    s = s.lower()
    return s


def bigrams(s):
    return {s[i:i + 2] for i in range(len(s) - 1)} or {s}


def jaccard(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def load():
    recs = []
    for f in FILES:
        d = json.load(open(os.path.join(BASE, f), encoding="utf-8"))
        for p in d["pages"]:
            for it in p.get("items", []):
                r = dict(it)
                r["_batch"] = f
                recs.append(r)
    recs.sort(key=lambda r: (r["page"], str(r.get("index"))))
    return recs


def main():
    recs = load()
    with open(os.path.join(WORK, "outline.txt"), "w", encoding="utf-8") as fh:
        for r in recs:
            fs = " || ".join(x.get("latex", "") for x in r.get("formulas", []))
            fh.write("P%s %s | %s | %s\n    F: %s\n    A: %s | %s\n" % (
                r["page"], r["index"], r.get("section"), r.get("stem"),
                fs, r.get("answer"), r.get("confidence")))

    # 候选重复对
    pairs = []
    n = len(recs)
    sigs = []
    for r in recs:
        sig = "&".join(sorted(norm_tex(x.get("latex", "")) for x in r.get("formulas", [])))
        sigs.append(sig)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = recs[i], recs[j]
            if not sigs[i] or sigs[i] != sigs[j]:
                continue
            js = jaccard(norm_stem(a.get("stem")), norm_stem(b.get("stem")))
            if js >= 0.55:
                pairs.append((js, a["index"], b["index"], a.get("stem"), b.get("stem")))
    pairs.sort(reverse=True)
    with open(os.path.join(WORK, "dup_candidates.txt"), "w", encoding="utf-8") as fh:
        for js, ia, ib, sa, sb in pairs:
            fh.write("%.2f %s <-> %s\n   A: %s\n   B: %s\n" % (js, ia, ib, sa, sb))
    print("records", n, "same-signature pairs", len(pairs))


if __name__ == "__main__":
    main()
