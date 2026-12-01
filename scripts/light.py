#!/usr/bin/env python3
"""
微光聚合计划：每有一位访客点灯，就点亮 Banny 身上的一个光点。
本地初始化：python scripts/light.py --init
Actions 中：LOGIN=xxx BODY=xxx STATUS_FILE=/tmp/light.json python scripts/light.py
"""
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from kit import ORANGE, ORANGES, measure, runs, sunflower, svg, text

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "lights.json"
OUT = ROOT / "assets" / "lights.svg"

SLOTS = 300
BASE = 65                       # 预置底灯：画面从 65 盏开始，不显示 0
CST = timezone(timedelta(hours=8))
INK, MUTE, DIM, CORE = "#F5EFE6", "#A39684", "#6B6054", "#FFE3B8"

CSS = """
.un{fill:#F5EFE6;opacity:.13}
.tw{animation:tw 4s ease-in-out infinite}
.fl{animation:fl 3.2s ease-in-out infinite}
.wait{transform-box:fill-box;transform-origin:center;animation:wait 2.2s ease-out infinite}
.wait2{animation-delay:1.1s}
.core{animation:core 2.2s ease-in-out infinite}
.btn{animation:btn 2.8s ease-in-out infinite}
.z{opacity:0;animation:z 6s ease-in-out infinite}
.z2{animation-delay:2s}.z3{animation-delay:4s}
@keyframes tw{0%,100%{opacity:.08}50%{opacity:.42}}
@keyframes fl{0%,100%{opacity:1}40%{opacity:.7}60%{opacity:.92}}
@keyframes wait{from{transform:scale(1);opacity:.9}to{transform:scale(5);opacity:0}}
@keyframes core{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes btn{0%,100%{opacity:.3}50%{opacity:.85}}
@keyframes z{0%{opacity:0;transform:translate(0,0)}20%{opacity:.6}100%{opacity:0;transform:translate(18px,-46px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.z{opacity:.4}}
"""


def seed(s, salt=""):
    return int(hashlib.md5((s + salt).encode()).hexdigest(), 16)


def clean(s, limit=24):
    s = "".join(ch for ch in (s or "") if ch.isprintable()).strip()
    return s[:limit]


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
    d["lights"].append({"login": clean(login, 39), "msg": msg,
                        "at": datetime.now(CST).strftime("%Y-%m-%d")})
    return "new", len(d["lights"])


def sleeping_face(cx, cy, s):
    ex = 42 * s

    def eye(x):
        return (f'<path d="M{x - 16*s:.1f} {cy + 6*s:.1f} Q{x:.1f} {cy + 22*s:.1f} {x + 16*s:.1f} {cy + 6*s:.1f}" '
                f'stroke="{INK}" stroke-opacity=".34" stroke-width="{5*s:.1f}" stroke-linecap="round" fill="none"/>')

    return (
        f'<path d="M{cx - 95*s:.1f} {cy - 62*s:.1f} Q{cx:.1f} {cy - 84*s:.1f} {cx + 95*s:.1f} {cy - 62*s:.1f}" '
        f'stroke="{INK}" stroke-opacity=".16" stroke-width="{18*s:.1f}" stroke-linecap="round" fill="none"/>'
        + eye(cx - ex) + eye(cx + ex)
        + f'<ellipse cx="{cx - 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="#FF8A8A" opacity=".1"/>'
        + f'<ellipse cx="{cx + 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="#FF8A8A" opacity=".1"/>'
    )


def awake_face(cx, cy, s):
    ex, ink = 42 * s, "#141414"
    return (
        f'<ellipse cx="{cx - 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="#ff5c5c" opacity=".45"/>'
        f'<ellipse cx="{cx + 100*s:.1f}" cy="{cy + 52*s:.1f}" rx="{28*s:.1f}" ry="{14*s:.1f}" fill="#ff5c5c" opacity=".45"/>'
        f'<path d="M{cx - 95*s:.1f} {cy - 62*s:.1f} Q{cx:.1f} {cy - 84*s:.1f} {cx + 95*s:.1f} {cy - 62*s:.1f}" '
        f'stroke="{ink}" stroke-width="{20*s:.1f}" stroke-linecap="round" fill="none"/>'
        f'<ellipse cx="{cx - ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{ink}"/>'
        f'<ellipse cx="{cx + ex:.1f}" cy="{cy + 5*s:.1f}" rx="{15*s:.1f}" ry="{32*s:.1f}" fill="{ink}"/>'
        f'<circle cx="{cx - ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>'
        f'<circle cx="{cx + ex + 4*s:.1f}" cy="{cy - 12*s:.1f}" r="{5*s:.1f}" fill="#fff"/>'
    )


def render(d):
    W, H = 1200, 600
    cx, cy, R = 320, 300, 190
    s = R / 170
    lights = d["lights"]
    n = len(lights)                       # 真实访客点灯数
    total = BASE + n                      # 画面总数 = 底灯 + 访客灯
    done = total >= SLOTS
    p = min(total, SLOTS) / SLOTS
    slots = list(sunflower(cx, cy, R, SLOTS))

    unlit, halos, cores, extra = [], [], [], []

    def lamp(x, y, login, small=False):
        k = seed(login)
        halos.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if small else 9}" fill="{ORANGES[k % 5]}"/>')
        r = (1.8 if small else 2.6) + (k % 12) / 10
        cores.append(f'<circle class="fl" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{CORE}" '
                     f'style="animation-delay:-{(k % 32) / 10:.1f}s"/>')

    for i, (x, y) in enumerate(slots):
        if i < BASE:
            lamp(x, y, f"banny-base-{i}")                   # 预置底灯
        elif i < total:
            lamp(x, y, lights[i - BASE]["login"])           # 访客的灯
        elif i > total:
            tw = i % 9 == 0
            style = f' style="animation-delay:-{(i * .37) % 4:.1f}s"' if tw else ""
            unlit.append(f'<circle class="un{" tw" if tw else ""}" cx="{x:.1f}" cy="{y:.1f}" r="1.9"{style}/>')
    # 满 300 盏之后，新的访客灯变成 Banny 周围的光晕
    for l in lights[SLOTS - BASE:]:
        k = seed(l["login"])
        ang = (k % 3600) / 3600 * 2 * math.pi
        rad = R + 44 + seed(l["login"], "r") % 60
        lamp(cx + rad * math.cos(ang), cy + rad * math.sin(ang), l["login"], small=True)

    # 留给下一位访客的位置
    if not done:
        x, y = slots[total]
        lx, ly = cx + R + 34, cy - R + 6
        extra += [
            f'<path d="M{x:.1f} {y:.1f} Q{lx - 40:.1f} {y:.1f} {lx} {ly}" stroke="{INK}" stroke-opacity=".3" '
            f'stroke-dasharray="2 5" fill="none"/>',
            f'<circle cx="{lx}" cy="{ly}" r="2" fill="{INK}" opacity=".5"/>',
            text("这一盏，留给你", lx + 10, ly + 5, 14, "light", INK, track=2),
            f'<circle class="wait" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="none" stroke="{ORANGE}" '
            f'stroke-width="1.5" vector-effect="non-scaling-stroke"/>',
            f'<circle class="wait wait2" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="none" stroke="{ORANGE}" '
            f'stroke-width="1.5" vector-effect="non-scaling-stroke"/>',
            f'<circle class="core" cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{CORE}"/>',
        ]
        zx, zy = cx + R * .62, cy - R * .78
        for j in range(3):
            extra.append(f'<g class="z z{j + 1}">'
                         f'{text("z", zx + 14 * j, zy - 16 * j, 14 + 6 * j, "medium", INK)}</g>')

    # 进度环
    rr = R + 24
    C = 2 * math.pi * rr
    ring = [f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{INK}" stroke-opacity=".08"/>']
    if total:
        ring.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{ORANGE}" stroke-width="2" '
                    f'stroke-linecap="round" stroke-dasharray="{C * p:.1f} {C:.1f}" '
                    f'transform="rotate(-90 {cx} {cy})"/>')
    ring.append(text(f"{min(total, SLOTS)} / {SLOTS}", cx, cy + rr + 28, 11, "medium", MUTE, track=3, anchor="middle"))

    # 右侧文字
    tx = 690
    if done:
        title, sub = "Banny 醒了。", "谢谢你们，把一个孤独的人拼成了完整的样子。"
        number, tail, label = f"{total:03d}", "仍在继续发光。", "再添一盏"
    else:
        title, sub = "Banny 睡着了。", "每一盏灯，都会让它离醒来近一点。"
        number, tail, label = f"{total + 1:03d}", "留给你。", "点亮它"
    right = [
        text("LIGHT A LAMP  ·  微光聚合计划", tx, 128, 12, "medium", ORANGE, track=5),
        text(title, tx, 190, 34, "light", INK, track=2),
        text(sub, tx, 228, 18, "light", MUTE, track=2),
        runs([("共" if done else "第", 30, "light", INK), (number, 132, "heavy", "url(#num)"),
              ("盏", 30, "light", INK)], tx - 4, 372, track=10),
        text(tail, tx, 420, 28, "light", INK, track=4),
    ]
    bx, by, bw, bh = tx, 456, 212, 60
    right += [
        f'<rect class="btn" x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="30" fill="{ORANGE}" filter="url(#bloom)"/>',
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="30" fill="url(#pill)"/>',
        text(label, bx + 86, by + 38, 20, "heavy", "#1A0F06", track=6, anchor="middle"),
        f'<path d="M{bx + 146} {by + 30} h22 m-8 -8 l8 8 l-8 8" stroke="#1A0F06" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
        text("每人一盏  ·  可留一句话", bx + bw + 26, by + 26, 13, "regular", MUTE, track=1),
        text("点击这张卡片的任意位置", bx + bw + 26, by + 48, 13, "regular", DIM, track=1),
    ]
    y0 = 560
    if lights:
        right.append(text("最近点亮", tx, y0, 11, "medium", DIM, track=4))
        x = tx + 84
        for j, l in enumerate(reversed(lights[-3:])):
            lab = "@" + l["login"] + (f"「{l['msg']}」" if l.get("msg") else "")
            w = measure(lab, 14, "light", 1)
            if x + w > W - 40:
                break
            right.append(text(lab, x, y0 + 1, 14, "light", INK if j == 0 else MUTE, track=1))
            x += w + 28
    else:
        right.append(text(f"底光已亮 {BASE} 盏。第 {total + 1} 盏，也许就是你。", tx, y0, 14, "light", MUTE, track=2))

    defs = (
        "<defs>"
        f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath>'
        '<radialGradient id="night" cx=".27" cy=".5" r=".85"><stop offset="0" stop-color="#2A1D12"/>'
        '<stop offset=".55" stop-color="#140F0B"/><stop offset="1" stop-color="#0A0806"/></radialGradient>'
        f'<radialGradient id="warmth"><stop offset="0" stop-color="{ORANGE}"/>'
        f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="num" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFEBCC"/>'
        f'<stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
        '<linearGradient id="pill" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFC27A"/>'
        '<stop offset="1" stop-color="#FF7A12"/></linearGradient>'
        '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4.5"/></filter>'
        '<filter id="bloom" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="14"/></filter>'
        "</defs>"
    )
    body = "".join([
        defs,
        '<g clip-path="url(#clip)">',
        f'<rect width="{W}" height="{H}" fill="url(#night)"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{R + 130}" fill="url(#warmth)" opacity="{.05 + .3 * p:.2f}"/>',
        "".join(ring),
        "".join(unlit),
        f'<circle cx="{cx}" cy="{cy}" r="{R - 4}" fill="{ORANGE}" opacity=".9"/>' if done else "",
        f'<g filter="url(#blur)" opacity=".6">{"".join(halos)}</g>',
        "".join(cores),
        awake_face(cx, cy, s) if done else sleeping_face(cx, cy, s),
        "".join(extra),
        "".join(right),
        "</g>",
    ])
    alt = f"微光聚合计划：已有 {total} 盏灯。点击这里，点亮属于你的那一盏。"
    return svg(W, H, alt, body, CSS)


def main():
    d = load()
    status, index = "init", 0
    if "--init" not in sys.argv:
        login = os.environ.get("LOGIN", "").strip()
        if not login:
            sys.exit("LOGIN is required")
        status, index = add(d, login, os.environ.get("BODY", ""))
    save(d)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(render(d), encoding="utf-8")
    status_file = os.environ.get("STATUS_FILE")
    if status_file:
        Path(status_file).write_text(
            json.dumps({"status": status, "index": index, "display_index": BASE + index, "n": len(d["lights"])}), "utf-8")
    print(f"✓ {status} · {len(d['lights'])} lights")


if __name__ == "__main__":
    main()
