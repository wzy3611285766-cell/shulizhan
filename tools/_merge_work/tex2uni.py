# -*- coding: utf-8 -*-
"""把识别结果中的 LaTeX 公式转成 Word 可读的 Unicode 线性写法。

输出单元：
  {"kind": "lines", "lines": [[(text, mode), ...], ...]}   mode: 0 正常 / 1 上标 / 2 下标
  {"kind": "table", "rows": [[((segments), span), ...], ...]}
"""
import re

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ",
    "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ", "eta": "η", "theta": "θ",
    "Theta": "Θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "Lambda": "Λ",
    "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "Pi": "Π", "rho": "ρ",
    "sigma": "σ", "Sigma": "Σ", "tau": "τ", "upsilon": "υ", "phi": "φ",
    "varphi": "φ", "Phi": "Φ", "chi": "χ", "psi": "ψ", "Psi": "Ψ",
    "omega": "ω", "Omega": "Ω", "ell": "ℓ", "hbar": "ℏ",
}

SYMBOLS = {
    "pm": "±", "mp": "∓", "cdot": "·", "times": "×", "div": "÷",
    "ast": "∗", "star": "⋆", "circ": "°", "bullet": "•",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠",
    "approx": "≈", "equiv": "≡", "sim": "∼", "simeq": "≃", "propto": "∝",
    "ll": "≪", "gg": "≫", "in": "∈", "notin": "∉", "subset": "⊂",
    "subseteq": "⊆", "cup": "∪", "cap": "∩", "varnothing": "∅",
    "emptyset": "∅", "forall": "∀", "exists": "∃", "nexists": "∄",
    "therefore": "∴", "because": "∵", "infty": "∞", "partial": "∂",
    "nabla": "∇", "angle": "∠", "triangle": "△", "perp": "⊥",
    "parallel": "∥", "cong": "≅", "setminus": "∖", "mid": "∣",
    "to": "→", "rightarrow": "→", "longrightarrow": "⟶", "gets": "←",
    "longleftarrow": "⟵", "leftarrow": "←", "leftrightarrow": "↔",
    "longleftrightarrow": "⟷", "Leftrightarrow": "⇔",
    "Longleftrightarrow": "⟺", "Rightarrow": "⇒", "Longrightarrow": "⟹",
    "Longleftarrow": "⟸",
    "implies": "⇒", "iff": "⇔", "uparrow": "↑", "downarrow": "↓",
    "nearrow": "↗", "searrow": "↘", "swarrow": "↙", "nwarrow": "↖",
    "cdots": "⋯", "ldots": "…", "dots": "…", "vdots": "⋮", "ddots": "⋱",
    "langle": "⟨", "rangle": "⟩", "lceil": "⌈", "rceil": "⌉",
    "lfloor": "⌊", "rfloor": "⌋", "checkmark": "✓", "square": "□",
    "Box": "□", "prime": "′", "degree": "°", "colon": ":",
    "sum": "∑", "prod": "∏", "int": "∫", "iint": "∬", "oint": "∮",
    "pmb": "", "quad": "  ", "qquad": "    ", " ": " ",
    "%": "%", "&": "&", "#": "#", "_": "_", "$": "$",
    "{": "{", "}": "}", "|": "‖", "backslash": "\\",
}

FUNCS = {
    "sin", "cos", "tan", "cot", "sec", "csc", "arcsin", "arccos", "arctan",
    "sinh", "cosh", "tanh", "log", "ln", "lg", "exp", "lim", "max", "min",
    "sup", "inf", "det", "dim", "gcd", "mod", "arg",
}

BLACKBOARD = {"R": "ℝ", "Z": "ℤ", "N": "ℕ", "Q": "ℚ", "C": "ℂ", "P": "ℙ"}

DROPS = {
    "displaystyle", "textstyle", "scriptstyle", "limits", "nolimits",
    "left", "right", "big", "Big", "bigg", "Bigg", "bigl", "bigr",
    "Bigl", "Bigr", "biggl", "biggr", "middle", "mathstrut", "strut",
    "hfill", "hspace", "vspace", "phantom", "nonumber", "notag",
    "langle_", "rm", "bf", "it", "cal",
}

ACCENTS = {
    "bar": "\u0304", "overline": "\u0305", "vec": "\u20d7",
    "hat": "\u0302", "widehat": "\u0302", "tilde": "\u0303",
    "dot": "\u0307", "ddot": "\u0308",
}

FRACS = {"frac", "dfrac", "tfrac", "cfrac", "genfrac"}


def find_env(s, i):
    m = re.match(r"\\begin\{(\w+)\}", s[i:])
    if not m:
        return None, "", i + 1
    name = m.group(1)
    pos = i + m.end()
    depth = 1
    j = pos
    while j < len(s):
        if s.startswith("\\begin{", j):
            depth += 1
            j += 6
        elif s.startswith("\\end{", j):
            me = re.match(r"\\end\{(\w+)\}", s[j:])
            depth -= 1
            if depth == 0:
                return name, s[pos:j], j + me.end()
            j += me.end()
        else:
            j += 1
    return name, s[pos:], len(s)


def split_top(s, sep):
    parts, last, i, depth = [], 0, 0, 0
    while i < len(s):
        if s.startswith("\\begin{", i):
            _, _, end = find_env(s, i)
            i = end
            continue
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
        elif depth == 0 and s.startswith(sep, i):
            parts.append(s[last:i])
            i += len(sep)
            # 跳过 \\[4pt] 之类的行间距选项
            while i < len(s) and s[i] == " ":
                i += 1
            if i < len(s) and s[i] == "[":
                k = s.find("]", i)
                if k != -1:
                    i = k + 1
            last = i
            continue
        i += 1
    parts.append(s[last:])
    return parts


def read_group(s, i):
    """读取 {…}，返回 (内容, 新位置)；若非 { 则取单个记号。"""
    n = len(s)
    while i < n and s[i] == " ":
        i += 1
    if i >= n:
        return "", i
    if s[i] == "{":
        depth = 1
        j = i + 1
        while j < n and depth:
            if s[j] == "\\":
                j += 2
                continue
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
            j += 1
        return s[i + 1:j - 1], j
    if s[i] == "\\":
        j = i + 1
        if j < n and s[j].isalpha():
            while j < n and s[j].isalpha():
                j += 1
        else:
            j += 1
        return s[i:j], j
    return s[i], i + 1


def seg_text(segs):
    return "".join(t for t, _ in segs)


def needs_paren(segs):
    t = seg_text(segs).strip()
    if not t or len(t) == 1:
        return False
    if t.startswith("(") and t.endswith(")"):
        depth = 0
        ok = True
        for ch in t[1:-1]:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
        if depth == 0:
            return False
    return any(ch in t for ch in "+-=<>·×÷/±∓≠≤≥,，")


def clean_row(s):
    s = re.sub(r"\\(hline|toprule|midrule|bottomrule|endhead|endfirsthead|endfoot|endlastfoot)\b", "", s)
    s = re.sub(r"\\cline\{[^}]*\}", "", s)
    return s.strip()


def parse_segments(s, mode=0):
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            i += 1
            if i >= n:
                break
            if s[i].isalpha():
                j = i
                while j < n and s[j].isalpha():
                    j += 1
                cmd = s[i:j]
                i = j
                i = handle_cmd(cmd, s, i, out, mode)
            else:
                sym = s[i]
                i += 1
                if sym in "{}%$#&_":
                    out.append((sym, mode))
                elif sym == "\\":
                    out.append(("；", mode))
                elif sym in ",;:!":
                    pass
                elif sym == " ":
                    out.append((" ", mode))
                else:
                    out.append((sym, mode))
        elif c in "{}":
            i += 1
        elif c in "^_":
            atom, i = read_group(s, i + 1)
            out.extend(parse_segments(atom, 1 if c == "^" else 2))
        elif c == "&":
            out.append(("　｜　", mode))
            i += 1
        elif c == "~":
            out.append((" ", mode))
            i += 1
        else:
            out.append((c, mode))
            i += 1
    return out


def handle_cmd(cmd, s, i, out, mode):
    if cmd in FRACS:
        num, i = read_group(s, i)
        den, i = read_group(s, i)
        ns = parse_segments(num, mode)
        ds = parse_segments(den, mode)
        if needs_paren(ns):
            out.append(("(", mode))
            out += ns
            out.append((")", mode))
        else:
            out += ns
        out.append(("/", mode))
        if needs_paren(ds):
            out.append(("(", mode))
            out += ds
            out.append((")", mode))
        else:
            out += ds
        return i
    if cmd == "sqrt":
        n = ""
        j = i
        while j < len(s) and s[j] == " ":
            j += 1
        if j < len(s) and s[j] == "[":
            k = s.find("]", j)
            if k != -1:
                n = s[j + 1:k]
                i = k + 1
        body, i = read_group(s, i)
        segs = parse_segments(body, mode)
        root = "√" if not n else ("∛" if n.strip() == "3" else "√[%s]" % n)
        out.append((root, mode))
        if needs_paren(segs):
            out.append(("(", mode))
            out += segs
            out.append((")", mode))
        else:
            out += segs
        return i
    if cmd in ("text", "mathrm", "mathbf", "mathit", "operatorname",
               "textbf", "textit", "mbox", "textrm", "textnormal", "t"):
        body, i = read_group(s, i)
        out.extend(parse_segments(body, mode))
        return i
    if cmd == "mathbb":
        body, i = read_group(s, i)
        out.append((BLACKBOARD.get(body.strip(), body), mode))
        return i
    if cmd in ACCENTS:
        body, i = read_group(s, i)
        plain = seg_text(parse_segments(body, mode))
        mark = ACCENTS[cmd]
        out.append((mark.join(plain) if plain else "", mode))
        return i
    if cmd in ("xrightarrow", "xleftarrow", "xRightarrow"):
        opt = ""
        j = i
        while j < len(s) and s[j] == " ":
            j += 1
        if j < len(s) and s[j] == "[":
            k = s.find("]", j)
            if k != -1:
                opt = seg_text(parse_segments(s[j + 1:k], 1))
                i = k + 1
        body, i = read_group(s, i)
        label = seg_text(parse_segments(body))
        arrow = {"xrightarrow": "→", "xleftarrow": "←", "xRightarrow": "⇒"}[cmd]
        txt = ("（%s）" % opt if opt else "") + arrow + ("（%s）" % label if label else "")
        out.append((txt, mode))
        return i
    if cmd == "not":
        out.append(("≠", mode))
        return i
    if cmd in DROPS:
        return i
    if cmd in FUNCS:
        out.append((cmd, mode))
        return i
    if cmd in GREEK:
        out.append((GREEK[cmd], mode))
        return i
    if cmd in SYMBOLS:
        out.append((SYMBOLS[cmd], mode))
        return i
    if cmd in ("begin", "end"):
        return i
    # 未知命令：去掉反斜杠，保留名字
    out.append((cmd, mode))
    return i


def strip_colspec(body):
    b = body.lstrip()
    if b.startswith("{"):
        _, i = read_group(b, 0)
        return b[i:]
    return body


def strip_multicolumn(cell):
    c = cell.strip()
    if c.startswith("\\multicolumn"):
        _, i = read_group(c, len("\\multicolumn"))
        _, i = read_group(c, i)          # 对齐方式
        content, i = read_group(c, i)     # 内容
        span = re.match(r"\\multicolumn\{(\d+)\}", c)
        return content + c[i:], int(span.group(1)) if span else 1
    return cell, 1


def render_env(name, body):
    if name in ("cases", "dcases", "rcases"):
        rows = split_top(body, "\\\\")
        lines = []
        for k, row in enumerate(rows):
            segs = parse_segments(clean_row(row))
            if not segs:
                continue
            prefix = "｛ " if not lines else "　 "
            lines.append([(prefix, 0)] + segs)
        return {"kind": "lines", "lines": lines or [[("", 0)]]}
    if name in ("array", "tabular", "array*"):
        body = strip_colspec(body)
        rows = split_top(body, "\\\\")
        out_rows = []
        for row in rows:
            row = clean_row(row)
            if not row.strip():
                continue
            cells = []
            for c in split_top(row, "&"):
                content, span = strip_multicolumn(c)
                segs = parse_segments(content)
                if not segs:
                    segs = [("", 0)]
                cells.append((segs, span))
            if cells:
                out_rows.append(cells)
        return {"kind": "table", "rows": out_rows}
    if name in ("vmatrix", "Vmatrix", "matrix", "pmatrix", "bmatrix", "Bmatrix"):
        left, right = {"vmatrix": ("|", "|"), "Vmatrix": ("‖", "‖"),
                       "pmatrix": ("(", ")"), "bmatrix": ("[", "]"),
                       "Bmatrix": ("{", "}"), "matrix": ("", "")}[name]
        rows = split_top(body, "\\\\")
        items = []
        for r in rows:
            r = clean_row(r)
            if not r.strip():
                continue
            cells = [seg_text(parse_segments(c)) for c in split_top(r, "&")]
            items.append(" ".join(x for x in cells if x.strip()))
        return {"kind": "lines", "lines": [[(left + " " + "；".join(items) + " " + right, 0)]]}
    if name in ("aligned", "align", "align*", "gathered", "gather", "split"):
        rows = split_top(body, "\\\\")
        lines = []
        for r in rows:
            r = clean_row(r)
            if not r.strip():
                continue
            segs = []
            for idx, c in enumerate(split_top(r, "&")):
                if idx:
                    segs.append(("    ", 0))
                segs += parse_segments(c)
            if segs:
                lines.append(segs)
        return {"kind": "lines", "lines": lines or [[("", 0)]]}
    return {"kind": "lines", "lines": [parse_segments(body)]}


def normalize_lines(lines):
    out = []
    for segs in lines:
        merged = []
        for t, m in segs:
            t = t.replace("\u200b", "")
            if not t:
                continue
            if merged and merged[-1][1] == m:
                merged[-1] = (merged[-1][0] + t, m)
            else:
                merged.append((t, m))
        text_all = "".join(t for t, _ in merged)
        text_all = re.sub(r"[ \t]{2,}", " ", text_all).strip()
        if not text_all:
            continue
        # 收尾清理
        cleaned = []
        for t, m in merged:
            cleaned.append((t, m))
        out.append(cleaned)
    return out


def convert(latex):
    s = (latex or "").strip()
    # 只去掉首尾的 \[ \]，避免误伤 \\[4pt] 这类行距选项
    if s.startswith("\\["):
        s = s[2:]
    if s.endswith("\\]"):
        s = s[:-2]
    s = s.replace("$", "")
    units = []
    while True:
        m = re.search(r"\\begin\{(\w+)\}", s)
        if not m:
            break
        head = s[:m.start()]
        segs = parse_segments(head)
        if seg_text(segs).strip():
            units.append({"kind": "lines", "lines": normalize_lines([segs])})
        name, body, end = find_env(s, m.start())
        units.append(render_env(name, body))
        s = s[end:]
    segs = parse_segments(s)
    if seg_text(segs).strip():
        units.append({"kind": "lines", "lines": normalize_lines([segs])})
    return units


def to_text(latex):
    """纯文本形式（用于统计/预览）。"""
    sup = str.maketrans("0123456789+-=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ")
    sub = str.maketrans("0123456789+-=()", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎")

    def flat(segs, m=0):
        buf = ""
        for t, md in segs:
            if md == 1:
                buf += t.translate(sup) if all(ch in "0123456789+-=()ni" for ch in t) else "^" + t
            elif md == 2:
                buf += t.translate(sub) if all(ch in "0123456789+-=()" for ch in t) else "₍" + t
            else:
                buf += t
        return buf

    parts = []
    for u in convert(latex):
        if u["kind"] == "lines":
            parts.append(" / ".join(flat(l) for l in u["lines"]))
        else:
            rows = []
            for r in u["rows"]:
                rows.append(" ｜ ".join(flat(c) for c, _ in r))
            parts.append(" ； ".join(rows))
    return "；".join(parts)


if __name__ == "__main__":
    samples = [
        r"\dfrac{-b\pm\sqrt{b^2-4ac}}{2a}",
        r"x_1^3+x_2^3=(x_1+x_2)(x_1^2-x_1x_2+x_2^2)=m(m^2-3n)=m^3-3mn",
        r"\begin{cases}\dfrac{x^2}{a^2}+\dfrac{y^2}{b^2}=1\\ y=kx+h\end{cases}",
        r"\begin{array}{c|ccc} x & (-\infty,0) & 0 & (0,+\infty)\\ \hline f'(x) & + & & +\\ f(x) & \nearrow & & \nearrow \end{array}",
        r"\lim_{x\to+\infty}\dfrac{x^2+5x+6}{(x+1)^2}=1+\dfrac{3}{x+1}+\dfrac{2}{(x+1)^2}=1",
        r"\begin{vmatrix}a_{11}&a_{12}\\ a_{21}&a_{22}\end{vmatrix}=a_{11}a_{22}-a_{12}a_{21}",
        r"y=\left[xe^x,\ \dfrac{e^x}{x},\ x\ln x,\ \dfrac{\ln x}{x}\right]",
        r"\sqrt{7+4\sqrt{3}}=\sqrt{a}+\sqrt{b}",
    ]
    for x in samples:
        print(to_text(x))
        print("---")
