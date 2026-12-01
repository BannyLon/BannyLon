#!/usr/bin/env python3
"""
生成 BannyLon 主页的动画 SVG：hero / 作品卡片 / 页脚（深浅色各一套）。
只依赖 Python 标准库。用法：python scripts/build.py
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

GOLDEN = math.pi * (3 - math.sqrt(5))
ORANGE = "#FF8A1F"
ORANGES = ["#FF8A1F", "#FFA040", "#F26B0F", "#FFB866", "#FF9A2E"]
SERIF = "'Noto Serif SC','Source Han Serif SC','Songti SC','STSong',serif"
MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,monospace"

THEMES = {
    "dark": {"card": "#0b0b0e", "line": "#24242b", "text": "#f5efe6",
             "sub": "#8b8b95", "ink": "#141414", "cheek": "#ff5c5c", "glow": 0.22},
    "light": {"card": "#fbf7f0", "line": "#eadfce", "text": "#1a1714",
              "sub": "#8a8178", "ink": "#1a1714", "cheek": "#ff6b6b", "glow": 0.28},
}

# 作品卡：文案可以随时改
CARDS = [
    {"no": "01", "tag": "DIFY · WORKFLOW DSL", "big": "2.7k", "unit": "★ stars",
     "title": "DifyAIA", "desc": "Dify 工作流 DSL"},
    {"no": "02", "tag": "CLAUDE CODE · AGENT SKILLS", "big": "∞", "unit": "skills",
     "title": "Npie-Agent-Skills", "desc": "Claude Code / Agent Skills"},
    {"no": "03", "tag": "NOTEBOOKLM · TUTORIAL", "big": "50万+", "unit": "播放",
     "title": "NotebookLM 教程", "desc": "YouTube @NpieAI"},
]

HERO_CSS = """
.body{opacity:0;animation:body 16s ease-in-out infinite}
.face{opacity:0;animation:face 16s ease-in-out infinite}
.glow{animation:glow 16s ease-in-out infinite}
.eyes{transform-box:fill-box;transform-origin:center;animation:blink 16s infinite}
.t{opacity:0;animation:up 1.4s cubic-bezier(.2,.7,.2,1) forwards}
.t2{animation-delay:.5s}.t3{animation-delay:.9s}.t4{animation-delay:1.6s}
.t5{animation-delay:2s}.t6{animation-delay:2.6s}
@keyframes body{0%,40%{opacity:0}52%,84%{opacity:.92}90%,100%{opacity:0}}
@keyframes face{0%,46%{opacity:0}54%,83%{opacity:1}88%,100%{opacity:0}}
@keyframes glow{0%,30%,100%{opacity:.3}55%,84%{opacity:1}}
@keyframes blink{0%,62%,64%,72%,74%,100%{transform:scaleY(1)}63%,73%{transform:scaleY(.1)}}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.t,.body,.face{opacity:1}}
"""


def sunflower(cx, cy, radius, n):
    """向日葵螺旋：在圆内均匀撒 n 个点，从圆心向外排列。"""
    for i in range(n):
        r = radius * math.sqrt((i + 0.5) / n)
        a = i * GOLDEN
        yield cx + r * math.cos(a), cy + r * math.sin(a)


def banny_face(cx, cy, s, t, extra=""):
    """Banny 的脸：一字眉、两只竖眼、两团腮红。s 为缩放（半径 170 时 s=1）。"""
    ex = 42 * s
    return f"""
  <g {extra}>
    <ellipse cx="{cx - 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t['cheek']}" opacity=".45"/>
    <ellipse cx="{cx + 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t['cheek']}" opacity=".45"/>
    <path d="M{cx - 95*s:.1f} {cy - 62*s:.1f} Q{cx:.1f} {cy - 84*s:.1f} {cx + 95*s:.1f} {cy - 62*s:.1f}"
          stroke="{t['ink']}" stroke-width="{20*s:.1f}" stroke-linecap="round" fill="none"/>
    <g class="eyes">
      <ellipse cx="{cx - ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t['ink']}"/>
      <ellipse cx="{cx + ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t['ink']}"/>
      <circle cx="{cx - ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>
      <circle cx="{cx + ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>
    </g>
  </g>"""


def hero(theme):
    t = THEMES[theme]
    rnd = random.Random(1990)          # 固定种子：每次生成的画面一致
    W, H = 1200, 560
    cx, cy, R = 320, 290, 170
    N, CYCLE = 260, 16
    css, dots = [], []
    for i, (x, y) in enumerate(sunflower(cx, cy, R, N)):
        sx, sy = rnd.uniform(30, 600), rnd.uniform(30, H - 30)   # 只散在左半边，不压住右侧文字
        dx, dy = sx - x, sy - y                      # 散落时的位置
        wx, wy = dx + rnd.uniform(-40, 40), dy + rnd.uniform(-40, 40)  # 漂浮
        lag = rnd.uniform(0, 10)
        a, b = 14 + lag, 42 + lag                    # 出发 / 抵达（百分比）
        css.append(
            f"@keyframes d{i}{{"
            f"0%,{a:.1f}%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:.3}}"
            f"{a / 2:.1f}%{{transform:translate({wx:.1f}px,{wy:.1f}px);opacity:.55}}"
            f"{b:.1f}%,86%{{transform:translate(0,0);opacity:1}}"
            f"100%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:.3}}}}"
        )
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(5, 9):.1f}" '
            f'fill="{rnd.choice(ORANGES)}" '
            f'style="animation:d{i} {CYCLE}s cubic-bezier(.7,0,.2,1) infinite"/>'
        )

    face = banny_face(cx, cy, R / 170, t, 'class="face"')
    tx = 640
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="微弱，但有着独特的人生观；孤独，却可以聚合出左右世代的力量。">
<defs>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <radialGradient id="glowG">
    <stop offset="0" stop-color="{ORANGE}" stop-opacity="{t['glow']}"/>
    <stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/>
  </radialGradient>
</defs>
<style>{HERO_CSS}{''.join(css)}</style>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="{t['card']}"/>
  <circle class="glow" cx="{cx}" cy="{cy}" r="340" fill="url(#glowG)"/>
  <circle class="body" cx="{cx}" cy="{cy}" r="{R - 6}" fill="{ORANGE}"/>
  {''.join(dots)}
  {face}
  <text x="40" y="52" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{t['sub']}">BANNY</text>
  <text x="{W - 40}" y="52" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{t['sub']}">嗯呢AI · AGIDT.COM</text>
  <text class="t" x="{tx}" y="150" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{ORANGE}">A WEAK SIGNAL · 微光</text>
  <text class="t t2" x="{tx}" y="222" font-family="{SERIF}" font-size="56" font-weight="700" fill="{t['text']}">微弱，</text>
  <text class="t t3" x="{tx}" y="268" font-family="{SERIF}" font-size="26" fill="{t['text']}">但有着独特的人生观；</text>
  <text class="t t4" x="{tx}" y="352" font-family="{SERIF}" font-size="56" font-weight="700" fill="{t['text']}">孤独，</text>
  <text class="t t5" x="{tx}" y="398" font-family="{SERIF}" font-size="26" fill="{t['text']}">却可以<tspan fill="{ORANGE}" font-weight="700">聚合</tspan>出左右世代的力量。</text>
  <line class="t t6" x1="{tx}" y1="446" x2="{W - 60}" y2="446" stroke="{t['line']}"/>
  <text class="t t6" x="{tx}" y="480" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{t['sub']}">第一代互联网原住民 · AI 工作流搭建者 · 嗯呢AI</text>
  <text x="40" y="{H - 32}" font-family="{MONO}" font-size="12" fill="{t['sub']}">{N} 个微弱的点，聚合成一个 Banny。</text>
</g>
</svg>"""


def card(c, theme):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="320" viewBox="0 0 400 320" role="img" aria-label="{c['title']}">
<style>
.pulse{{transform-box:fill-box;transform-origin:center;animation:p 2.4s ease-in-out infinite}}
@keyframes p{{0%,100%{{opacity:1;transform:scale(1)}}50%{{opacity:.35;transform:scale(.6)}}}}
</style>
<rect x=".5" y=".5" width="399" height="319" rx="20" fill="{t['card']}" stroke="{t['line']}"/>
<circle class="pulse" cx="30" cy="40" r="4" fill="{ORANGE}"/>
<text x="42" y="45" font-family="{MONO}" font-size="14" fill="{ORANGE}">No.{c['no']}</text>
<text x="376" y="45" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{t['sub']}">{c['tag']}</text>
<text x="24" y="172" font-family="{SERIF}" font-size="92" font-weight="700" fill="{t['text']}">{c['big']}<tspan dx="10" font-size="20" font-weight="400" fill="{ORANGE}">{c['unit']}</tspan></text>
<line x1="24" y1="212" x2="376" y2="212" stroke="{t['line']}"/>
<text x="24" y="254" font-family="{SERIF}" font-size="26" font-weight="700" fill="{t['text']}">{c['title']}</text>
<text x="24" y="286" font-family="{MONO}" font-size="14" fill="{t['sub']}">{c['desc']}</text>
<text x="376" y="256" text-anchor="end" font-family="{MONO}" font-size="24" fill="{ORANGE}">↗</text>
</svg>"""


def footer(theme):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="140" viewBox="0 0 1200 140" role="img" aria-label="你不是一个人在发光。">
<style>
.ring{{transform-box:fill-box;transform-origin:center;animation:r 3s ease-out infinite}}
.ring2{{animation-delay:1.5s}}
@keyframes r{{from{{transform:scale(1);opacity:.8}}to{{transform:scale(6);opacity:0}}}}
</style>
<circle class="ring" cx="600" cy="44" r="5" fill="none" stroke="{ORANGE}" vector-effect="non-scaling-stroke"/>
<circle class="ring ring2" cx="600" cy="44" r="5" fill="none" stroke="{ORANGE}" vector-effect="non-scaling-stroke"/>
<circle cx="600" cy="44" r="5" fill="{ORANGE}"/>
<text x="600" y="98" text-anchor="middle" font-family="{SERIF}" font-size="20" fill="{t['text']}">你不是一个人在发光。</text>
<text x="600" y="124" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{t['sub']}">BANNY · SINCE THE FIRST DIAL-UP TONE</text>
</svg>"""


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        (OUT / f"hero-{theme}.svg").write_text(hero(theme), encoding="utf-8")
        (OUT / f"footer-{theme}.svg").write_text(footer(theme), encoding="utf-8")
        for c in CARDS:
            (OUT / f"card-{c['no']}-{theme}.svg").write_text(card(c, theme), encoding="utf-8")
    print("✓ assets generated in", OUT)


if __name__ == "__main__":
    main()
