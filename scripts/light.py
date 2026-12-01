#!/usr/bin/env python3
"""
微光聚合计划：每有一位访客点灯，就点亮 Banny 身上的一个光点。
本地初始化：python scripts/light.py --init
Actions 中：LOGIN=xxx BODY=xxx STATUS_FILE=/tmp/light.json python scripts/light.py
"""
import hashlib
import html
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "lights.json"
ASSETS = ROOT / "assets"

SLOTS = 300                                  # 300 盏灯拼完一个 Banny
GOLDEN = math.pi * (3 - math.sqrt(5))
ORANGE = "#FF8A1F"
ORANGES = ["#FF8A1F", "#FFA040", "#F26B0F", "#FFB866", "#FF9A2E"]
SERIF = "'Noto Serif SC','Source Han Serif SC','Songti SC','STSong',serif"
MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,monospace"
CST = timezone(timedelta(hours=8))

THEMES = {
    "dark": {"card": "#0b0b0e", "line": "#24242b", "dim": "#2c2c34", "text": "#f5efe6",
             "sub": "#8b8b95", "ink": "#141414", "cheek": "#ff5c5c"},
    "light": {"card": "#fbf7f0", "line": "#eadfce", "dim": "#e0d3bf", "text": "#1a1714",
              "sub": "#8a8178", "ink": "#1a1714", "cheek": "#ff6b6b"},
}

CSS = """
.lit{animation:tw 5s ease-in-out infinite}
.ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.55}}
@keyframes ring{from{transform:scale(1);opacity:.9}to{transform:scale(4);opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def seed(s, salt=""):
    return int(hashlib.md5((s + salt).encode()).hexdigest(), 16)


def clean(s, limit=24):
    s = "".join(ch for ch in (s or "") if ch.isprintable()).strip()
    return s[:limit]


def esc(s):
    return html.escape(s, quote=True)


def sunflower(cx, cy, radius, n):
    for i in range(n):
        r = radius * math.sqrt((i + 0.5) / n)
        a = i * GOLDEN
        yield cx + r * math.cos(a), cy + r * math.sin(a)


def banny_face(cx, cy, s, t, extra=""):
    ex = 42 * s
    return f"""
  <g {extra}>
    <ellipse cx="{cx - 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t['cheek']}" opacity=".45"/>
    <ellipse cx="{cx + 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="{t['cheek']}" opacity=".45"/>
    <path d="M{cx - 95*s:.1f} {cy - 62*s:.1f} Q{cx:.1f} {cy - 84*s:.1f} {cx + 95*s:.1f} {cy - 62*s:.1f}"
          stroke="{t['ink']}" stroke-width="{20*s:.1f}" stroke-linecap="round" fill="none"/>
    <ellipse cx="{cx - ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t['ink']}"/>
    <ellipse cx="{cx + ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{t['ink']}"/>
    <circle cx="{cx - ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>
    <circle cx="{cx + ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>
  </g>"""


def load():
    if DATA.exists():
        return json.loads(DATA.read_text("utf-8"))
    return {"lights": []}


def save(d):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=2), "utf-8")


def add(d, login, body):
    """每个账号只能点一盏灯；返回 (状态, 第几盏)。"""
    for i, l in enumerate(d["lights"]):
        if l["login"].lower() == login.lower():
            return "repeat", i + 1
    msg = ""
    for line in (body or "").splitlines():
        line = line.strip()
        # 跳过 Issue 表单自动生成的标题行和「未填写」占位
        if not line or line.startswith("#") or line == "_No response_":
            continue
        msg = clean(line)
        break
    d["lights"].append({
        "login": clean(login, 39),
        "msg": msg,
        "at": datetime.now(CST).strftime("%Y-%m-%d"),
    })
    return "new", len(d["lights"])


def render(d, theme):
    t = THEMES[theme]
    W, H = 1200, 440
    cx, cy, R = 250, 220, 160
    lights = d["lights"]
    n = len(lights)
    pct = min(100, n * 100 // SLOTS)
    done = n >= SLOTS
    slots = list(sunflower(cx, cy, R, SLOTS))

    el = []
    # 还没点亮的位置：灰色小点，先描出 Banny 的轮廓
    for x, y in slots[n:]:
        el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{t["dim"]}"/>')
    if done:
        el.append(f'<circle cx="{cx}" cy="{cy}" r="{R - 6}" fill="{ORANGE}" opacity=".9"/>')

    # 已点亮的灯：从心口向外亮起；超过 300 盏后变成周围的光晕
    for i, l in enumerate(lights):
        k = seed(l["login"])
        color = ORANGES[k % len(ORANGES)]
        delay = (k % 50) / 10
        if i < SLOTS:
            x, y = slots[i]
            r = 5 + (k % 30) / 10
        else:
            ang = (k % 3600) / 3600 * 2 * math.pi
            rad = R + 16 + seed(l["login"], "r") % 40
            x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
            r = 2 + (k % 20) / 10
        el.append(f'<circle class="lit" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" '
                  f'style="animation-delay:-{delay:.1f}s"/>')
        if i == n - 1:   # 最新的一盏灯带一圈脉冲
            el.append(f'<circle class="ring" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" '
                      f'stroke="{ORANGE}" stroke-width="1.5" vector-effect="non-scaling-stroke"/>')

    # 脸：未完成时是 10% 的幽灵，300 盏灯后完整显现
    el.append(banny_face(cx, cy, R / 170, t, f'opacity="{1 if done else 0.1}"'))

    if done:
        headline = "谢谢你们，把一个孤独的人拼成了完整的样子。"
    elif n == 0:
        headline = "还没有人来过。你会是第一盏吗？"
    else:
        headline = "盏微光，已聚合于此。"

    tx = 560
    bar_end = tx + 580 * pct / 100
    rows = []
    recent = list(reversed(lights[-4:]))
    for j, l in enumerate(recent):
        y = 345 + 24 * j
        label = "@" + l["login"] + (f"  ·  {l['msg']}" if l.get("msg") else "")
        color = t["text"] if j == 0 else t["sub"]
        rows.append(f'<text x="{tx}" y="{y}" font-family="{MONO}" font-size="13" fill="{color}">{esc(label)}</text>')
        rows.append(f'<text x="1140" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["sub"]}">{esc(l["at"])}</text>')
    if not recent:
        rows.append(f'<text x="{tx}" y="345" font-family="{MONO}" font-size="13" fill="{t["sub"]}">↓ 点击下方链接，点亮第一盏灯</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="微光聚合计划：已有 {n} 盏灯">
<defs><clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs>
<style>{CSS}</style>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="{t['card']}"/>
  {''.join(el)}
  <text x="{tx}" y="70" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{ORANGE}">LIGHT A LAMP · 微光聚合计划</text>
  <text x="{tx - 4}" y="205" font-family="{SERIF}" font-size="150" font-weight="700" fill="{t['text']}">{n:04d}</text>
  <text x="{tx}" y="250" font-family="{SERIF}" font-size="22" fill="{t['text']}">{headline}</text>
  <text x="{tx}" y="290" font-family="{MONO}" font-size="12" fill="{t['sub']}">BANNY 已被拼出</text>
  <text x="1140" y="290" text-anchor="end" font-family="{MONO}" font-size="12" fill="{ORANGE}">{pct}%</text>
  <line x1="{tx}" y1="304" x2="1140" y2="304" stroke="{t['dim']}" stroke-width="2"/>
  <line x1="{tx}" y1="304" x2="{bar_end:.1f}" y2="304" stroke="{ORANGE}" stroke-width="2"/>
  {''.join(rows)}
</g>
</svg>"""


def main():
    d = load()
    status, index = "init", 0
    if "--init" not in sys.argv:
        login = os.environ.get("LOGIN", "").strip()
        if not login:
            sys.exit("LOGIN is required")
        status, index = add(d, login, os.environ.get("BODY", ""))
    save(d)
    ASSETS.mkdir(exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"lights-{theme}.svg").write_text(render(d, theme), encoding="utf-8")
    status_file = os.environ.get("STATUS_FILE")
    if status_file:
        Path(status_file).write_text(
            json.dumps({"status": status, "index": index, "n": len(d["lights"])}), "utf-8")
    print(f"✓ {status} · {len(d['lights'])} lights")


if __name__ == "__main__":
    main()
