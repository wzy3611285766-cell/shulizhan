# 批量识别作业指南（第 7–102 页）

## 目标
把 `pdf_pages/pNNN.png`（3× 渲染，1786×2526）中的手写公式与中文，按已验收的字段与颗粒度，整理成批次 JSON + MD。

## 先读三个文件（必读）
1. `tools/extracted/sample_pages_001_006.json` —— 字段、命名、confidence 用法。
2. `tools/extracted/sample_pages_001_006.md` —— 人类可读格式。
3. `.workbuddy/batch_common.py` —— `f() / item() / page() / render()` 的签名。

## 每页作业流程
1. 先取印刷体文字层（比看图更准）：
   ```
   python -c "import pymupdf; d=pymupdf.open(r'方程运算表1-102.pdf'); print(d[<页号-1>].get_text())"
   ```
   文字层可能为空或顺序错乱，按版面阅读顺序重排后再用。
2. `Read` 整页图 `pdf_pages/pNNN.png`，判断版面类型：
   - `content` 分类讲解（公式 + 坐标系/抛物线/箭头标注）
   - `mindmap` 总览/结构图（大括号、方框、树形）
   - `text` 纯文字说明
   - `promo` 广告/二维码页
   - `appendix` 其他
3. 小字或手写密集处，裁切放大再读（临时图放 `.workbuddy/tmp_<范围>/`，完工删除）：
   ```
   python -c "from PIL import Image; im=Image.open('pdf_pages/p007.png').crop((0,800,1786,1300)); im=im.resize((im.width*2,im.height*2),Image.LANCZOS); im.save('.workbuddy/tmp_7/zone1.png')"
   ```
   建议按 3 条横带（0–842–1684–2526）初读，再按行精读。
4. 写入批次模块（见下），运行 runner，检查输出。

## 内容规则
- 中文照原文录入：不改写、不补全、不合并同义句、不解题。原文错别字/重复段落照录。
- 公式一律 LaTeX。`display=True` 表示原图独立成行；`False` 表示嵌在句中或并列清单里。
- 页面印出的结论/解 → `answer`，`answer_kind="答案"`；步骤类提示（如“求零点”“判大小”“分区间”）→ `answer_kind="提示"`，放 `notes` 或 `answer`。
- 一个字看不清 → `□`，并在 `notes` 写明“□ 处不可辨”。
- 二维码/贴图遮挡公式 → 按可见部分录，`confidence="low"`，notes 写“被二维码遮挡，末端不可见”。
- 不硬造条目：纯广告/纯说明页可以 `items=[]`，用 `text_blocks` 记录原文。
- 不强行“一题一行”：结构图按知识点块切（如“一元二次 > 配方”“一元二次 > 判别式”），一个块一条 item。
- 小节编号（如原书印的“9.一元三次函数”“4.一元二次多项式因式分解”）写进 `section` 或 `stem`，保持原编号。
- 每条 item 必须带 `page`、`index`（`P<页号>-<两位序号>`，页内从 01 递增）、`section`、`stem`、`formulas`、`answer`、`answer_kind`、`notes`、`confidence`。

## confidence 判据
- `high`：印刷体，或清晰、结构完整的手写公式。
- `medium`：手写但可辨；或有 1 个字母/符号靠上下文判断（在 notes 说明）。
- `low`：笔画连写难以逐字确认、被遮挡、或整段是草图/标注。存疑就标 low，不要卡住。

## 批次模块模板
文件：`.workbuddy/batches/bXXX_YYY.py`
```python
from batch_common import f, item, page

PREFIX = "pages_007_018"

PAGES = [
    page(7, "content", header="一元二次函数 / 一元二次不等式", items=[
        item(7, "P7-01", "一元二次函数", "一元二次函数 y=ax²+bx+c",
             [f(r"y=ax^2+bx+c"), f(r"y'=2ax+b")],
             notes="右侧手写标注：开口方向看 a、对称轴 x=-b/(2a)、顶点 (-b/(2a),(4ac-b²)/(4a))、截距 c。",
             confidence="medium"),
    ]),
    page(8, "content", header="...", text_blocks=[...], items=[...]),
    # ... 页码连续，不得缺页
]
```
- LaTeX 用 Python 原生字符串 `r"..."`，反斜杠不要重复转义。
- 元组/列表换行随意，但 `PAGES` 必须覆盖 first..last 每一页（验证会断言）。

## 运行与自检
```
python .workbuddy/run_batch.py <first> <last> .workbuddy/batches/bXXX_YYY.py
```
- 成功会打印 `pages first-last, items N, formulas M, conf {...}`。
- 再读一遍生成的 `.md` 头部与尾部，确认：页码连续、没有空页、low 条目都写了原因。
- 只允许产出 `tools/extracted/pages_XXX_YYY.json` 与同名 `.md`；不要动 `src/`、`数理斩1.2.0.html`、`pdf_pages/`、其他批次文件。

## 汇报要求（回给主线程）
用不超过 12 行说明：页码范围、条目数、公式数、low 条目清单（编号+一句原因）、本批 2–3 个判断难点（例如“手写 2 与 z 难分”“括号跨行”）。
