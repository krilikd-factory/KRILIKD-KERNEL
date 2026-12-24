#!/usr/bin/env python3
"""KRILIKD cover: one vector scene (HTML + SVG) rendered by Chromium (render.js).

usage: build_banner.py [card|readme] > banner.html
card 1672x941 (Telegram / module-card ratio), readme 2560x1440. Palette and lettering are the
ones of the ASB and KriZygisk covers: near-black green, emerald #00f0b4, mint #65efc9, and
Liquid Glass titles.
"""
import math
import sys

V = sys.argv[1] if len(sys.argv) > 1 else "card"
W, H = (1672, 941) if V == "card" else (2560, 1440)
S = W / 1672
CX, CY = W / 2, H * 0.60


def f(x):
    return f"{x:.1f}"


rays = []
for i in range(56):
    a = -math.pi / 2 + (i - 27.5) / 27.5 * math.pi
    L = W * 1.2
    op = 0.04 + 0.09 * (0.5 + 0.5 * math.sin(i * 1.7))
    rays.append(f'<line x1="{f(CX)}" y1="{f(CY)}" x2="{f(CX+math.cos(a)*L)}" y2="{f(CY+math.sin(a)*L)}" stroke="#00f0b4" stroke-opacity="{op:.3f}" stroke-width="{f((0.8+(i%3)*0.5)*S)}"/>')

# circuit traces leaving the chip on all four sides
chip = 300 * S
traces = []
for side in ("l", "r", "t", "b"):
    for k in range(-3, 4):
        off = k * 34 * S
        if side in "lr":
            sx = CX + (-1 if side == "l" else 1) * chip / 2
            sy = CY + off
            d = -1 if side == "l" else 1
            x1 = sx + d * (60 + abs(k) * 18) * S
            y2 = sy + (k * 26 * S)
            xe = 0 if side == "l" else W
            pts = f"{f(sx)},{f(sy)} {f(x1)},{f(sy)} {f(x1 + d*60*S)},{f(y2)} {f(xe)},{f(y2)}"
            node = (x1, sy)
        else:
            if side == "t" and abs(k) > 2:
                continue
            sx = CX + off
            sy = CY + (-1 if side == "t" else 1) * chip / 2
            d = -1 if side == "t" else 1
            y1 = sy + d * (50 + abs(k) * 16) * S
            x2 = sx + k * 40 * S
            ye = CY - 260 * S if side == "t" else H
            pts = f"{f(sx)},{f(sy)} {f(sx)},{f(y1)} {f(x2)},{f(y1 + d*50*S)} {f(x2)},{f(ye)}"
            node = (sx, y1)
        op = 0.85 - abs(k) * 0.12
        traces.append(f'<polyline points="{pts}" fill="none" stroke="#00f0b4" stroke-opacity="{op*0.7:.2f}" stroke-width="{f(2.4*S)}" filter="url(#glow)"/>')
        traces.append(f'<circle cx="{f(node[0])}" cy="{f(node[1])}" r="{f(5*S)}" fill="#04140e" stroke="#65efc9" stroke-width="{f(2*S)}"/>')

pins = []
for k in range(-3, 4):
    o = k * 34 * S
    for (x, y, w, h) in ((CX - chip/2 - 14*S, CY + o - 5*S, 14*S, 10*S), (CX + chip/2, CY + o - 5*S, 14*S, 10*S),
                         (CX + o - 5*S, CY - chip/2 - 14*S, 10*S, 14*S), (CX + o - 5*S, CY + chip/2, 10*S, 14*S)):
        pins.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(2*S)}" fill="url(#pin)"/>')

fy = H * 0.93
rings = "".join(f'<ellipse cx="{f(CX)}" cy="{f(fy)}" rx="{f(r*S)}" ry="{f(r*S*0.14)}" fill="none" stroke="#00f0b4" stroke-opacity="{o}" stroke-width="{f(w*S)}"/>'
                for r, o, w in ((240, .45, 2.6), (360, .28, 2), (500, .16, 1.4), (660, .09, 1)))

if V == "card":
    t1, t2, fs1, fs2, ls1 = 54, 190, 128, 40, 18
    # Every feature of the KRILIKD family, six glass pills a side.
    ys = (266, 360, 454, 548, 642, 736)
    left = ("🔑 <b>KernelSU</b> Next", "🛡 <b>SUSFS</b> · NoMount", "🕵️ <b>VPN Hide</b> · Ptrace fix",
            "🧱 <b>Baseband</b> Guard", "🔌 <b>USB</b> Arsenal · SDP 900 mA",
            "🧪 <b>Boot check</b> in every build")
    right = ("⚙️ <b>BORE</b> + ADIOS", "🚪 <b>Exec gate</b> for KriZygisk", "😴 <b>Calmer sleep</b> · alarms first",
             "🔋 <b>Re-Kernel</b> · Wakeup blocker",
             "🌐 <b>NET</b> · BBR · CAKE", "🧬 <b>BPF</b> · NTSync · DroidSpaces")
    chips = [("left", 70, y, t) for y, t in zip(ys, left)] + [("right", 70, y, t) for y, t in zip(ys, right)]
else:
    t1, t2, fs1, fs2, ls1 = 54, 190, 128, 40, 18
    chips = [("left", 150, 360, "🔑 <b>KernelSU</b> Next"), ("left", 150, 650, "🛡 <b>SUSFS</b> · NoMount"),
             ("right", 150, 360, "⚙️ <b>BORE</b> + ADIOS"), ("right", 150, 650, "🚪 <b>Exec gate</b> for KriZygisk")]

chip_html = "".join(f'<div class="chip" style="{side}:{f(x*S)}px;top:{f(y*S)}px">{txt}</div>' for side, x, y, txt in chips)

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#010805}}
svg{{position:absolute;inset:0}}
.t{{position:absolute;left:0;right:0;text-align:center;font-family:"Inter Display";white-space:nowrap;line-height:1}}
.g{{color:transparent;background:linear-gradient(180deg,rgba(255,255,255,.98) 0%,rgba(236,255,248,.88) 40%,rgba(160,255,220,.66) 72%,rgba(0,240,180,.55) 100%);-webkit-background-clip:text;background-clip:text;
  -webkit-text-stroke:var(--sw) rgba(255,255,255,.6);filter:drop-shadow(0 1px 0 rgba(255,255,255,.35)) drop-shadow(0 calc(var(--fs)*.05) calc(var(--fs)*.14) rgba(0,0,0,.6)) drop-shadow(0 0 calc(var(--fs)*.22) rgba(0,240,180,.32))}}
.hl{{color:transparent;background:linear-gradient(180deg,rgba(255,255,255,.9),rgba(255,255,255,0) 40%);-webkit-background-clip:text;background-clip:text;mix-blend-mode:screen}}
.chipbox{{position:absolute;left:{f(CX-chip/2)}px;top:{f(CY-chip/2)}px;width:{f(chip)}px;height:{f(chip)}px;border-radius:{f(54*S)}px;
  backdrop-filter:blur({f(16*S)}px) saturate(170%) brightness(1.1);background:linear-gradient(160deg,rgba(255,255,255,.20),rgba(255,255,255,.05) 50%,rgba(0,240,180,.10));
  box-shadow:inset 0 {f(3*S)}px 0 rgba(255,255,255,.6),inset 0 0 0 {f(2*S)}px rgba(200,255,240,.32),inset 0 -{f(20*S)}px {f(40*S)}px rgba(0,240,180,.18),0 {f(30*S)}px {f(80*S)}px rgba(0,0,0,.55),0 0 {f(90*S)}px rgba(0,240,180,.30)}}
.chipbox::before{{content:"";position:absolute;inset:{f(16*S)}px;border-radius:{f(40*S)}px;box-shadow:inset 0 0 0 {f(1.5*S)}px rgba(101,239,201,.45)}}
.chipbox::after{{content:"";position:absolute;left:8%;top:6%;width:60%;height:28%;border-radius:50%;background:linear-gradient(180deg,rgba(255,255,255,.35),rgba(255,255,255,0));filter:blur({f(2*S)}px)}}
.mono{{position:absolute;left:{f(CX-chip/2)}px;top:{f(CY-chip/2+chip*0.18)}px;width:{f(chip)}px;text-align:center;font:900 {f(170*S)}px/1 "Inter Display"}}
.chip{{position:absolute;padding:{f(14*S)}px {f(26*S)}px;border-radius:{f(26*S)}px;font:600 {f(26*S)}px "Inter Display";letter-spacing:{f(1*S)}px;color:#eafff8;
  backdrop-filter:blur({f(14*S)}px) saturate(160%);background:linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.04));
  box-shadow:inset 0 {f(2*S)}px 0 rgba(255,255,255,.45),inset 0 0 0 {f(1.5*S)}px rgba(255,255,255,.2),0 {f(16*S)}px {f(40*S)}px rgba(0,0,0,.45)}}
.chip b{{color:#00f0b4;font-weight:800}}
</style></head><body>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
 <radialGradient id="bg" cx="50%" cy="58%" r="75%"><stop offset="0" stop-color="#0d4a34"/><stop offset=".35" stop-color="#06261b"/><stop offset=".75" stop-color="#02120c"/><stop offset="1" stop-color="#010805"/></radialGradient>
 <radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#00f0b4" stop-opacity=".5"/><stop offset=".5" stop-color="#00f0b4" stop-opacity=".12"/><stop offset="1" stop-color="#00f0b4" stop-opacity="0"/></radialGradient>
 <pattern id="dots" width="{f(18*S)}" height="{f(18*S)}" patternUnits="userSpaceOnUse"><circle cx="{f(9*S)}" cy="{f(9*S)}" r="{f(1.3*S)}" fill="#00f0b4" fill-opacity=".22"/></pattern>
 <radialGradient id="dotMask" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></radialGradient>
 <mask id="dm"><rect width="{W}" height="{H}" fill="url(#dotMask)"/></mask>
 <linearGradient id="pin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9fff4"/><stop offset="1" stop-color="#3fbf96"/></linearGradient>
 <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{f(3*S)}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="bigGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="{f(16*S)}"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g>{''.join(rays)}</g>
<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dm)"/>
<ellipse cx="{f(CX)}" cy="{f(CY)}" rx="{f(520*S)}" ry="{f(360*S)}" fill="url(#halo)"/>
{rings}
<ellipse cx="{f(CX)}" cy="{f(fy)}" rx="{f(240*S)}" ry="{f(40*S)}" fill="#00f0b4" opacity=".22" filter="url(#bigGlow)"/>
<g>{''.join(traces)}</g>
<g>{''.join(pins)}</g>
</svg>
<div class="chipbox"></div>
<div class="mono t g" style="--fs:{f(170*S)}px;--sw:{f(1.6*S)}px">K</div>
<div class="mono t hl">K</div>
<div class="t g" style="top:{f(t1*S)}px;padding-left:{f(ls1*S)}px;font-size:{f(fs1*S)}px;font-weight:900;letter-spacing:{f(ls1*S)}px;--fs:{f(fs1*S)}px;--sw:{f(1.4*S)}px">KRILIKD</div>
<div class="t hl" style="top:{f(t1*S)}px;padding-left:{f(ls1*S)}px;font-size:{f(fs1*S)}px;font-weight:900;letter-spacing:{f(ls1*S)}px">KRILIKD</div>
<div class="t g" style="top:{f(t2*S)}px;font-size:{f(fs2*S)}px;font-weight:700;letter-spacing:{f(5*S)}px;--fs:{f(fs2*S)}px;--sw:{f(.9*S)}px">KERNEL · for ONEPLUS</div>
<div class="t hl" style="top:{f(t2*S)}px;font-size:{f(fs2*S)}px;font-weight:700;letter-spacing:{f(5*S)}px">KERNEL · for ONEPLUS</div>
{chip_html}
</body></html>
'''
sys.stdout.write(html)
