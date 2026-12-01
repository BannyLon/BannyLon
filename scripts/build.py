#!/usr/bin/env python3
"""
生成主页的静态动画 SVG（深浅色两套）。
用法：pip install fonttools && python scripts/build.py
"""
import random
from pathlib import Path

from kit import ORANGE, ORANGES, measure, runs, sunflower, svg, text

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

THEMES = {
    "dark": {"card": "#0b0b0e", "line": "#26262d", "text": "#f5efe6", "sub": "#8b8b95",
             "ink": "#141414", "cheek": "#ff5c5c", "glow": 0.22},
    "light": {"card": "#fbf7f0", "line": "#e9dfcf", "text": "#1a1714", "sub": "#8a8178",
              "ink": "#1a1714", "cheek": "#ff6b6b", "glow": 0.28},
}
SEAL = "#E5530F"

# ── 文案都在这里，随时可改 ──────────────────────────────
CARDS = [
    {"no": "01", "tag": "DIFY · WORKFLOW DSL", "big": "2.7k", "unit": "★ stars",
     "title": "DifyAIA", "desc": "Dify 工作流 DSL"},
    {"no": "02", "tag": "CLAUDE CODE · AGENT SKILLS", "big": "∞", "unit": "skills",
     "title": "Npie-Agent-Skills", "desc": "Claude Code / Agent Skills"},
    {"no": "03", "tag": "NOTEBOOKLM · TUTORIAL", "big": "50万+", "unit": "播放",
     "title": "NotebookLM 教程", "desc": "YouTube @NpieAI"},
]
SECTIONS = [
    ("1", "I", "WORKS", "微弱的人，做了这些事"),
    ("2", "II", "LIGHT A LAMP", "孤独的人，在等你点一盏灯"),
    ("3", "III", "PING", "如果你想找到我"),
]
CONTACTS = [
    ("x", "X", "@NpieAI"),
    ("youtube", "YOUTUBE", "@NpieAI"),
    ("mail", "MAIL", "bannylon7@gmail.com"),
    ("web", "WEB", "agidt.com"),
]
# (领域, 一句话的想象, 英文小标)。最后一行是留给访客的「下一站」
PINGS = [
    ("舞台戏剧", "让幕布落下之后，台词还在黑暗里继续生长。", "ACT"),
    ("出入旅游", "替每一个出发的人，提前看一眼远方的天气与心事。", "VOYAGE"),
    ("艺术大展", "让一幅画学会回望，看懂站在它面前的那个人。", "GALLERY"),
    ("亲子体育", "记住孩子第一次跑赢风的样子，也记住你在终点等他。", "PLAY"),
]
NEXT = ("下一站", "还没有名字。也许，是你带来的那一个。", "AWAITING")
LETTER = [
    "如果你读到了这里，你大概也是那种会把别人主页翻到底的人。",
    "我们可能是同一类人：在人群里话很少，在键盘上话很多。",
    "第一代互联网教会我的事其实只有一件——屏幕的两端，都是人。",
    "所以，如果你也觉得孤独，就往上翻，点一盏灯吧。",
]

REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


# ── Banny 的脸 ─────────────────────────────────────────
def banny_face(cx, cy, s, t, extra=""):
    ex = 42 * s
    return (
        f"<g {extra}>"
        f'<ellipse cx="{cx - 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t["cheek"]}" opacity=".45"/>'
        f'<ellipse cx="{cx + 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t["cheek"]}" opacity=".45"/>'
        f'<path d="M{cx - 95*s:.1f} {cy - 62*s:.1f} Q{cx:.1f} {cy - 84*s:.1f} {cx + 95*s:.1f} {cy - 62*s:.1f}" '
        f'stroke="{t["ink"]}" stroke-width="{20*s:.1f}" stroke-linecap="round" fill="none"/>'
        f'<g class="eyes">'
        f'<ellipse cx="{cx - ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t["ink"]}"/>'
        f'<ellipse cx="{cx + ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t["ink"]}"/>'
        f'<circle cx="{cx - ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>'
        f'<circle cx="{cx + ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>'
        f"</g></g>"
    )


# ── 序章 ───────────────────────────────────────────────
HERO_CSS = """
.body{opacity:0;animation:body 16s ease-in-out infinite}
.face{opacity:0;animation:face 16s ease-in-out infinite}
.glow{animation:glow 16s ease-in-out infinite}
.eyes{transform-box:fill-box;transform-origin:center;animation:blink 16s infinite}
.t{opacity:0;animation:up 1.6s cubic-bezier(.2,.7,.2,1) forwards}
.t2{animation-delay:.4s}.t3{animation-delay:.9s}.t4{animation-delay:1.5s}
.t5{animation-delay:2s}.t6{animation-delay:2.7s}
@keyframes body{0%,40%{opacity:0}52%,84%{opacity:.92}90%,100%{opacity:0}}
@keyframes face{0%,46%{opacity:0}54%,83%{opacity:1}88%,100%{opacity:0}}
@keyframes glow{0%,30%,100%{opacity:.3}55%,84%{opacity:1}}
@keyframes blink{0%,62%,64%,72%,74%,100%{transform:scaleY(1)}63%,73%{transform:scaleY(.1)}}
@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.t,.body,.face{opacity:1}}
"""


def headword(s, x, y, fill, cls):
    """大标题：Heavy 96px，用一枚橙色圆点代替逗号。"""
    w = measure(s, 96, "heavy", 4)
    return (f'<g class="{cls}">{text(s, x, y, 96, "heavy", fill, track=4)}'
            f'<circle cx="{x + w + 18:.1f}" cy="{y - 9}" r="7" fill="{ORANGE}"/></g>')


def hero(theme):
    t = THEMES[theme]
    T, S = t["text"], t["sub"]
    rnd = random.Random(1990)
    W, H = 1200, 560
    cx, cy, R = 300, 280, 170
    N, CYCLE = 260, 16
    css, dots = [], []
    for i, (x, y) in enumerate(sunflower(cx, cy, R, N)):
        sx, sy = rnd.uniform(30, 580), rnd.uniform(30, H - 30)   # 只散在左半边
        dx, dy = sx - x, sy - y
        wx, wy = dx + rnd.uniform(-40, 40), dy + rnd.uniform(-40, 40)
        lag = rnd.uniform(0, 10)
        a, b = 14 + lag, 42 + lag
        css.append(
            f"@keyframes d{i}{{"
            f"0%,{a:.1f}%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:.3}}"
            f"{a / 2:.1f}%{{transform:translate({wx:.1f}px,{wy:.1f}px);opacity:.55}}"
            f"{b:.1f}%,86%{{transform:translate(0,0);opacity:1}}"
            f"100%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:.3}}}}"
        )
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(5, 9):.1f}" fill="{rnd.choice(ORANGES)}" '
            f'style="animation:d{i} {CYCLE}s cubic-bezier(.7,0,.2,1) infinite"/>'
        )

    tx = 660
    parts = [
        "<defs>",
        f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath>',
        f'<radialGradient id="glowG"><stop offset="0" stop-color="{ORANGE}" stop-opacity="{t["glow"]}"/>'
        f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        '<g clip-path="url(#clip)">',
        f'<rect width="{W}" height="{H}" fill="{t["card"]}"/>',
        f'<circle class="glow" cx="{cx}" cy="{cy}" r="340" fill="url(#glowG)"/>',
        f'<circle class="body" cx="{cx}" cy="{cy}" r="{R - 6}" fill="{ORANGE}"/>',
        "".join(dots),
        banny_face(cx, cy, R / 170, t, 'class="face"'),
        text("BANNY", 48, 60, 12, "medium", S, track=5),
        text("嗯呢AI  ·  AGIDT.COM", W - 48, 60, 12, "medium", S, track=4, anchor="end"),
        text("A WEAK SIGNAL  ·  微光", tx + 2, 126, 13, "medium", ORANGE, track=5, cls="t"),
        headword("微弱", tx, 232, T, "t t2"),
        text("但有着独特的人生观；", tx + 4, 282, 26, "light", T, track=3, cls="t t3"),
        headword("孤独", tx, 392, T, "t t4"),
        runs([("却可以", 26, "light", T), ("聚合", 26, "heavy", ORANGE),
              ("出左右世代的力量。", 26, "light", T)], tx + 4, 442, track=3, cls="t t5"),
        f'<line class="t t6" x1="{tx + 2}" y1="484" x2="{W - 60}" y2="484" stroke="{t["line"]}"/>',
        text("第一代互联网原住民   ·   AI 工作流搭建者   ·   嗯呢AI", tx + 2, 516, 13, "regular", S,
             track=2, cls="t t6"),
        text("260 个微弱的点，聚合成一个 Banny。", 48, H - 36, 12, "light", S, track=1),
        "</g>",
    ]
    return svg(W, H, "微弱，但有着独特的人生观；孤独，却可以聚合出左右世代的力量。",
               "".join(parts), HERO_CSS + "".join(css))


# ── 分节标题 ───────────────────────────────────────────
def section(no, en, zh, theme):
    t = THEMES[theme]
    W, H = 1200, 112
    zw = measure(zh, 24, "light", 4)
    x1, x2 = 600 - zw / 2 - 40, 600 + zw / 2 + 40
    body = "".join([
        text(f"{no}  ·  {en}", 600, 36, 12, "medium", ORANGE, track=6, anchor="middle"),
        text(zh, 600, 84, 24, "light", t["text"], track=4, anchor="middle"),
        f'<line x1="140" y1="76" x2="{x1:.1f}" y2="76" stroke="{t["line"]}"/>',
        f'<line x1="{x2:.1f}" y1="76" x2="1060" y2="76" stroke="{t["line"]}"/>',
        f'<circle cx="{x1:.1f}" cy="76" r="2.5" fill="{ORANGE}"/>',
        f'<circle cx="{x2:.1f}" cy="76" r="2.5" fill="{ORANGE}"/>',
    ])
    return svg(W, H, zh, body)


# ── 作品卡 ─────────────────────────────────────────────
CARD_CSS = """
.pulse{transform-box:fill-box;transform-origin:center;animation:p 2.4s ease-in-out infinite}
@keyframes p{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.6)}}
""" + REDUCE


def arrow(x, y, color):
    return (f'<path d="M{x} {y + 14} L{x + 14} {y} M{x + 4} {y} H{x + 14} V{y + 10}" stroke="{color}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')


def card(c, theme):
    t = THEMES[theme]
    T, S = t["text"], t["sub"]
    bw = measure(c["big"], 96, "heavy", -2)
    body = "".join([
        f'<rect x=".5" y=".5" width="399" height="319" rx="20" fill="{t["card"]}" stroke="{t["line"]}"/>',
        f'<circle class="pulse" cx="30" cy="42" r="4" fill="{ORANGE}"/>',
        text("No." + c["no"], 42, 47, 13, "medium", ORANGE, track=1),
        text(c["tag"], 376, 47, 10, "medium", S, track=2.5, anchor="end"),
        text(c["big"], 22, 176, 96, "heavy", T, track=-2),
        text(c["unit"], 22 + bw + 12, 176, 18, "light", ORANGE, track=1),
        f'<line x1="24" y1="212" x2="376" y2="212" stroke="{t["line"]}"/>',
        text(c["title"], 24, 256, 26, "medium", T),
        text(c["desc"], 24, 288, 13, "regular", S, track=1),
        arrow(360, 238, ORANGE),
    ])
    return svg(400, 320, c["title"], body, CARD_CSS)


# ── 联络：信号 ─────────────────────────────────────────
SIGNAL_CSS = """
.sonar{transform-box:fill-box;transform-origin:center;animation:sonar 3.6s ease-out infinite}
.s2{animation-delay:1.2s}.s3{animation-delay:2.4s}
.pk{animation:pk 2.6s cubic-bezier(.5,0,.5,1) infinite}
.wt{animation:wt 2s ease-in-out infinite}
.row{opacity:0;animation:row 1.4s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes sonar{from{transform:scale(1);opacity:.7}to{transform:scale(15);opacity:0}}
@keyframes pk{0%{transform:translateX(0);opacity:0}15%,85%{opacity:1}100%{transform:translateX(160px);opacity:0}}
@keyframes wt{0%,100%{opacity:.2}50%{opacity:1}}
@keyframes row{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.row{opacity:1}}
"""


def signal(theme):
    t = THEMES[theme]
    T, S = t["text"], t["sub"]
    W, H = 1200, 660
    ox, oy, tx = 200, 330, 420          # 左侧信号源 / 右侧文字起点
    lx, lw, rx = 870, 160, 1140         # 点线起点 / 长度 / 右侧对齐线
    parts = [
        f'<radialGradient id="core"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>',
        f'<circle cx="{ox}" cy="{oy}" r="90" fill="url(#core)"/>',
    ]
    for k in ("", " s2", " s3"):
        parts.append(f'<circle class="sonar{k}" cx="{ox}" cy="{oy}" r="10" fill="none" stroke="{ORANGE}" '
                     f'stroke-width="1.2" vector-effect="non-scaling-stroke"/>')
    parts += [
        f'<circle cx="{ox}" cy="{oy}" r="10" fill="{ORANGE}"/>',
        # 名字放到波纹外面，不再和圆环叠在一起
        text("BANNY", ox, oy + 182, 11, "medium", S, track=5, anchor="middle"),
        text("$  PING  BANNY  --POETRY", tx, 92, 12, "medium", S, track=5),
    ]
    rows = PINGS + [NEXT]
    for i, (name, poem, en) in enumerate(rows):
        y = 158 + i * 78
        wait = i == len(PINGS)
        g = [
            runs([(name, 26, "light", S if wait else T), ("× AI", 18, "light", S if wait else ORANGE)],
                 tx, y, track=14),
            text(poem, tx, y + 32, 15, "light", S, track=1.5),
            f'<line x1="{lx}" y1="{y - 9}" x2="{lx + lw}" y2="{y - 9}" stroke="{S}" stroke-opacity=".5" '
            f'stroke-dasharray="1 6" stroke-linecap="round"/>',
            text(en, rx, y + 32, 10, "medium", S, track=4, anchor="end"),
        ]
        if wait:
            g += [
                f'<circle class="wt" cx="{lx + lw / 2}" cy="{y - 9}" r="3.5" fill="{ORANGE}"/>',
                text("等待回应", rx, y, 14, "light", ORANGE, track=3, anchor="end"),
            ]
        else:
            g += [
                f'<circle class="pk" cx="{lx}" cy="{y - 9}" r="3" fill="{ORANGE}" '
                f'style="animation-delay:{i * .5:.1f}s"/>',
                text("0.1 ms", rx, y, 14, "medium", ORANGE, track=1, anchor="end"),
            ]
        parts.append(f'<g class="row" style="animation-delay:{.3 + i * .35:.2f}s">{"".join(g)}</g>')
    parts += [
        f'<line x1="{tx}" y1="548" x2="{rx}" y2="548" stroke="{t["line"]}"/>',
        runs([("孤独，但", 28, "light", T), ("从不失联", 28, "medium", ORANGE), ("。", 28, "light", T)],
             tx, 606, track=3),
        text("5 transmitted  ·  4 received  ·  1 waiting for you", rx, 606, 11, "medium", S,
             track=2, anchor="end"),
    ]
    return svg(W, H, "ping banny：舞台戏剧、出入旅游、艺术大展、亲子体育 × AI，还有一站等你。孤独，但从不失联。",
               "".join(parts), SIGNAL_CSS)


# ── 联络：联系方式胶囊 ─────────────────────────────────
def contact(label, value, theme):
    t = THEMES[theme]
    vx = 44 + measure(label, 10, "medium", 3) + 14
    body = "".join([
        f'<rect x=".5" y=".5" width="289" height="71" rx="35.5" fill="{t["card"]}" stroke="{t["line"]}"/>',
        f'<circle cx="28" cy="36" r="4" fill="{ORANGE}"/>',
        text(label, 44, 40, 10, "medium", t["sub"], track=3),
        text(value, vx, 42, 15, "light", t["text"], track=0.5),
        arrow(254, 29, ORANGE),
    ])
    return svg(290, 72, f"{label} {value}", body)


# ── 尾声：一封信 ───────────────────────────────────────
LETTER_CSS = """
.ln{opacity:0;animation:ln 1.8s ease forwards}
.ring{transform-box:fill-box;transform-origin:center;animation:r 3.2s ease-out infinite}
.ring2{animation-delay:1.6s}
@keyframes ln{to{opacity:1}}
@keyframes r{from{transform:scale(1);opacity:.8}to{transform:scale(7);opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.ln{opacity:1}}
"""


def seal(x, y):
    s = 30
    return (
        f'<g transform="rotate(-6 {x} {y})">'
        f'<rect x="{x - s}" y="{y - s}" width="{2 * s}" height="{2 * s}" rx="9" fill="{SEAL}"/>'
        f'<rect x="{x - s + 4}" y="{y - s + 4}" width="{2 * s - 8}" height="{2 * s - 8}" rx="6" fill="none" '
        f'stroke="#fff" stroke-opacity=".55"/>'
        f'<path d="M{x - 15} {y - 8} Q{x} {y - 13} {x + 15} {y - 8}" stroke="#fff" stroke-width="3.5" '
        f'stroke-linecap="round" fill="none"/>'
        f'<ellipse cx="{x - 7}" cy="{y + 4}" rx="2.6" ry="5.2" fill="#fff"/>'
        f'<ellipse cx="{x + 7}" cy="{y + 4}" rx="2.6" ry="5.2" fill="#fff"/>'
        f"</g>"
    )


def letter(theme):
    t = THEMES[theme]
    T, S = t["text"], t["sub"]
    W, H = 1200, 720
    parts = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="{t["card"]}" stroke="{t["line"]}"/>',
        text("IV  ·  A LETTER", 600, 92, 12, "medium", ORANGE, track=6, anchor="middle"),
        text("致  把主页翻到底的人", 600, 150, 32, "light", T, track=6, anchor="middle"),
        f'<line x1="584" y1="182" x2="616" y2="182" stroke="{ORANGE}" stroke-width="2"/>',
    ]
    for i, line in enumerate(LETTER):
        y = 252 + i * 50
        parts.append(f'<line x1="250" y1="{y + 16}" x2="950" y2="{y + 16}" stroke="{t["line"]}"/>')
        parts.append(f'<g class="ln" style="animation-delay:{.4 + i * .5:.1f}s">'
                     f'{text(line, 600, y, 19, "light", T, track=2, anchor="middle")}</g>')
    parts += [
        text("嗯呢。", 866, 484, 26, "light", T, track=4, anchor="end"),
        text("BANNY", 866, 510, 10, "medium", S, track=5, anchor="end"),
        seal(914, 476),
        f'<circle class="ring" cx="600" cy="584" r="5" fill="none" stroke="{ORANGE}" vector-effect="non-scaling-stroke"/>',
        f'<circle class="ring ring2" cx="600" cy="584" r="5" fill="none" stroke="{ORANGE}" vector-effect="non-scaling-stroke"/>',
        f'<circle cx="600" cy="584" r="5" fill="{ORANGE}"/>',
        text("你不是一个人在发光。", 600, 640, 20, "light", T, track=5, anchor="middle"),
        text("BANNY  ·  SINCE THE FIRST DIAL-UP TONE", 600, 674, 10, "medium", S, track=5, anchor="middle"),
    ]
    return svg(W, H, "致把主页翻到底的人：屏幕的两端，都是人。你不是一个人在发光。",
               "".join(parts), LETTER_CSS)


def main():
    OUT.mkdir(exist_ok=True)

    def write(name, content):
        (OUT / name).write_text(content, encoding="utf-8")

    for th in THEMES:
        write(f"hero-{th}.svg", hero(th))
        for key, no, en, zh in SECTIONS:
            write(f"section-{key}-{th}.svg", section(no, en, zh, th))
        for c in CARDS:
            write(f"card-{c['no']}-{th}.svg", card(c, th))
        write(f"signal-{th}.svg", signal(th))
        for key, label, value in CONTACTS:
            write(f"contact-{key}-{th}.svg", contact(label, value, th))
        write(f"letter-{th}.svg", letter(th))
    print("✓ assets generated in", OUT)


if __name__ == "__main__":
    main()
