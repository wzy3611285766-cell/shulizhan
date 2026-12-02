# -*- coding: utf-8 -*-
"""批次公共层：统一 schema 与 Markdown 渲染，保证 96 页与样本口径一致。"""
import json, os

OUT_DIR = r'e:/MovedFromC/workbuddyE/数理斩/tools/extracted'

TYPE_LABELS = {
    "cover": "封面",
    "preface": "前言",
    "promo": "课程说明与二维码",
    "mindmap": "方程总览图",
    "content": "分类讲解",
    "text": "纯文字说明",
    "exercise": "练习/例题",
    "appendix": "附录/其他",
}


def f(latex, display=True):
    return {"latex": latex, "display": display}


def item(page, idx, section, stem, formulas=None, answer=None, answer_kind=None,
         notes="", confidence="high"):
    return {
        "page": page, "index": idx, "section": section, "stem": stem,
        "formulas": formulas or [], "answer": answer, "answer_kind": answer_kind,
        "notes": notes, "confidence": confidence,
    }


def page(pno, ptype, header=None, title=None, text_blocks=None, items=None,
         page_confidence="high", notes=""):
    return {
        "page": pno, "type": ptype, "header": header,
        "title": title or header,
        "text_blocks": text_blocks or [],
        "items": items or [],
        "page_confidence": page_confidence, "notes": notes,
    }


def _fmt(x):
    return ("$$ " + x["latex"] + " $$") if x["display"] else ("$" + x["latex"] + "$")


def render(pages, first, last, source="方程运算表1-102.pdf", total_pages=102,
           out_prefix=None, method=None, extra=None):
    pages = sorted(pages, key=lambda p: p["page"])
    pnos = [p["page"] for p in pages]
    assert pnos[0] == first and pnos[-1] == last, (pnos[0], pnos[-1], first, last)
    assert pnos == list(range(first, last + 1)), "页码必须连续且不缺页"

    items = [it for p in pages for it in p["items"]]
    formulas = [fm for it in items for fm in it["formulas"]]
    conf = {k: sum(1 for it in items if it["confidence"] == k) for k in ("high", "medium", "low")}

    data = {
        "source_file": source,
        "total_pages_in_pdf": total_pages,
        "sampled_pages": pnos,
        "generated_at": "2026-11-08",
        "method": method or "中文标签：PDF 内嵌文本层直取；手写公式：3× 渲染图（1786×2526）分区放大后视觉识别。",
        "conventions": {
            "formulas.latex": "统一 LaTeX；display=true 表示原图中独立成行的公式，false 表示嵌在文字/并列清单中的片段。",
            "answer_kind": "“答案”= 页面上印出的结论/解；“提示”= 解题步骤类提示；null = 无。",
            "confidence": "high=印刷体或清晰手写；medium=手写但可辨；low=笔画含混或被遮挡。",
            "unclear_char": "无法辨认的字符以 □ 占位，并在 notes 说明。"
        },
        "summary": {
            "pages": len(pages),
            "numbered_exercises": 0,
            "knowledge_items": len(items),
            "formulas": len(formulas),
            "confidence": conf,
        },
        "pages": pages,
    }
    if extra:
        data["extra"] = extra

    prefix = out_prefix or ("pages_%03d_%03d" % (first, last))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, prefix + ".json"), "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=2)

    md = []
    md.append("# 《方程运算表1-102》第 %d–%d 页识别（批次）\n\n" % (first, last))
    md.append("> 口径同 `sample_pages_001_006`：中文照原文，公式统一 LaTeX，display 区分独立/行内，看不清用 □ 并在备注说明。\n\n")
    md.append("---\n\n")
    for p in pages:
        md.append("## 第 %d 页 · %s\n\n" % (p["page"], TYPE_LABELS.get(p["type"], p["type"])))
        if p["header"]:
            md.append("**页眉/栏目**：%s\n\n" % p["header"])
        if p["title"] and p["title"] != p["header"]:
            md.append("**标题**：%s\n\n" % p["title"])
        if p["text_blocks"]:
            md.append("### 文字（照原文）\n\n")
            for b in p["text_blocks"]:
                for para in b.split("\n"):
                    if para.strip():
                        md.append(para + "\n\n")
        if p["items"]:
            md.append("### 条目\n\n")
            for it in p["items"]:
                md.append("#### %s · %s\n" % (it["index"], it["stem"]))
                md.append("- **位置**：%s\n" % it["section"])
                if it["formulas"]:
                    md.append("- **公式**：\n")
                    for x in it["formulas"]:
                        md.append("  - （%s）%s\n" % ("独立" if x["display"] else "行内", _fmt(x)))
                if it["answer"]:
                    md.append("- **%s**：%s\n" % (it["answer_kind"] or "答案", it["answer"]))
                if it["notes"]:
                    md.append("- **备注**：%s\n" % it["notes"])
                md.append("- **置信度**：%s\n\n" % it["confidence"])
        if p["notes"]:
            md.append("> 页级备注：%s\n\n" % p["notes"])
        md.append("---\n\n")

    md.append("## 本批统计\n")
    md.append("- 页码范围：%d–%d（%d 页）\n" % (first, last, len(pages)))
    md.append("- 条目：%d 条；公式：%d 条\n" % (len(items), len(formulas)))
    md.append("- 置信度：high %d / medium %d / low %d\n" % (conf["high"], conf["medium"], conf["low"]))
    if items:
        lows = [it["index"] + "（" + it["stem"] + "）" for it in items if it["confidence"] == "low"]
        if lows:
            md.append("- low 条目：\n")
            for x in lows:
                md.append("  - %s\n" % x)

    with open(os.path.join(OUT_DIR, prefix + ".md"), "w", encoding="utf-8") as fp:
        fp.write("".join(md))

    print("%s: pages %d-%d, items %d, formulas %d, conf %s" % (
        prefix, first, last, len(items), len(formulas), conf))
    return data
