#!/usr/bin/env python3
"""
公共工具：排版引擎 + 配色。
排版引擎把文字直接转成矢量路径（思源宋体），访客电脑上有没有这款字体都一样好看。
依赖：pip install fonttools
"""
import math
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".fonts"
FONT_URL = ("https://raw.githubusercontent.com/adobe-fonts/source-han-serif/"
            "7889f11bf31170b5d092a083b357c8c8130f89e0/SubsetOTF/CN/SourceHanSerifCN-{}.otf")
WEIGHTS = {"light": "Light", "regular": "Regular", "medium": "Medium", "heavy": "Heavy"}

ORANGE = "#FF8A1F"
ORANGES = ["#FF8A1F", "#FFA040", "#F26B0F", "#FFB866", "#FF9A2E"]
GOLDEN = math.pi * (3 - math.sqrt(5))


def _num(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Font:
    def __init__(self, path):
        f = TTFont(str(path), lazy=True)
        self.cmap = f.getBestCmap()
        self.glyphs = f.getGlyphSet()
        self.hmtx = f["hmtx"]
        self.upm = f["head"].unitsPerEm
        self.space = self.cmap.get(32)

    def names(self, s):
        # 字体里没有的字符（比如 emoji）用空格代替
        return [self.cmap.get(ord(ch), self.space) for ch in s]

    def width(self, s, size, track=0):
        names = self.names(s)
        if not names:
            return 0.0
        k = size / self.upm
        return sum(self.hmtx[g][0] for g in names) * k + track * (len(names) - 1)

    def path(self, s, x, y, size, track=0, anchor="start"):
        k = size / self.upm
        if anchor != "start":
            w = self.width(s, size, track)
            x -= w / 2 if anchor == "middle" else w
        pen = SVGPathPen(self.glyphs, _num)
        for g in self.names(s):
            self.glyphs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[g][0] * k + track
        return pen.getCommands()


_FONTS = {}


def font(weight):
    if weight not in _FONTS:
        name = WEIGHTS[weight]
        path = CACHE / f"SourceHanSerifCN-{name}.otf"
        if not path.exists():
            CACHE.mkdir(exist_ok=True)
            print(f"↓ 下载思源宋体 {name} …")
            urllib.request.urlretrieve(FONT_URL.format(name), path)
        _FONTS[weight] = Font(path)
    return _FONTS[weight]


def measure(s, size, weight="regular", track=0):
    return font(weight).width(s, size, track)


def text(s, x, y, size, weight="regular", fill="#000", track=0, anchor="start", cls="", extra=""):
    """把一行文字排成 <path>。x, y 是基线起点。"""
    d = font(weight).path(s, x, y, size, track, anchor)
    if not d:
        return ""
    c = f' class="{cls}"' if cls else ""
    e = f" {extra}" if extra else ""
    return f'<path{c} d="{d}" fill="{fill}"{e}/>'


def runs(segs, x, y, track=0, anchor="start", cls="", extra=""):
    """同一行里混排不同字号 / 字重 / 颜色。segs = [(文字, 字号, 字重, 颜色), ...]"""
    widths = [measure(s, size, w, track) for s, size, w, _ in segs]
    total = sum(widths) + track * (len(segs) - 1)
    if anchor == "middle":
        x -= total / 2
    elif anchor == "end":
        x -= total
    out = []
    for (s, size, w, fill), wd in zip(segs, widths):
        out.append(text(s, x, y, size, w, fill, track))
        x += wd + track
    c = f' class="{cls}"' if cls else ""
    e = f" {extra}" if extra else ""
    return f"<g{c}{e}>{''.join(out)}</g>"


def sunflower(cx, cy, radius, n):
    """向日葵螺旋：在圆内均匀撒 n 个点，从圆心向外排列。"""
    for i in range(n):
        r = radius * math.sqrt((i + 0.5) / n)
        a = i * GOLDEN
        yield cx + r * math.cos(a), cy + r * math.sin(a)


def svg(w, h, label, body, css=""):
    style = f"<style>{css}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{style}{body}</svg>')
