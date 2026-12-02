# -*- coding: utf-8 -*-
"""生成 tools/extracted/sample_pages_001_006.json 与 .md（第1-6页样本）"""
import json, os

OUT_DIR = r'e:/MovedFromC/workbuddyE/数理斩/tools/extracted'

P2_TEXT = """前言：
各位家长、同学大家好
简单介绍一下自己，我叫梦言，高考数学146，665分提前批进入香港中文大学，作为一名数学和物理的双科目老师，我出的课程从初升高到高中再到大学和竞赛以及考研内容。我的课程每年保底有30人进到清华和北大，考研去到985/211院校的同学每年会向我报喜。目前很多数学教师来和我学习高中数学，学如何教好孩子。所以我和大家平时见过的高中老师，讲的内容本质不同。
市面上很少有老师系统总结方程表，部分老师也不重视方程运算。但方程运算等同于知识吸收速度。孩子方程熟练，自然听课速度快。平时听课能跟上，下课做练习题轻松，也就不用再去补课班补课。市面上很少有老师系统总结方程表，部分老师也不重视方程运算。但方程运算等同于知识吸收速度。孩子方程熟练，自然听课速度快。平时听课能跟上，下课做练习题轻松，也就不用再去补课班补课。这个道理说起来轻松简单，但是不会有老师为孩子真正的去总结从初中开始到高中结束的全部方程内容。所以这份方程表是我多年计算总结的全部内容，不管你是怎么拿到手的，它都格外的珍贵。不要用价格去定义他的价值。
方程表如何使用：
方程表当中，孩子觉得很简单的方程，可以默写一遍。孩子完全没学过的方程，可以暂时跳过。孩子感觉能学会的方程，可以抄写三遍。
孩子实在看不懂可以直接问助教老师找课（梦言通解私教营），课程中我详细推导了所有方程运算。孩子对于方程运算每个人的弱点和算理的学习都是个性化的，如果不能自学，就请不要浪费时间咨询老师如何一对一诊断问题
高考数学的四种能力：
平时的数学老师只会告诉你，学不明白，就补课补基础知识，分数有瓶颈，就多刷题。
但实际高考数学学习有四项能力。方程运算、基础知识、分析方法，应试能力四项能力是递进关系。数学的学习应该是先掌握方程运算，再学习基础知识，掌握分析方法，最后刷题积累应试能力。孩子学不明白数学往往是弄反了数学学习的顺序，或者缺少某个数学环节。只要孩子补上了每个环节，就会很快的提升。
方程运算是数学学习的根本，如果孩子高中数学上课听不懂，听的慢，需要补课，一定要先补代数函数方程这两个大块是决定孩子学习速度的运算工具。分析方法是数学做题的根本，如果孩子刷题刷不明白，一定要先学分析方法。
我的课程：
我所有的课程就是按照方程运算、基础知识、分析方法、习题实战的方式设计的。
数学通解私教营：梦言和助教老师团队全程跟进以培养孩子自己的学习节奏为主。通过考试知道孩子本身弱点，做针对性的一对一学习，先补速度再补弱，最后做拔高。而很多基础好的孩子要拼的也是自己的节奏能否领先学校，以便拉长最后高考综合内容的总训练时间。培养同学高考数学的更高上限。
如果各位家长同学有需要可以联系我们的助教老师，了解课程。
你想让你的孩子真的学明白数学，现在就让他从方程运算练起，我可以很明确的说，你想让孩子数学翻盘，这是必须要学的内容，孩子如果知识机械的拉时长，会学的又累又痛苦。效率是永远涨不上去的，一定要从根源上去改孩子的学习路径。"""

P3_TEXT = """右侧助教老师二维码
咨询课程内容

方程运算表使用方式：
全程参考梦言的方程运算表，抄写方程运算表目录，背诵目录，并且流利的复述目录，按照方程运算表的目录顺序整理方程，会的方程记到笔记本当中，不会的方程抄写三遍整理到笔记本当中，实在不会的暂时跳过，写一本属于自己的简化版运算表。写出第一个版本，命名为1.0版本，在接下来的学习中，做题使用到运算时，查表，遇到考试不会的运算时，查表，遇到新的运算总结到方程运算表当中。不断迭代2.0版本，3.0版本。考试之前翻看即可。
写方程运算表的同时，观看梦言课程，课程详细讲述了各类方程的求解方法，同学可以总结求解方法。"""

def f(latex, display=True):
    return {"latex": latex, "display": display}

def item(page, idx, section, stem, formulas, answer=None, answer_kind=None, notes="", confidence="high"):
    return {
        "page": page, "index": idx, "section": section, "stem": stem,
        "formulas": formulas, "answer": answer, "answer_kind": answer_kind,
        "notes": notes, "confidence": confidence,
    }

# ---------------- 第4页 ----------------
p4_items = [
    item(4, "P4-01", "代数方程 > 多项式方程", "一元一次", [f(r"kx+b=0")],
         notes="总览图左列为分类，中列为方程形式，右列为例子。"),
    item(4, "P4-02", "代数方程 > 多项式方程", "一元二次", [f(r"ax^2+bx+c=0")]),
    item(4, "P4-03", "代数方程 > 多项式方程", "一元高次",
         [f(r"a_n x^n+a_{n-1}x^{n-1}+\cdots+a_1 x+a_0=0")],
         notes="原图以 a_n、a_{n-1} 表示系数；右列例子：(a+b)^n、(a+b+c)^n（见 P4-04）。"),
    item(4, "P4-04", "代数方程 > 多项式方程 > 一元高次（例子）", "一元高次的例子",
         [f(r"(a+b)^n"), f(r"(a+b+c)^n")],
         notes="属于图中“例子”列，非独立方程。"),
    item(4, "P4-05", "代数方程 > 多项式方程", "二元一次",
         [f(r"\begin{cases} a_{11}x+a_{12}y=b_1 \\ a_{21}x+a_{22}y=b_2 \end{cases}"),
          f(r"Ax+By+C=0")],
         notes="第二式为该类的直线一般式例子。下标写法为手写 a_{11}、a_{12} 等。"),
    item(4, "P4-06", "代数方程 > 多项式方程", "二元二次 / 等价代换方程",
         [f(r"\{x_1+x_2,\ x_1x_2,\ x_1^2\pm x_2^2,\ x_1/x_2\}\ \text{任取两个}\ \Rightarrow\ \{x_1,\ x_2\}",
            False),
          f(r"\begin{cases} \dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1 \\[4pt] y=kx+h \end{cases}"),
          f(r"\begin{cases} \dfrac{x^2}{a^2}-\dfrac{y^2}{b^2} \\[4pt] x=ty+m \end{cases}"),
          f(r"Ax^2+Bxy+Cy^2+Dx+Ey+F=0")],
         notes="“任取两个”为手写中文夹在公式中，按原样保留；箭头符号写法近似 ⇒/⇔，存疑。第二组只写了双曲线左端，未写 =1。y=kx+h 的 h 与 x=ty+m 的 m 为手写字母。",
         confidence="medium"),
    item(4, "P4-07", "代数方程", "绝对值方程",
         [f(r"y=|x+1|-|x+3|"),
          f(r"|x^2-2x+3|+|x^2-4|=2"),
          f(r"||a|-|b||\le|a\pm b|\le|a|+|b|")]),
    item(4, "P4-08", "代数方程", "分式方程",
         [f(r"y=x\pm\dfrac{1}{x}"),
          f(r"y=\dfrac{t^3-2t^2+3t-4}{(t-1)(t^2+1)}"),
          f(r"\dfrac{2t}{1+t^2}-3\dfrac{1-t^2}{1+t^2}+t=2")],
         notes="第三式中间的 3 与分式相乘，按“-3·(1-t²)/(1+t²)”录入；t 为正切半角代换参数。"),
    item(4, "P4-09", "代数方程", "根式方程",
         [f(r"y=\sqrt{1-x^2}+\lambda"),
          f(r"\sqrt{(a-c)^2+y^2}+\sqrt{(x+c)^2+y^2}=2a"),
          f(r"y=\dfrac{1+t}{\sqrt{t^2+3t+2}}"),
          f(r"\sqrt{x^2-2x+3}+\sqrt{x+4}=3")],
         notes="第二式两个根号内分别为 (a-c)² 与 (x+c)²，字母 a/x 不一致，按原图照录，疑为手写笔误。",
         confidence="medium"),
    item(4, "P4-10", "函数方程 > 六种初等函数", "常函数 / 幂函数 / 指数函数 / 对数函数 / 三角函数",
         [f(r"y=c"), f(r"y=x^a"), f(r"y=a^x"), f(r"y=\log_a x"),
          f(r"y=\sin x,\quad y=\cos x,\quad y=\tan x")],
         notes="“六种初等函数”含反三角函数（见 P4-11）。"),
    item(4, "P4-11", "函数方程 > 六种初等函数（例子）", "三角函数的例子",
         [f(r"\sin x=\cos\left(3x+\dfrac{\pi}{6}\right)"),
          f(r"\sin A=\sin B"),
          f(r"\sin(wx+\varphi)=1")],
         notes="属“例子”列。φ 手写形似 f。"),
    item(4, "P4-12", "函数方程 > 六种初等函数", "反三角函数（超纲内容）",
         [f(r"y=\sin^{-1}x,\quad y=\cos^{-1}x,\quad y=\tan^{-1}x")],
         notes="原图把 -1 写在函数名右上角，按反三角函数记号录入。"),
    item(4, "P4-13", "超越函数 / 超越方程", "超越方程（无法转化成多项式的方程）",
         [f(r"x e^x,\quad \dfrac{e^x}{x},\quad x\ln x,\quad \dfrac{\ln x}{x}"),
          f(r"e^x+x"),
          f(r"e^x,\quad \ln x,\quad \sin x,\quad \cos x,\quad \tan x"),
          f(r"x^2,\quad x,\quad \dfrac{1}{x}")],
         notes="原图是三个方框内的函数清单相加，表示“由这些函数组合而成”，并非一个等式；第一框下方另写 e^x+x。方框内各项为并列，非乘法。",
         confidence="medium"),
    item(4, "P4-14", "超越函数 / 超越方程", "二元函数分析（超纲内容）",
         [], notes="仅有分类文字，未写公式。"),
    item(4, "P4-15", "超越函数 / 超越方程", "参数方程 极坐标方程",
         [f(r"\begin{cases} x=f(t) \\ y=g(t) \end{cases}"),
          f(r"\begin{cases} x=\rho\cos\theta \\ y=\rho\sin\theta \end{cases}")]),
    item(4, "P4-16", "代数方程", "复数方程",
         [f(r"z=a+bi"), f(r"\dfrac{z}{z-1}=i")],
         notes="手写的 z 带一撇/斜杠以区别数字 2，图中分子分母的 z 均有此笔画，按 z（非共轭 z̄）录入。",
         confidence="medium"),
]

# ---------------- 第5页 ----------------
p5_items = [
    item(5, "P5-01", "抽象函数方程 > 函数性质方程", "函数性质方程",
         [f(r"f(x)=f(-x)"), f(r"f(x)+f(-x)=0"),
          f(r"f(a-x)=f(a+x)"), f(r"f(a-x)+f(a+x)=2b"),
          f(r"f(x+T)=f(x)"), f(r"A f(wx+\varphi)+b")],
         notes="最后一项开头的 A 为大写手写体；φ 手写形似 f，按常用记号录为 φ。"),
    item(5, "P5-02", "抽象函数方程 > 抽象函数方程（超纲内容）", "抽象函数方程（超纲内容）",
         [f(r"f(x+y)=f(x)+f(y)"), f(r"f(xy)=f(x)+f(y)"),
          f(r"f(x+y)=f(x)f(y)"), f(r"f(xy)=f(x)f(y)"),
          f(r"f(a-x)=x+f(a+x)"), f(r"2f(x)+f\left(\dfrac{1}{x}\right)=3x"),
          f(r"f\left(x-\dfrac{1}{x}\right)=x^2+\dfrac{1}{x^2}")],
         notes="第三行 f(a-x)=x+f(a+x) 中的 x 写法较小且位置偏低，按 x 录，存疑。",
         confidence="medium"),
    item(5, "P5-03", "微分方程（超纲内容）", "微分方程（超纲内容）",
         [f(r"x f'(x)+k f(x)"), f(r"f(x)+k f'(x)")],
         notes="原图只写了两段表达式（无等号），不是完整方程；撇号为手写小撇，位置按 f'(x) 录，存疑。",
         confidence="low"),
    item(5, "P5-04", "数列方程 差分方程", "数列方程 差分方程",
         [], notes="仅有分类文字，未写公式。"),
    item(5, "P5-05", "正文（说明）", "解方程方法的四个方向", [],
         answer=None,
         notes="正文照录：解方程方法大体分成四个方向，四个方向基本可以用到研究生，方程运算，数值逼近，图像模拟，算法优化。后文分别解释：方程运算（已知的可解方程，解存在唯一，通过代数运算体系、导数运算体系得到解）；数值求解（数值方法估算或逼近，例如二分法、牛顿法）；图像模拟（描点画图或多多项式拟合，也可用 desmo、geogebra）；算法优化（有限时间与算力下求更优解，画流程图并优化计算顺序、自由度、复杂程度）。"),
    item(5, "P5-06", "正文（说明）", "以上方程求解，小学初中学习三分之一，高中学习三分之一，超纲内容三分之一", [],
         notes="原文照录。"),
    item(5, "P5-07", "正文（说明）", "梦言小贴士：同学可以先了解具体方程如何求解，求解方程的最后，详细描述了四种方法求解方程的一般流程", [],
         notes="原文照录。"),
    item(5, "P5-08", "手写草图", "主要从四个方面观察方程",
         [f(r"\text{方程}\begin{cases}\text{运算}\\\text{形式}\\\text{解}\\\text{解法}\end{cases}", False)],
         notes="右下角为手写草图，另有“例如”“一元二次”“齐次”“存在唯一”“通解”“特解”“代数”“数值”等零散字迹，笔画连写难以逐字确认，未强行补全；□ 表示不可辨字。",
         confidence="low"),
]

# ---------------- 第6页 ----------------
p6_items = [
    item(6, "P6-01", "一元一次方程", "一元一次方程 kx+b=0 的解",
         [f(r"kx+b=0"), f(r"kx=-b"),
          f(r"k\ne 0:\quad x=-\dfrac{b}{k}"),
          f(r"k=0,\ b=0:\quad x\in\mathbb{R}\ \text{（无穷多解）}"),
          f(r"k=0,\ b\ne 0:\quad \text{无解}")],
         answer="k≠0 时唯一解 x=-b/k；k=0,b=0 时无穷多解；k=0,b≠0 时无解",
         answer_kind="答案",
         notes="右侧三种情形为页面上已给出的结论，不是练习题答案；“唯一解/无穷多解/无解”为图中原文。"),
    item(6, "P6-02", "一元一次函数", "一元一次函数 y=kx+b",
         [f(r"y=kx+b"), f(r"y'=k"),
          f(r"k=\dfrac{\Delta y}{\Delta x}", False)],
         notes="配有坐标系示意图，标出与 y 轴交点 (0,b)；旁边手写“斜率: k=Δy/Δx”“截距: b”，并有 k、b 变化时直线旋转/平移的箭头示意图（k↑、k↓、b↑、b↓）。"),
    item(6, "P6-03", "一元一次不等式", "一元一次不等式 kx+b≥0（k≠0）",
         [f(r"kx+b\ge 0\quad(k\ne 0)\quad y=kx+b\ \text{连续函数}"),
          f(r"kx+b=0\ \Rightarrow\ x=-\dfrac{b}{k}"),
          f(r"\left(-\infty,\ -\dfrac{b}{k}\right),\quad \left(-\dfrac{b}{k},\ +\infty\right)"),
          f(r"k>0:\ \left(-\dfrac{b}{k},+\infty\right)+,\quad \left(-\infty,-\dfrac{b}{k}\right)-"),
          f(r"k<0:\ \left(-\dfrac{b}{k},+\infty\right)-,\quad \left(-\infty,-\dfrac{b}{k}\right)+")],
         notes="图中“求零点”“分区间”“判大小”为解题步骤提示；正负号 +/− 表示该区间上函数值的符号。",
         confidence="medium"),
    item(6, "P6-04", "一元二次方程", "一元二次方程的配方过程",
         [f(r"ax^2+bx+c=0\quad(a>0)"),
          f(r"a\left(x^2+\dfrac{b}{a}x+\dfrac{b^2}{4a^2}\right)-\dfrac{b^2}{4a}+c=0"),
          f(r"a\left(x+\dfrac{b}{2a}\right)^2=\dfrac{b^2-4ac}{4a}"),
          f(r"\left(x+\dfrac{b}{2a}\right)^2=\dfrac{b^2-4ac}{4a^2}")],
         notes="第一行写给 a>0；四行为原图从左到右的配方推导链。"),
    item(6, "P6-05", "一元二次方程", "判别式与求根公式",
         [f(r"\Delta=b^2-4ac"),
          f(r"\Delta>0:\quad x=\dfrac{-b\pm\sqrt{b^2-4ac}}{2a}"),
          f(r"\Delta=0:\quad x=-\dfrac{b}{2a}"),
          f(r"\Delta<0:\quad x=\dfrac{-b\pm\sqrt{4ac-b^2}\,i}{2a}")],
         answer="Δ>0 两个实数解；Δ=0 一个实数解；Δ<0 两个复数解",
         answer_kind="答案",
         notes="三种情形后的中文为图中原文（“两个实数解/一个实数解/两个复数解”）。Δ<0 的根号内为 4ac-b²，注意与原求根公式的 b²-4ac 相反。"),
    item(6, "P6-06", "一元二次方程", "两根与因式分解",
         [f(r"ax^2+bx+c=a(x-x_1)(x-x_2)=ax^2-a(x_1+x_2)x+ax_1x_2")],
         notes="原图先写“ax²+bx+c=0 两个解为 x₁,x₂”，再写此恒等式。"),
    item(6, "P6-07", "一元二次方程", "韦达定理",
         [f(r"\begin{cases} x_1+x_2=-\dfrac{b}{a} \\[4pt] x_1x_2=\dfrac{c}{a} \end{cases}")]),
    item(6, "P6-08", "一元二次方程", "已知两根和 m 与积 n 时的常用变形",
         [f(r"\text{已知}\begin{cases} x_1+x_2=m \\ x_1x_2=n \end{cases}", False),
          f(r"|x_1-x_2|=\sqrt{(x_1-x_2)^2}=\sqrt{(x_1+x_2)^2-4x_1x_2}=\sqrt{m^2-4n}"),
          f(r"x_1^2+x_2^2=(x_1+x_2)^2-2x_1x_2=m^2-2n"),
          f(r"x_1^3+x_2^3=(x_1+x_2)(x_1^2-x_1x_2+x_2^2)=m(m^2-3n)=m^3-3mn"),
          f(r"|x_1^3-x_2^3|=|x_1-x_2|(x_1^2+x_1x_2+x_2^2)=\sqrt{m^2-4n}\,(m^2-n)")],
         notes="页脚有二维码贴图，右端被遮挡：m³-3mn 末尾与 (m²-n) 之后的字符不可见，按可见部分录入。",
         confidence="low"),
]

PAGES = [
    {
        "page": 1, "type": "cover", "header": None,
        "title": "梦言数学 / 初高中方程运算表",
        "text_blocks": ["梦言数学", "初高中方程运算表"],
        "items": [], "page_confidence": "high", "notes": "封面页，无公式、无题目。"
    },
    {
        "page": 2, "type": "preface", "header": None, "title": "前言：",
        "text_blocks": [P2_TEXT],
        "items": [], "page_confidence": "high",
        "notes": "全文由 PDF 文本层直接取得，非图片识别，正文无数学公式；原文存在重复段落（“市面上很少有老师……补课班补课”整段重复一次），照原样保留未删改。"
    },
    {
        "page": 3, "type": "promo", "header": None,
        "title": "右侧助教老师二维码 / 咨询课程内容",
        "text_blocks": [P3_TEXT],
        "items": [], "page_confidence": "high",
        "notes": "含二维码图片一张（已忽略图像内容），正文无数学公式。"
    },
    {
        "page": 4, "type": "mindmap",
        "header": "解方程　小学初中高中全部方程总结　例子",
        "title": "小学初中高中全部方程总结",
        "text_blocks": [],
        "items": p4_items, "page_confidence": "medium",
        "notes": "整页为“解方程”总体分类图（左列分类、中列方程形式、右列例子），并非编号练习题。中文标签印刷体清晰；公式全部为手写体风格，个别字母/符号需按上下文判断，逐条见 items.notes。"
    },
    {
        "page": 5, "type": "mindmap",
        "header": None, "title": "抽象函数方程 / 解方程方法的四个方向",
        "text_blocks": [
            "以上方程求解，小学初中学习三分之一，高中学习三分之一，超纲内容三分之一",
            "解方程方法大体分成四个方向，四个方向基本可以用到研究生，方程运算，数值逼近，图像模拟，算法优化",
            "方程运算：我们已知的可解的方程，解存在唯一，通过代数运算体系、导数运算体系得到方程的解。",
            "数值求解：使用数值方法，估算方程的解，或逼近方程的解，例如二分法、牛顿法",
            "图像模拟：描点强行画出函数图像，或者通过多项式拟合，函数性质，得到大致的函数图像，也可以使用desmo、geogebra做模拟图像",
            "算法优化：在有限的时间，有限的算力下，得到更优的解，画出问题的流程图，并对流程图的计算顺序，自由度，控制的复杂程度进行优化。",
            "梦言小贴士：同学可以先了解具体方程如何求解，求解方程的最后，详细描述了四种方法求解方程的一般流程",
            "主要从四个方面观察方程",
        ],
        "items": p5_items, "page_confidence": "medium",
        "notes": "上半页延续第4页的分类图（抽象函数方程、微分方程、数列方程），下半页为印刷体正文（文本层取得）+ 右下角手写草图。文本层原始抽取顺序是乱的，此处已按版面阅读顺序重排。"
    },
    {
        "page": 6, "type": "content",
        "header": "方程求解大全", "title": "代数方程 多项式方程",
        "text_blocks": [],
        "items": p6_items, "page_confidence": "medium",
        "notes": "本页开始进入具体方程逐类讲解（一元一次方程/函数/不等式、一元二次方程）。全部为手写公式 + 印刷体小标题；页脚二维码遮挡了右下角公式末端。"
    },
]

formula_count = sum(len(it["formulas"]) for p in PAGES for it in p["items"])
item_count = sum(len(p["items"]) for p in PAGES)

data = {
    "source_file": "方程运算表1-102.pdf",
    "total_pages_in_pdf": 102,
    "sampled_pages": [1, 2, 3, 4, 5, 6],
    "generated_at": "2026-11-08",
    "method": "中文标签：PDF 内嵌文本层直取；手写公式：3× 渲染图（1786×2526）分区放大后视觉识别。",
    "conventions": {
        "formulas.latex": "统一 LaTeX；display=true 表示原图中独立成行的公式，false 表示嵌在文字/并列清单中的片段。",
        "answer_kind": "“答案”= 页面上印出的结论/解；“提示”= 解题步骤类提示；null = 无。",
        "confidence": "high=印刷体或清晰手写；medium=手写但可辨；low=笔画含混或被遮挡。",
        "unclear_char": "无法辨认的字符以 □ 占位，并在 notes 说明。"
    },
    "summary": {
        "pages_sampled": 6,
        "numbered_exercises": 0,
        "knowledge_items": item_count,
        "formulas": formula_count
    },
    "pages": PAGES
}

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "sample_pages_001_006.json"), "w", encoding="utf-8") as fp:
    json.dump(data, fp, ensure_ascii=False, indent=2)

# ---------------- Markdown ----------------
def fmt_formula(x):
    if x["display"]:
        return "$$ " + x["latex"] + " $$"
    return "$" + x["latex"] + "$"

md = []
md.append("# 《方程运算表1-102》第 1–6 页识别预览（样本）\n")
md.append("> 用途：确认识别口径与输出格式，通过后再批量处理其余 96 页。\n")
md.append("> 说明：这 6 页里**没有编号练习题**——第1页封面、第2页前言、第3页课程说明、第4–5页方程总览图、第6页开始分类讲解。因此下文的“条目”指知识点/公式条目，不是题号。\n")
md.append("> 公式统一 LaTeX；`display` 与 JSON 中一致（独立成行 / 行内片段）。看不清处用 □。\n")
md.append("---\n")

for p in PAGES:
    md.append("## 第 %d 页 · %s\n" % (p["page"], {
        "cover": "封面", "preface": "前言", "promo": "课程说明与二维码",
        "mindmap": "方程总览图", "content": "分类讲解（开始）"
    }[p["type"]]))
    if p["header"]:
        md.append("**页眉/栏目**：%s\n" % p["header"])
    if p["title"] and p["title"] != p["header"]:
        md.append("**标题**：%s\n" % p["title"])
    if p["text_blocks"]:
        md.append("### 文字（照原文）\n")
        for b in p["text_blocks"]:
            for para in b.split("\n"):
                if para.strip():
                    md.append(para + "\n\n")
    if p["items"]:
        md.append("### 条目\n")
        for it in p["items"]:
            md.append("#### %s · %s\n" % (it["index"], it["stem"]))
            md.append("- **位置**：%s\n" % it["section"])
            if it["formulas"]:
                md.append("- **公式**：\n")
                for x in it["formulas"]:
                    kind = "独立" if x["display"] else "行内"
                    md.append("  - （%s）%s\n" % (kind, fmt_formula(x)))
            if it["answer"]:
                md.append("- **%s**：%s\n" % (it["answer_kind"], it["answer"]))
            if it["notes"]:
                md.append("- **备注**：%s\n" % it["notes"])
            md.append("- **置信度**：%s\n\n" % it["confidence"])
    if p["notes"]:
        md.append("> 页级备注：%s\n\n" % p["notes"])
    md.append("---\n")

md.append("## 统计\n")
md.append("- 覆盖页数：6 / 102\n")
md.append("- 编号练习题：0 道（本样本页均为封面/前言/说明/总览/开头讲解）\n")
md.append("- 知识条目：%d 条\n" % item_count)
md.append("- 公式：%d 条（含并列式拆项）\n" % formula_count)
md.append("- 置信度分布：high %d 条、medium %d 条、low %d 条\n" % (
    sum(1 for p in PAGES for it in p["items"] if it["confidence"] == "high"),
    sum(1 for p in PAGES for it in p["items"] if it["confidence"] == "medium"),
    sum(1 for p in PAGES for it in p["items"] if it["confidence"] == "low")))

with open(os.path.join(OUT_DIR, "sample_pages_001_006.md"), "w", encoding="utf-8") as fp:
    fp.write("".join(md))

print("items", item_count, "formulas", formula_count)
