# -*- coding: utf-8 -*-
"""合并全部批次并按"公式符号串 + 题干要点"去重，输出 merged_dedup.json。"""
import json, os, sys
from analyze import FILES, BASE, WORK, norm_tex, load

OUT = r"e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs"

# 人工核定后的重复组：canon 为最早出现页的条目
GROUPS = [
    ("P58-02", ["P59-02", "P59-03", "P59-04", "P64-05", "P64-06"],
     "同一知识点“零点定理”：P58 用一句话概括连续、连续且单调、连续可导三种条件，P59 分条展开，P64 再次复述连续与连续单调两种情形；公式与结论取并集，保留最早出现的 P58 概述条"),
    ("P58-01", ["P59-01"], "“初等函数除间断点外连续可导”在 P58、P59 逐字重复，保留 P58 条"),
    ("P59-05", ["P65-01"], "二分法在 P59 给出原始区间与三种递推区间，P65 以 a<(a+b)/2<b 再讲一遍，属同一知识点复述，保留 P59 详版"),
    ("P64-01", ["P69-01"], "数值逼近的两条路径（已知 y₀ 求 x₀、已知 x₀ 求 y₀）在 P64、P69 两次出现，公式实质相同，保留 P64 条"),
    ("P58-05", ["P64-03"], "在 x₀ 处按各阶导数展开 f(x) 的泰勒式 P58、P64 重复，保留 P58 条"),
    ("P58-06", ["P62-02"], "e^x 与 ln(x+1) 的展开式在 P58“常用展开式”、P62“作图前预备”重复，保留 P58 条"),
    ("P65-03", ["P66-03"], "“图像模拟四步”在 P65、P66 同文复述（P66 原稿即标“复述”），保留 P65 条"),
    ("P60-02", ["P66-02", "P67-01"], "“高中超越函数由三部分构成”在 P60、P66、P67 三次出现，公式完全相同；P66 新增的“偶尔加入 ab 参量”一句并入备注，保留 P60 条"),
    ("P8-06", ["P32-02"], "画函数图像的一般步骤（特值/函数性质/渐近）在 P8、P32 两次出现，仅措辞与示例不同，保留 P8 条"),
    ("P61-02", ["P62-03", "P62-04"], "f(x)=xe^x 的求导、特值、两端极限与单调表在 P61 已完整给出，P62 拆成“求导”“表格与极限”两条重讲，合并回 P61 条"),
    ("P61-03", ["P62-05", "P62-06", "P62-07"], "f(x)=e^x/x 的导数、单调表与四个极限在 P61 已完整给出，P62 拆成三条重讲，合并回 P61 条"),
    ("P61-04", ["P63-01"], "f(x)=xlnx 的导数与极值在 P61、P63 重复（P63 仅多写一步求导细节），合并回 P61 条"),
    ("P61-05", ["P63-04"], "f(x)=lnx/x 的导数与极大值在 P61、P63 重复，合并回 P61 条"),
    ("P6-08", ["P19-03"], "“用两根和 m、积 n 表示差、平方和、立方和”在 P6、P19 重复；P19 另给出 m(m²-n) 的写法与 P6 的 m³-3mn 不一致，合并保留 P6 条并在备注记录分歧"),
    ("P86-04", ["P87-01"],
     "“抽象函数方程—对应函数”对照表跨页续表：P86 列出八式（差/商形式只写方程），P87 续表补出四种形式的对应函数；P86 原注已写“本页只到幂函数行，续表在第 87 页”，属同一张表的跨页，合并为一条"),
    ("P92-05", ["P94-04", "P96-03"],
     "齐次差分方程 b_{n+1}=b_n 的通解 b_n=b₁ 在 P92、P94、P96 三次逐字重复（分别是等差、a_n+dn+p、a_n+tq^n 三段的“通解”一步），合并为一条，保留最早出现的 P92 条"),
    ("P93-04", ["P95-02"],
     "齐次差分方程 b_{n+1}=q b_n 的通解 b_n=bq^n 在 P93、P95 两次逐字重复（q a_n+d 与 q a_n+dn+p 两段的“通解”一步），合并为一条，保留 P93 条"),
]
GROUP_OF = {}
for canon, members, reason in GROUPS:
    for m in members:
        GROUP_OF[m] = canon

CONF_ORDER = {"low": 0, "medium": 1, "high": 2}


def merge():
    recs = load()
    by_index = {r["index"]: r for r in recs}
    missing = [c for c, _, _ in GROUPS if c not in by_index]
    for c, ms, _ in GROUPS:
        missing += [m for m in ms if m not in by_index]
    if missing:
        sys.exit("缺少条目：%s" % missing)

    items = []
    for r in recs:
        if r["index"] in GROUP_OF:
            continue
        items.append({
            "page": r["page"],
            "index": r["index"],
            "section": r.get("section"),
            "stem": r.get("stem"),
            "formulas": [dict(x) for x in r.get("formulas", [])],
            "answer": r.get("answer"),
            "answer_kind": r.get("answer_kind"),
            "notes": r.get("notes"),
            "confidence": r.get("confidence"),
            "merged_pages": [],
            "merged_indexes": [],
            "dedup_reason": None,
        })

    idx = {it["index"]: it for it in items}
    for canon, members, reason in GROUPS:
        tgt = idx[canon]
        seen = {norm_tex(x.get("latex", "")) for x in tgt["formulas"]}
        answers = [tgt["answer"]] if tgt.get("answer") else []
        notes = [tgt["notes"]] if tgt.get("notes") else []
        conf = tgt["confidence"]
        for m in members:
            src = by_index[m]
            for f in src.get("formulas", []):
                k = norm_tex(f.get("latex", ""))
                if k and k in seen:
                    continue
                seen.add(k)
                tgt["formulas"].append(dict(f))
            if src.get("answer") and src["answer"] not in answers:
                answers.append(src["answer"])
            if src.get("notes"):
                notes.append("［合并 %s］%s" % (m, src["notes"]))
            if CONF_ORDER[src.get("confidence", "low")] > CONF_ORDER[conf]:
                conf = src.get("confidence")
            tgt["merged_pages"].append(src["page"])
            tgt["merged_indexes"].append(m)
        if len(answers) > 1:
            tgt["answer"] = "；".join(answers)
        tgt["notes"] = " ".join(notes) if notes else None
        tgt["confidence"] = conf
        tgt["dedup_reason"] = reason
        tgt["merged_pages"] = sorted(set(tgt["merged_pages"]))

    items.sort(key=lambda it: (it["page"], it["index"]))
    return recs, items


def all_batch_pages():
    pages = set()
    for f in FILES:
        d = json.load(open(os.path.join(BASE, f), encoding="utf-8"))
        for p in d["pages"]:
            pages.add(p["page"])
    return sorted(pages)


BANDS = [(1, 42), (43, 59), (60, 78), (79, 102)]


def main():
    recs, items = merge()
    pages = all_batch_pages()
    all_pages = pages[:]
    conf = {"high": 0, "medium": 0, "low": 0}
    for it in items:
        conf[it["confidence"]] += 1
    formulas = sum(len(it["formulas"]) for it in items)
    raw_formulas = sum(len(r.get("formulas", [])) for r in recs)

    by_index = {r["index"]: r for r in recs}
    band_counts = []
    for lo, hi in BANDS:
        n = 0
        for _, members, _ in GROUPS:
            for m in members:
                if lo <= by_index[m]["page"] <= hi:
                    n += 1
        band_counts.append({"pages": "%d-%d" % (lo, hi), "removed": n})

    data = {
        "source_file": "方程运算表1-102.pdf",
        "total_pages_in_pdf": 102,
        "covered_pages": [all_pages[0], all_pages[-1]],
        "page_count": len(all_pages),
        "missing_pages": "无（第 1–102 页已全部识别；第 1–3 页为封面、前言与二维码页，无知识点）",
        "generated_at": "2026-11-11",
        "method": "合并 tools/extracted 下 %d 个批次（第 1-102 页）；按规范化 LaTeX 符号串 + 题干要点人工核定重复组，合并时公式取并集、保留最早出现页。" % len(FILES),
        "conventions": {
            "page/index": "index 形如 P<页码>-<序号>，保留原始识别编号；合并条目另见 merged_pages / merged_indexes。",
            "formulas": "原始 LaTeX（用于结构化留存），Word 版由脚本转为 Unicode 线性写法与上下标。",
            "confidence": "high=印刷体或清晰手写；medium=手写但可辨；low=笔画含混、被遮挡或存在分歧。",
        },
        "dedup": {
            "rule": "规范化公式符号串（去空格、全半角统一、\\dfrac/\\frac 等同、去 \\left/\\right 等排版命令）+ 题干要点一致，且为同一知识点；实质不同的分支（Δ>0/Δ=0/Δ<0）、不同例题不合并。",
            "groups": len(GROUPS),
            "removed": len(recs) - len(items),
            "raw_items": len(recs),
            "removed_by_page_band": band_counts,
        },
        "stats": {
            "pages": len(all_pages),
            "items": len(items),
            "formulas": formulas,
            "raw_formulas": raw_formulas,
            "removed": len(recs) - len(items),
            "confidence": conf,
        },
        "items": items,
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "merged_dedup.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    print("pages", len(all_pages), "raw", len(recs), "final", len(items),
          "removed", len(recs) - len(items), "formulas", formulas, conf)


if __name__ == "__main__":
    main()
