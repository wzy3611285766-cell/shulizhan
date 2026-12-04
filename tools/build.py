# -*- coding: utf-8 -*-
"""
数理斩 · 构建脚本

把 src/ 下的分片按顺序拼成单文件 HTML（零外链、断网可用），
同时复制一份到 cloud/index.html（部署用）。

用法：
    python tools/build.py           # 构建并覆盖产物
    python tools/build.py --check   # 只比对，不覆盖
"""
import os
import sys
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')

# (文件, 包裹方式)  None=原样拼接 / 'script'=包一层 <script>
PARTS = [
    ('00-head.html', None),
    ('01-style.css', None),
    ('02-social.css', None),
    ('02-body-open.txt', None),
    ('03-body.html', None),
    ('04-data-math.js', 'script'),
    ('05-data-physics.js', 'script'),
    ('07-data-deep.js', 'script'),
    ('06-script-open.txt', None),
    ('js/10-core.js', None),
    ('js/11-books.js', None),
    ('js/12-quiz.js', None),
    ('js/13-session.js', None),
    ('js/14-home.js', None),
    ('js/15-list.js', None),
    ('js/16-curve.js', None),
    ('js/17-me.js', None),
    ('js/18-fx.js', None),
    ('js/19-boot.js', None),
    ('js/20-social.js', None),
    ('99-close.txt', None),
]

OUT_NAME = '数理斩2.0.0.html'
OUT = os.path.join(ROOT, OUT_NAME)
CLOUD = os.path.join(ROOT, 'cloud', 'index.html')


def read(rel):
    p = os.path.join(SRC, rel)
    with open(p, 'r', encoding='utf-8') as f:
        return f.read()


def build_text():
    buf = []
    for rel, wrap in PARTS:
        text = read(rel)
        if wrap == 'script':
            buf.append('<script>\n' + text.rstrip() + '\n</script>\n')
        else:
            buf.append(text)
        if not text.endswith('\n'):
            buf.append('\n')
    return ''.join(buf)


def main():
    text = build_text()
    check = '--check' in sys.argv

    if check:
        if not os.path.exists(OUT):
            print('[check] 产物不存在:', OUT)
            return 1
        with open(OUT, 'r', encoding='utf-8') as f:
            old = f.read()
        if old == text:
            print('[check] 一致 · %.2f KB' % (len(text.encode('utf-8')) / 1024))
            return 0
        print('[check] 不一致：源码已改，产物未更新')
        return 1

    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.makedirs(os.path.dirname(CLOUD), exist_ok=True)
    shutil.copyfile(OUT, CLOUD)
    print('[build] %s · %.2f KB' % (OUT_NAME, len(text.encode('utf-8')) / 1024))
    print('[build] -> cloud/index.html')
    return 0


if __name__ == '__main__':
    sys.exit(main())
