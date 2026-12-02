# -*- coding: utf-8 -*-
"""生成《方程运算表_整理版.docx》。"""
import json, os, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from tex2uni import convert, seg_text

OUT = r"e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs"
DATA = os.path.join(OUT, "merged_dedup.json")
DOCX = os.path.join(OUT, "方程运算表_整理版.docx")

INK = RGBColor(0x1F, 0x23, 0x28)
GRAY = RGBColor(0x6B, 0x72, 0x80)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CJK_RE = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")

INLINE_SYMS = {
    "pm": "±", "mp": "∓", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "ne": "≠", "neq": "≠", "cdot": "·", "times": "×", "div": "÷",
    "infty": "∞", "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ",
    "Delta": "Δ", "theta": "θ", "lambda": "λ", "rho": "ρ", "varphi": "φ",
    "phi": "φ", "pi": "π", "sum": "∑", "in": "∈", "to": "→",
    "Rightarrow": "⇒", "iff": "⟺", "circ": "∘", "cdots": "⋯", "ldots": "…",
}


def _group(text, i):
    """从 i（应为 '{'）读一个成组内容，返回 (内容, 结束位置)。"""
    depth = 0
    j = i
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j], j + 1
        j += 1
    return text[i + 1:], len(text)


def inline_segs(text):
    """把题干/答案里的零散 LaTeX 片段转成带上下标的可读片段。"""
    text = (text or "").replace("$", "")
    out, buf = [], []

    def flush():
        if buf:
            out.append(("".join(buf), 0))
            del buf[:]

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\":
            j = i + 1
            while j < n and text[j].isalpha():
                j += 1
            cmd = text[i + 1:j]
            if cmd in ("frac", "dfrac", "tfrac"):
                if j < n and text[j] == "{":
                    a, k = _group(text, j)
                    b, k2 = _group(text, k) if k < n and text[k] == "{" else ("", k)
                    flush()
                    out.append(("(%s)/(%s)" % (a, b), 0))
                    i = k2
                    continue
            if cmd == "sqrt" and j < n and text[j] == "{":
                a, k = _group(text, j)
                flush()
                out.append(("√(%s)" % a, 0))
                i = k
                continue
            flush()
            out.append((INLINE_SYMS.get(cmd, cmd), 0))
            i = j
            continue
        if c in "^_":
            mode = 1 if c == "^" else 2
            j = i + 1
            if j < n and text[j] == "{":
                content, i = _group(text, j)
            elif j < n and text[j] == "(":
                k = text.find(")", j)
                if k == -1:
                    k = n - 1
                content, i = text[j:k + 1], k + 1
            else:
                k = j
                if k < n and text[k] in "+-":
                    k += 1
                if k < n and (text[k].isalnum() or text[k] in "()"):
                    k += 1
                content, i = text[j:k], k
            content = content.replace("{", "").replace("}", "")
            if not content:
                continue
            flush()
            if CJK_RE.search(content):
                out.append((content, 0))
            else:
                out.append((content, mode))
            continue
        if c in "{}":
            i += 1
            continue
        buf.append(c)
        i += 1
    flush()
    return [s for s in out if s[0]]

CHAPTERS = [
    (4, 5, "第 1 章　总纲：方程的分类与四个观察方向",
     "开头两页先把方程按“多项式方程／函数方程／超越方程／抽象函数方程／微分方程／差分方程”排成一张地图，并给出贯穿全书的四步观察法：看运算、看形式、看解、看解法。后面各章都是这张地图的逐块展开。"),
    (6, 7, "第 2 章　一元一次与一元二次：方程、函数与不等式",
     "从 kx+b=0 的解讲到 ax²+bx+c=0 的配方、判别式、韦达定理，再把同一对象换成函数图像与不等式来看。这一章确立了全书反复使用的套路：方程求零点、函数画图像、不等式判正负。"),
    (8, 11, "第 3 章　一元三次方程与三次函数",
     "先给出三次方程的换元降次（卡尔达诺思路），再转到三次函数：用一阶、二阶导确定对称中心与极值，用极值符号判断零点个数，最后用穿根法解三次不等式。"),
    (12, 15, "第 4 章　多项式因式分解与代数基本定理",
     "核心结论是“因式分解等价于解方程”。方法层面给出大除法、配凑法、十字相乘、整系数因式分解定理与常用乘法公式，并说明复数域与实数域两种分解形式。"),
    (16, 16, "第 5 章　多项式函数分析",
     "以 y=x⁴+6x²-4x+2 为例，演示“多次求导—画高阶导数图像—反推原函数图像”的完整流程，包括特值、对称性、符号表与极值下界。"),
    (17, 18, "第 6 章　二元一次方程组与二元一次不等式",
     "代入法与高斯消元给出解的公式，系数行列式判别唯一解、无穷多解与无解；再把方程组放到平面上，解释直线的交点、平行与重合，以及 Ax+By+C≥0 所表示的区域。"),
    (19, 20, "第 7 章　等价代换方程",
     "已知 x₁、x₂ 的某两个对称式，如何反求 x₁、x₂。五个例题覆盖“和与积”“平方和与积”“差与积”“平方和与和”“平方差与商”等组合，统一手法是消元后构造一元二次方程。"),
    (21, 25, "第 8 章　二次曲线与直线联立",
     "把“联立—消元—判别式—韦达定理”这套流程依次用在圆、椭圆、双曲线、抛物线上，并单独处理斜率不存在的情形；最后归纳一般二元二次方程的三种变换与八种简单形式。"),
    (26, 28, "第 9 章　绝对值方程与绝对值不等式",
     "绝对值问题的通用流程是“求零点—分区间—判大小”，不方便时改用图像模拟。本章从三角不等式出发，经两个例题与一个超纲例，落到两个函数比大小的图像解法。"),
    (29, 30, "第 10 章　含参绝对值压轴题（第 15 题）",
     "完整拆解一道含参绝对值零点题：先求内层二次式的判别式并分 −2≤a≤2、a>2、a<−2 三种情形，再在每种情形内排端点大小、画草图、数零点。这是全书步骤最细的一段。"),
    (31, 37, "第 11 章　分式方程与分式函数",
     "分式方程通过通分化为多项式方程；分式函数则通过求导、通分、拆分来分析单调性与图像。中间穿插分式拆分、渐近线与“命题人只考巧合结构”的说明，并以一道高考解析几何题收尾。"),
    (38, 39, "第 12 章　分式拆分（部分分式）",
     "给出四步法：大除法分出商式与余式、按因式类型设简单分式、通分比较系数、回代。随后的五个例子覆盖一次因式、重因式、二次不可约因式与假分式。"),
    (40, 46, "第 13 章　根式方程与根式函数",
     "根式方程靠“移项—平方—再平方”消根号，本章用它推出椭圆、双曲线、抛物线的标准方程；根式函数则先换元或平方，化为多项式比值后用导数分析，并用一道值域选择题演示换元与放缩。"),
    (47, 48, "第 14 章　基本初等函数、映射与反函数",
     "集中整理常函数、幂函数、指数函数、对数函数的图像与性质表，随后给出映射、一一映射、逆映射、逆运算与反函数的定义、性质与求法。"),
    (49, 49, "第 15 章　三角函数公式体系",
     "一页之内把三角比定义、特殊角、同角关系、诱导公式、和差角、辅助角、二倍角、半角与万能公式串成一条链，是后面三角方程与解三角形的公式库。"),
    (50, 52, "第 16 章　三角函数图像与性质",
     "逐条列出正弦、余弦、正切的定义域、值域、周期、奇偶性、单调区间与对称性，再说明 A、ω、φ 各自的作用与图像变换顺序。"),
    (53, 57, "第 17 章　三角方程、万能公式与解三角形",
     "万能公式把整系数三角方程化为多项式分式方程，本章给出三条等价路径（辅助角、二元二次方程组、半角代换）；末尾用一道解三角形题演示把周长化为单变量函数再求范围。"),
    (58, 59, "第 18 章　导数应用、零点定理与数值逼近",
     "先说明初等函数的连续可导性，再给出零点定理的三种条件与二分法、牛顿法、多项式拟合。这一章是后面处理超越方程的工具箱。"),
    (60, 70, "第 19 章　超越函数与超越方程",
     "超越方程分“巧合可解”与“不可解”两类：前者猜解后证唯一，后者用图像模拟锁定范围、用二分法逼近。随后逐个分析 xe^x、e^x/x、xlnx、lnx/x 及其平移伸缩形式，最后落到高考真题的完整求解。"),
    (71, 77, "第 20 章　二元函数分析与不等式",
     "把不等式问题统一看成“约束条件 + 目标函数”：用消元、参数化（圆、双曲线、椭圆）、基本不等式或拉格朗日乘子求范围。例题取自高考选择填空，覆盖 ab、√(2a)+√b、1/a+2/b、a²+b² 等目标式。"),
    (78, 78, "第 21 章　复数",
     "给出复数的实部虚部、共轭、模、四则运算与复平面表示，并用四道小题演示分母实数化的标准写法。"),
    (79, 79, "第 22 章　极坐标与参数方程",
     "两种新的坐标写法：极坐标用 ρ、θ 表示同一点，参数方程用一个参数 t 同时控制 x、y。本章给出直角坐标与极坐标的互换、直线的极坐标化，以及圆、椭圆、双曲线、抛物线的标准参数式。"),
    (80, 80, "第 23 章　参数方程消参",
     "六道例题演示“消去参数”的常用手法：代入、加减、相乘、平方和、解二次方程与整体代换。目标都是把 x=f(t)、y=g(t) 化成一条只含 x、y 的曲线方程。"),
    (81, 82, "第 24 章　条件极值：曲线上的点到直线的距离",
     "典型二元问题：约束是曲线方程，目标是点到直线距离。思路是先用参数方程把两个未知数并成一个 θ，再用辅助角、配方或求导求范围；圆、双曲线、抛物线三种约束各演示一遍。"),
    (83, 84, "第 25 章　函数图像的平移、伸缩与对称",
     "把图像变换统一写成“原式 → 新式”：左加右减、上加下减、横坐标收放取倒数、纵坐标乘倍数，以及关于 y 轴、x 轴、x=a 与点 (a,b) 的对称式。"),
    (85, 85, "第 26 章　奇偶性、对称性与周期性",
     "奇偶函数是两个对称特例；本章把“轴对称 f(a+x)=f(a−x)”“中心对称 f(a+x)+f(a−x)=2b”与周期推导连成一套：两条对称轴、两个对称中心、一轴一心各给出对应的最小正周期。"),
    (86, 87, "第 27 章　抽象函数方程：对应函数表与三角型",
     "先说明抽象函数与数列本质相同（取离散点即可互译），再列出常见函数方程与其对应函数（一次、指数、对数、幂函数），最后补上正弦、余弦、正切三条三角型方程。"),
    (88, 89, "第 28 章　抽象函数方程的解法：特值与待定系数",
     "两条可操作的路：一是代特值（0、1、y=0）逐步定值与递推，二是假设多项式形式用待定系数法比较系数。以 f(x+y)+f(x−y)=f(x)f(y) 与 f(x+y)=f(x)+f(y)+2xy+1 两个例题贯穿。"),
    (90, 91, "第 29 章　复合函数、对合与函数方程",
     "复合式 f(g(x))=h(x) 按“已知两个求第三个”分三种情形，用逆函数解出；形如 f(x)+f(g(x))=h(x) 的方程一般不可解，但当 g 满足 g(g(x))=x（对合）时可联立成二元一次方程组求解。"),
    (92, 93, "第 30 章　一阶差分方程（一）：等差、等比与拆分通解",
     "差分方程就是数列的递推式。先用累加法、累乘法解决等差与等比，再给出贯穿本章的核心手法：把 aₙ 拆成“通解 + 特解”，分别待定后合并、代初始值定常数。"),
    (94, 94, "第 31 章　由求和建立差分方程",
     "把 Sₙ 也看成一个数列，写出 Sₙ₊₁=Sₙ+aₙ₊₁，于是求和多了一道“解差分方程”的路径。本章用累加法与拆分法两种方式推出等差数列求和公式。"),
    (95, 95, "第 32 章　aₙ₊₁=q·aₙ+dn+p 的一般解法",
     "在一阶线性递推里加入一次项：q=1 时退化为上一章的等差型，q≠1 时特解取一次多项式，比较系数定出三个待定常数。"),
    (96, 96, "第 33 章　aₙ₊₁=aₙ+t·qⁿ 与错位相减",
     "等比求和的两条路：一是把 Sₙ 写成差分方程后拆分求解，二是经典的错位相减法。两者给出同一个公式，可互相验算。"),
    (97, 97, "第 34 章　aₙ₊₁=p·aₙ+t·qⁿ 与一阶线性差分方程",
     "最一般的一阶线性递推：按 p≠q 与 p=q 两种情形设不同的特解（Cqⁿ 与 Cnqⁿ），最后归纳出“所有 aₙ₊₁=p·aₙ+P(n) 型都可用此法求解”。"),
    (98, 98, "第 35 章　二阶线性差分方程",
     "aₙ₊₂+αaₙ₊₁+βaₙ=0 通过降阶拆成两个一阶方程，等价于解特征方程 λ²+αλ+β=0；两根给出通项 c₁pⁿ+c₂qⁿ，再代两个初始值定常数。末尾说明线性与非线性差分方程的分界。"),
    (99, 100, "第 36 章　非线性差分方程化线性",
     "高中只需掌握 a(n)a(n+1)+p·a(n)+q·a(n+1)+m=0 这一种：按 (p+q)² 与 4m 的大小分两支，分别化为“比值递推”与“倒数等差”，再用待定系数与特征根求出参数。"),
    (101, 102, "第 37 章　微分方程与“不等式转等式”",
     "超纲但常以“构造函数”形式出现：先用分离变量解出 f′(x)=f(x)、f′(x)+kf(x)=0 一类的微分方程，再把 f′±kf 型不等式转成等式、构造 F(x)=f(x)e^{kx} 等辅助函数，由 F 的单调性反推原不等式。"),
]

INTRO = (
    "这份文档整理自《方程运算表》（扫描稿，原书 102 页）的逐页识别结果。"
    "全 102 页均已识别，其中第 1–3 页为封面、前言与二维码页，没有知识点；"
    "其余 99 页（P4–P102）共录出 %d 条知识点，去重后保留 %d 条，按主题重新编排为 %d 章。"
)

READ_GUIDE = [
    "编号即出处：P34-02 表示原书第 34 页第 2 条；若该条合并了其他页的重复讲解，会在编号后标注“另见 P…”.",
    "公式已改为可读的线性写法：分式写成 (分子)/(分母)，根号写成 √(…)，上下标用 Word 的上标下标，不再出现 LaTeX 源码。",
    "正文按主题编排，不按页码罗列；同一知识点只出现一次，重复讲解的页码归入该条。",
    "笔画含混、被二维码遮挡或原稿自相矛盾的条目，统一列在附录 A，正文不夹注，以免打断阅读。",
]


def set_run_font(run, name="Times New Roman", east="宋体", size=10.5,
                 bold=False, color=INK, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:ascii"), name)
    rf.set(qn("w:hAnsi"), name)
    rf.set(qn("w:eastAsia"), east)


def add_segments(par, segs, size=10.5, color=INK, name="Cambria Math",
                 force_bold=False):
    for text, mode in segs:
        r = par.add_run(text)
        cjk = bool(CJK_RE.search(text))
        set_run_font(r, name=name, size=size, bold=force_bold, color=color,
                     )
        # 上下标里的中文（如“极大”“通解”）按正常字号排在基线上，避免过小难辨
        if mode == 1 and not cjk:
            r.font.superscript = True
        elif mode == 2 and not cjk:
            r.font.subscript = True


def shade(par, hexcolor):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    pPr.append(shd)


def para_border_bottom(par, color="D8DEE9", size=6):
    pPr = par._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    pPr.append(pbdr)


def para_border_top(par, color="1F4E79", size=8):
    pPr = par._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")
    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), str(size))
    top.set(qn("w:space"), "8")
    top.set(qn("w:color"), color)
    pbdr.append(top)
    pPr.append(pbdr)


def set_table_borders(table, color="D8DEE9", sz=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def table_no_split(table, repeat_header=False):
    """行内不断页；可选重复首行作表头。"""
    for ri, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if ri == 0 and repeat_header:
            hdr = OxmlElement("w:tblHeader")
            hdr.set(qn("w:val"), "true")
            trPr.append(hdr)


def set_col_widths(table, widths):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for row in table.rows:
        for idx, w in enumerate(widths):
            if idx < len(row.cells):
                row.cells[idx].width = w


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("— ")
    set_run_font(r, size=9, color=GRAY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run_el = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    run_el.append(t)
    fld.append(run_el)
    p._p.append(fld)
    r2 = p.add_run(" —")
    set_run_font(r2, size=9, color=GRAY)


def build():
    data = json.load(open(DATA, encoding="utf-8"))
    items = data["items"]
    stats = data["stats"]

    doc = Document()
    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.paragraph_format.line_spacing = 1.45
    normal.paragraph_format.space_after = Pt(3)

    for name, size in (("Heading 1", 16), ("Heading 2", 12.5), ("Heading 3", 11)):
        st = doc.styles[name]
        st.font.name = "Microsoft YaHei"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = ACCENT
        st.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 9)
        st.paragraph_format.space_after = Pt(6)

    add_page_number_footer(sec)

    # ---------- 封面区 ----------
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(40)
    r = p.add_run("方程运算表　整理版")
    set_run_font(r, name="微软雅黑", east="微软雅黑", size=26, bold=True, color=ACCENT)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("扫描稿识别结果 · 去重合并 · 主题重排")
    set_run_font(r, name="微软雅黑", east="微软雅黑", size=12, color=GRAY)
    p.paragraph_format.space_after = Pt(18)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("覆盖第 1–102 页　·　%d 条知识点　·　%d 条公式　·　去重 %d 条"
                  % (stats["items"], stats["formulas"], stats["removed"]))
    set_run_font(r, name="等线", east="等线", size=11, color=INK)
    para_border_bottom(p, "1F4E79", 10)

    # ---------- 说明 ----------
    doc.add_paragraph("一、这份材料是什么", style="Heading 1")
    p = doc.add_paragraph()
    r = p.add_run(INTRO % (data["dedup"]["raw_items"], stats["items"],
                           len(CHAPTERS)))
    set_run_font(r, size=10.5)
    p.paragraph_format.first_line_indent = Cm(0.74)

    p = doc.add_paragraph()
    r = p.add_run(
        "识别共得到 %d 条知识点。按“规范化后的公式符号串 + 题干要点”逐条比对，"
        "把同一知识点在同一页重复出现、或跨页重复讲解的合并为一条，保留最早出现的页码，"
        "共去掉 %d 条重复（%d 组），最终保留 %d 条，含公式 %d 条。"
        "只是相似而实质不同的内容——如 Δ>0／Δ=0／Δ<0 三个分支、不同例题、椭圆与双曲线各自的联立式——均按原样分开保留。"
        % (data["dedup"]["raw_items"], stats["removed"],
           data["dedup"]["groups"], stats["items"], stats["formulas"])
    )
    set_run_font(r, size=10.5)
    p.paragraph_format.first_line_indent = Cm(0.74)

    doc.add_paragraph("怎么读这份文档", style="Heading 2")
    for line in READ_GUIDE:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(line)
        set_run_font(r, size=10.5)

    # ---------- 目录 ----------
    doc.add_page_break()
    doc.add_paragraph("内容结构（括注为原书页码）", style="Heading 1")
    toc = [(t, a, b) for a, b, t, _ in CHAPTERS]
    toc += [("附录 A　不确定条目与分歧记录", None, None),
            ("附录 B　统计与覆盖范围", None, None),
            ("附录 C　去重记录", None, None)]
    for title, pg1, pg2 in toc:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.left_indent = Cm(0.3)
        r = p.add_run(title)
        set_run_font(r, name="等线", east="等线", size=10)
        if pg1:
            note = "　（P%d–P%d）" % (pg1, pg2) if pg2 != pg1 else "　（P%d）" % pg1
            r2 = p.add_run(note)
            set_run_font(r2, size=9.5, color=GRAY)

    # ---------- 正文 ----------
    def chapter_of(page):
        for i, (a, b, title, intro) in enumerate(CHAPTERS):
            if a <= page <= b:
                return i, title, intro
        return None, None, None

    doc.add_page_break()
    current_ch = None
    current_root = None
    sub_no = 0
    for it in items:
        ci, title, intro = chapter_of(it["page"])
        if ci != current_ch:
            h = doc.add_paragraph(title, style="Heading 1")
            h.paragraph_format.space_before = Pt(26 if current_ch is not None else 4)
            h.paragraph_format.keep_with_next = True
            para_border_top(h, "C9D6E4", 6)
            p = doc.add_paragraph()
            r = p.add_run(intro)
            set_run_font(r, size=10, color=GRAY)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.keep_with_next = True
            current_ch = ci
            current_root = None
            sub_no = 0

        root = (it.get("section") or "").split(" > ")[0].strip() or "其他"
        if root != current_root:
            sub_no += 1
            h2 = doc.add_paragraph(style="Heading 2")
            r = h2.add_run("%d.%d　" % (ci + 1, sub_no))
            set_run_font(r, name="微软雅黑", east="微软雅黑", size=12.5,
                         bold=True, color=ACCENT)
            add_segments(h2, inline_segs(root), size=12.5, color=ACCENT,
                         name="微软雅黑", force_bold=True)
            current_root = root

        # 条目首行
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(it["index"])
        set_run_font(r, name="Consolas", size=9.5, bold=True, color=ACCENT)
        if it.get("merged_indexes"):
            r = p.add_run("　另见 " + "、".join(it["merged_indexes"]))
            set_run_font(r, size=8.5, color=GRAY)
        stem = (it.get("stem") or "").replace("\n", " ").strip()
        r = p.add_run("　")
        set_run_font(r, size=10.5)
        add_segments(p, inline_segs(stem), size=10.5, name="Times New Roman",
                     force_bold=True)

        # 公式
        for f in it["formulas"]:
            raw = f.get("latex", "")
            if not raw.strip():
                continue
            for unit in convert(raw):
                if unit["kind"] == "lines":
                    lines = unit["lines"]
                    for li, line in enumerate(lines):
                        fp = doc.add_paragraph()
                        fp.paragraph_format.left_indent = Cm(0.8)
                        fp.paragraph_format.space_after = Pt(1)
                        fp.paragraph_format.line_spacing = 1.3
                        if li < len(lines) - 1:
                            fp.paragraph_format.keep_with_next = True
                        add_segments(fp, line)
                else:
                    rows = unit["rows"]
                    ncol = max(sum(sp for _, sp in row) for row in rows)
                    table = doc.add_table(rows=len(rows), cols=ncol)
                    table.alignment = WD_TABLE_ALIGNMENT.LEFT
                    set_table_borders(table, "D8DEE9", 4)
                    for ri, row in enumerate(rows):
                        ci_cur = 0
                        for segs, span in row:
                            if ci_cur >= ncol:
                                break
                            cell = table.cell(ri, ci_cur)
                            if span > 1 and ci_cur + span <= ncol:
                                cell = cell.merge(table.cell(ri, ci_cur + span - 1))
                            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                            cp = cell.paragraphs[0]
                            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            cp.paragraph_format.space_after = Pt(0)
                            cp.paragraph_format.line_spacing = 1.1
                            add_segments(cp, segs, size=9.5)
                            ci_cur += span
                    table_no_split(table, repeat_header=len(rows) > 1)
                    sp = doc.add_paragraph()
                    sp.paragraph_format.space_after = Pt(2)

        if it.get("answer"):
            ap = doc.add_paragraph()
            ap.paragraph_format.left_indent = Cm(0.8)
            ap.paragraph_format.space_before = Pt(2)
            ap.paragraph_format.space_after = Pt(4)
            label = "提示：" if it.get("answer_kind") == "提示" else "答："
            r = ap.add_run(label)
            set_run_font(r, name="等线", east="等线", size=10, bold=True,
                         color=RGBColor(0x0B, 0x6E, 0x4F))
            ans = it["answer"].replace("\n", " ").strip()
            add_segments(ap, inline_segs(ans), size=10,
                         color=RGBColor(0x11, 0x3A, 0x2E), name="Times New Roman")

    # ---------- 附录 A ----------
    doc.add_page_break()
    doc.add_paragraph("附录 A　不确定条目与分歧记录", style="Heading 1")
    p = doc.add_paragraph()
    r = p.add_run("以下条目笔画含混、被二维码遮挡，或原稿前后写法不一致。正文照录可见内容，疑点集中列在这里，按页码排序。")
    set_run_font(r, size=10, color=GRAY)

    lows = [it for it in items if it["confidence"] == "low"]
    low_pages = {}
    for it in lows:
        low_pages.setdefault(it["page"], 0)
        low_pages[it["page"]] += 1

    conflicts = [
        ("P6-08", 6, "两根和积的变形：P6 印作 m³-3mn，P19 同一条写作 m(m²-n)（其括号内为 (x₁+x₂)²-x₁x₂），两者不等价，后者疑为原稿笔误，正文两条并存。"),
        ("P100-01 / P100-02", 100, "“倒数等差”一步中的常数 α 被识别成 a（如 1/(aₙ₊₁+α) 写成 1/(aₙ₊₁+a)），与数列项 aₙ 同形，易混；此处按识别原样排印，读者需按上下文当作参数 α 理解。"),
        ("P100-05", 100, "归一化对照出的参数同样记作 a、d（-(α-1/d)=p、-(α+1/d)=q、α²=m），末行结论 a²=m 的字母含义需对照原书确认。"),
    ]

    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_borders(table, "D8DEE9", 4)
    hdr = table.rows[0].cells
    for i, t in enumerate(("编号", "页码", "疑点")):
        cp = hdr[i].paragraphs[0]
        r = cp.add_run(t)
        set_run_font(r, name="等线", east="等线", size=9.5, bold=True, color=ACCENT)

    def add_row(idx, page, note):
        cells = table.add_row().cells
        r = cells[0].paragraphs[0].add_run(idx)
        set_run_font(r, name="Consolas", size=9, color=ACCENT)
        r = cells[1].paragraphs[0].add_run("P%d" % page)
        set_run_font(r, size=9)
        note = re.sub(r"\s+", " ", note or "").strip()
        if len(note) > 150:
            note = note[:150] + "…"
        add_segments(cells[2].paragraphs[0], inline_segs(note), size=9,
                     name="Times New Roman")

    for idx, page, note in conflicts:
        add_row(idx, page, note)
    for it in lows:
        add_row(it["index"], it["page"], it.get("notes") or "（未附说明）")
    table_no_split(table, repeat_header=True)
    set_col_widths(table, [Cm(2.4), Cm(1.5), Cm(12.5)])

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    total_low = len(lows) + len(conflicts)
    r = p.add_run("合计 %d 条：低置信度 %d 条，另有 %d 条为原稿写法分歧。分布较集中的页码：%s。"
                  % (total_low, len(lows), len(conflicts),
                     "、".join("P%d（%d 条）" % (k, v) for k, v in
                              sorted(low_pages.items(), key=lambda x: -x[1])[:5])))
    set_run_font(r, size=9.5, color=GRAY)

    # ---------- 附录 B ----------
    doc.add_page_break()
    doc.add_paragraph("附录 B　统计与覆盖范围", style="Heading 1")

    rows = [
        ("原书总页数", "102 页"),
        ("已识别页数", "102 页（第 1–102 页，全部覆盖）"),
        ("其中无知识点页", "第 1–3 页（封面、前言、二维码）"),
        ("识别条目", "%d 条" % (stats["items"] + stats["removed"])),
        ("去重后条目", "%d 条" % stats["items"]),
        ("去重数量", "%d 条（%d 组）" % (stats["removed"], data["dedup"]["groups"])),
        ("公式总数", "%d 条" % stats["formulas"]),
        ("置信度分布", "high %d ／ medium %d ／ low %d"
         % (stats["confidence"]["high"], stats["confidence"]["medium"],
            stats["confidence"]["low"])),
        ("去重分布", "；".join("第 %s 页 %d 条" % (b["pages"], b["removed"])
                            for b in data["dedup"]["removed_by_page_band"])),
        ("未覆盖", "无（第 1–102 页均已识别并入）"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_borders(table, "D8DEE9", 4)
    for k, v in rows:
        cells = table.add_row().cells
        r = cells[0].paragraphs[0].add_run(k)
        set_run_font(r, size=9.5, bold=True)
        r = cells[1].paragraphs[0].add_run(v)
        set_run_font(r, size=9.5)
    set_col_widths(table, [Cm(4.6), Cm(11.8)])

    doc.add_paragraph("去重原则", style="Heading 2")
    for line in [
        "规范化：去空格、全角半角统一、\\dfrac 与 \\frac 视为同一写法、去掉 \\left/\\right 等纯排版命令后，比较公式符号串。",
        "判定：公式串实质相同且题干指向同一知识点，才视为重复；同页重复与跨页重讲都合并，保留最早出现的页码。",
        "不合并：同一知识点的不同分支（如 Δ>0 / Δ=0 / Δ<0）、不同例题与不同对象（椭圆与双曲线、sin 与 cos）一律分开保留。",
        "合并方式：公式取并集（去掉完全重复的公式），结论与备注累加，置信度取各条中最高者。",
    ]:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(line)
        set_run_font(r, size=9.5)

    doc.add_paragraph("附录 C　去重记录", style="Heading 1")
    p = doc.add_paragraph()
    r = p.add_run("下表列出 %d 组合并：保留条为正文中保留的条目，并入条为被合并的重复讲解。" % data["dedup"]["groups"])
    set_run_font(r, size=10, color=GRAY)

    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_borders(table, "D8DEE9", 4)
    for i, t in enumerate(("保留条目", "并入条目", "合并理由")):
        r = table.rows[0].cells[i].paragraphs[0].add_run(t)
        set_run_font(r, name="等线", east="等线", size=9.5, bold=True, color=ACCENT)
    for it in items:
        if not it.get("dedup_reason"):
            continue
        cells = table.add_row().cells
        r = cells[0].paragraphs[0].add_run("%s（P%d）" % (it["index"], it["page"]))
        set_run_font(r, name="Consolas", size=9, color=ACCENT)
        r = cells[1].paragraphs[0].add_run("、".join(it["merged_indexes"]))
        set_run_font(r, name="Consolas", size=9)
        add_segments(cells[2].paragraphs[0], inline_segs(it["dedup_reason"]),
                     size=8.5, name="Times New Roman")
    table_no_split(table, repeat_header=True)
    set_col_widths(table, [Cm(3.6), Cm(4.6), Cm(8.2)])

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("说明：本文件由 tools/extracted 下的 14 个分批识别结果合并生成，未改动原始批次文件，也未改动 src 与 数理斩 1.2.0.html。")
    set_run_font(r, size=9, color=GRAY)

    doc.save(DOCX)
    print("saved", DOCX)
    print("paragraphs", len(doc.paragraphs), "tables", len(doc.tables))


if __name__ == "__main__":
    build()
