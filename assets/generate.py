"""Generate the circuit-board themed SVG assets for the GitHub profile README."""
import math
import os
import sys
import textwrap
from html import escape

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONT = "ui-monospace, SFMono-Regular, 'Cascadia Code', 'JetBrains Mono', Consolas, 'Liberation Mono', Menlo, monospace"
BG = "#0d1117"
CHIP = "#161b22"
CHIP_EDGE = "#30363d"
DOT = "#1c2330"
COPPER = "#d4a24c"
COPPER_DIM = "#5c4720"
CYAN = "#00f5ff"
MAG = "#e100ff"
GREEN = "#00ff9c"
ORANGE = "#ffa116"
BLUE = "#7f9cff"
YELLOW = "#f5d90a"
TEXT = "#e6edf3"
MUTED = "#8b949e"


def svg(w, h, body, style="", bg=True):
    back = (f'<rect width="{w}" height="{h}" rx="16" fill="{BG}"/>'
            f'<rect width="{w}" height="{h}" rx="16" fill="url(#dots)"/>') if bg else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<style>
text {{ font-family: {FONT}; }}
@keyframes flow {{ to {{ stroke-dashoffset: -136; }} }}
@keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
@keyframes fadein {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
.pulse {{ fill: none; stroke-dasharray: 8 60; stroke-linecap: round; animation: flow linear infinite; }}
.blink {{ animation: blink 1.2s steps(1) infinite; }}
{style}
</style>
<defs>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{DOT}"/></pattern>
  <linearGradient id="sig" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAG}"/></linearGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
{back}
{body}
</svg>
'''


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def trace(d, color, dur, delay=0.0):
    """A dull copper trace with a bright pulse travelling along it."""
    return (f'<path d="{d}" fill="none" stroke="{COPPER_DIM}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="{d}" class="pulse" stroke="{color}" stroke-width="3" filter="url(#glow)" '
            f'style="animation-duration:{dur}s;animation-delay:-{delay}s"/>')


def via(x, y):
    return f'<circle cx="{x}" cy="{y}" r="6" fill="{BG}" stroke="{COPPER}" stroke-width="2.5"/>'


# ---------------------------------------------------------------- header
def header():
    W, H = 1200, 340
    cx, cy, cw, ch = 380, 95, 440, 150
    b = []
    top_pins = [cx + 30 + i * 38 for i in range(11)]
    side_pins = [cy + 30 + i * 30 for i in range(4)]
    # traces from top and bottom pins out to vias
    # Fan-out without crossings: outer pins turn closest to the chip,
    # pins nearer the centre turn further away.
    half = len(top_pins) // 2
    for i, x in enumerate(top_pins):
        if i == half:  # centre pin: straight up to a via
            b.append(trace(f"M{x} {cy - 16} V22", CYAN, 2.4))
            b.append(via(x, 22))
            continue
        k = i if i < half else len(top_pins) - 1 - i  # 0 = outermost
        dx = -1 if i < half else 1
        lvl = 68 - k * 12
        end = (600 + dx * (270 + k * 45))
        d_top = f"M{x} {cy - 16} V{lvl + 12} L{x + dx * 12} {lvl} H{end}"
        col = CYAN if i % 2 else MAG
        b.append(trace(d_top, col, 2.6 + (k % 3) * 0.5, i * 0.37))
        b.append(via(end, lvl))
        if dx < 0:  # bottom-left only; bottom-right holds the status line
            end_b = 600 - 240 - k * 30
            d_bot = f"M{x} {cy + ch + 16} V{H - lvl - 12} L{x - 12} {H - lvl} H{end_b}"
            b.append(trace(d_bot, MAG if k % 2 else CYAN, 3.1 + (k % 3) * 0.6, i * 0.53))
            b.append(via(end_b, H - lvl))
    for j, y in enumerate(side_pins):
        L = f"M{cx - 16} {y} H{cx - 70 - j * 18} L{cx - 90 - j * 18} {y + 20} H{60 + j * 30}"
        R = f"M{cx + cw + 16} {y} H{cx + cw + 70 + j * 18} L{cx + cw + 90 + j * 18} {y + 20} H{W - 60 - j * 30}"
        b.append(trace(L, CYAN, 3 + j * 0.4, j))
        b.append(trace(R, MAG, 3.2 + j * 0.4, j * 1.3))
        b.append(via(60 + j * 30, y + 20))
        b.append(via(W - 60 - j * 30, y + 20))
    # chip pins
    for x in top_pins:
        b.append(f'<rect x="{x - 5}" y="{cy - 16}" width="10" height="16" rx="2" fill="{COPPER}"/>')
        b.append(f'<rect x="{x - 5}" y="{cy + ch}" width="10" height="16" rx="2" fill="{COPPER}"/>')
    for y in side_pins:
        b.append(f'<rect x="{cx - 16}" y="{y - 5}" width="16" height="10" rx="2" fill="{COPPER}"/>')
        b.append(f'<rect x="{cx + cw}" y="{y - 5}" width="16" height="10" rx="2" fill="{COPPER}"/>')
    # chip body
    b.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="10" fill="{CHIP}" stroke="url(#sig)" stroke-width="2.5" filter="url(#glow)"/>')
    b.append(f'<circle cx="{cx + 20}" cy="{cy + 20}" r="5" fill="{CHIP_EDGE}"/>')
    b.append(f'<text x="{cx + 34}" y="{cy + 25}" font-size="12" fill="{MUTED}">U1 · YS-2006</text>')
    b.append(f'<text x="{cx + cw - 16}" y="{cy + ch - 14}" font-size="12" fill="{MUTED}" text-anchor="end">KPRIET · ECE · 2028</text>')
    b.append(f'<text x="600" y="{cy + 80}" font-size="50" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="4" filter="url(#glow)">YESHWANTH S</text>')
    b.append(f'<text x="600" y="{cy + 110}" font-size="16" fill="url(#sig)" text-anchor="middle" letter-spacing="2">AI/ML · EDGE AI · EMBEDDED · WEB</text>')
    # silkscreen + LEDs
    b.append(f'<text x="28" y="102" font-size="12" fill="{MUTED}" letter-spacing="1">YS-BOARD  REV 2026.12</text>')
    b.append(f'<text x="{W - 28}" y="102" font-size="12" fill="{MUTED}" text-anchor="end" letter-spacing="1">SENSOR → MODEL → SCREEN</text>')
    for k, (lbl, col, dur) in enumerate([("PWR", GREEN, 0), ("TX", CYAN, 0.7), ("RX", MAG, 1.1)]):
        x = 40 + k * 48
        anim = f' class="blink" style="animation-duration:{dur}s"' if dur else ""
        b.append(f'<circle cx="{x}" cy="{H - 34}" r="6" fill="{col}" filter="url(#glow)"{anim}/>')
        b.append(f'<text x="{x + 11}" y="{H - 30}" font-size="11" fill="{MUTED}">{lbl}</text>')
    # typed status line
    msg = "&gt; flashing TinyML to ESP32-S3 ... ok"
    tw = 39 * 8.4
    tx = W - 40 - tw
    b.append(f'<clipPath id="type"><rect x="{tx}" y="{H - 50}" height="24" width="0">'
             f'<animate attributeName="width" values="0;{tw};{tw};0" keyTimes="0;0.45;0.9;1" dur="7s" repeatCount="indefinite"/></rect></clipPath>')
    b.append(f'<text x="{tx}" y="{H - 31}" font-size="14" fill="{GREEN}" clip-path="url(#type)">{msg}</text>')
    b.append(f'<rect x="{W - 36}" y="{H - 45}" width="9" height="17" fill="{GREEN}" class="blink"/>')
    write("header.svg", svg(W, H, "\n".join(b)))


# ---------------------------------------------------------------- section header
def section(name, label, color=CYAN, color2=MAG):
    """Section title in a small IC package, with two straight PCB traces and
    a single glowing pulse running out to a via."""
    W, H = 1200, 80
    lw = 30 + (len(label) + 3) * 11.9 + 20
    x0, y0, ch = 10, 20, 40
    b = []
    # traces
    px = x0 + lw + 14
    ta = f"M{px} 32 H980 L996 16 H1150"
    tb = f"M{px} 48 H1020 L1036 64 H1180"
    for d, col, dur, dl in ((ta, color, 3.2, 0), (tb, color2, 3.8, 1.6)):
        b.append(f'<path d="{d}" fill="none" stroke="{COPPER_DIM}" stroke-width="2.5" stroke-linejoin="round"/>')
        b.append(f'<path d="{d}" class="beam" stroke="{col}" stroke-width="3" filter="url(#glow)" '
                 f'style="animation-duration:{dur}s;animation-delay:-{dl}s"/>')
    b.append(via(1150, 16))
    b.append(via(1180, 64))
    # SMD parts sitting on the traces
    b.append(f'<rect x="600" y="26" width="30" height="12" rx="2" fill="{CHIP}" stroke="{CHIP_EDGE}"/>'
             f'<rect x="600" y="26" width="7" height="12" fill="{COPPER}"/><rect x="623" y="26" width="7" height="12" fill="{COPPER}"/>')
    b.append(f'<rect x="780" y="42" width="24" height="12" rx="2" fill="#3a2f1f" stroke="{CHIP_EDGE}"/>'
             f'<rect x="780" y="42" width="6" height="12" fill="{COPPER}"/><rect x="798" y="42" width="6" height="12" fill="{COPPER}"/>')
    # output pads
    for y in (32, 48):
        b.append(f'<rect x="{x0 + lw}" y="{y - 4}" width="14" height="8" rx="2" fill="{COPPER}"/>')
    # top and bottom pins
    n = int((lw - 24) // 30)
    for k in range(n):
        x = x0 + 22 + k * 30
        b.append(f'<rect x="{x}" y="{y0 - 8}" width="8" height="8" rx="1.5" fill="{COPPER}"/>')
        b.append(f'<rect x="{x}" y="{y0 + ch}" width="8" height="8" rx="1.5" fill="{COPPER}"/>')
    # package
    b.append(f'<rect x="{x0}" y="{y0}" width="{lw}" height="{ch}" rx="7" fill="{CHIP}" stroke="{color}" stroke-width="2" filter="url(#glow)"/>')
    b.append(f'<circle cx="{x0 + 14}" cy="{y0 + 20}" r="4" fill="{color}" class="blink" style="animation-duration:1.8s"/>')
    b.append(f'<text x="{x0 + 30}" y="{y0 + 26}" font-size="18" font-weight="700" letter-spacing="1">'
             f'<tspan fill="{color}">//</tspan><tspan fill="{TEXT}"> {escape(label)}</tspan></text>')
    style = (".beam { fill: none; stroke-dasharray: 46 1400; stroke-linecap: round; animation: beam linear infinite; }"
             " @keyframes beam { from { stroke-dashoffset: 1446; } to { stroke-dashoffset: 0; } }")
    write(name, svg(W, H, "\n".join(b), style, bg=False))

# ---------------------------------------------------------------- project chip cards
def card(name, ref, title, tagline, desc, tags, metric, accent):
    W, H = 600, 270
    x0, y0, cw, ch = 40, 30, 520, 210
    b = []
    for i in range(6):
        y = y0 + 22 + i * 33
        b.append(f'<rect x="{x0 - 16}" y="{y - 4}" width="16" height="8" rx="2" fill="{COPPER}"/>')
        b.append(f'<rect x="{x0 + cw}" y="{y - 4}" width="16" height="8" rx="2" fill="{COPPER}"/>')
        b.append(f'<path d="M{x0 - 16} {y} H6" stroke="{COPPER_DIM}" stroke-width="2"/>')
        b.append(f'<path d="M{x0 + cw + 16} {y} H{W - 6}" stroke="{COPPER_DIM}" stroke-width="2"/>')
    b.append(f'<path d="M{x0 - 16} {y0 + 22} H6" class="pulse" stroke="{accent}" stroke-width="2" style="animation-duration:2.4s"/>')
    b.append(f'<path d="M{W - 6} {y0 + ch - 13} H{x0 + cw + 16}" class="pulse" stroke="{accent}" stroke-width="2" style="animation-duration:3.1s"/>')
    b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="10" fill="{CHIP}" stroke="{accent}" stroke-opacity="0.7" stroke-width="1.5"/>')
    b.append(f'<circle cx="{x0 + 24}" cy="{y0 + 24}" r="5" fill="{accent}" filter="url(#glow)" class="blink" style="animation-duration:1.6s"/>')
    b.append(f'<text x="{x0 + 38}" y="{y0 + 28}" font-size="12" fill="{MUTED}" letter-spacing="1">{ref}</text>')
    mw = len(metric) * 7.8 + 22
    b.append(f'<rect x="{x0 + cw - 20 - mw}" y="{y0 + 12}" width="{mw}" height="24" rx="12" fill="{BG}" stroke="{accent}"/>')
    b.append(f'<text x="{x0 + cw - 20 - mw / 2}" y="{y0 + 28.5}" font-size="13" font-weight="700" fill="{accent}" text-anchor="middle">{escape(metric)}</text>')
    b.append(f'<text x="{x0 + 24}" y="{y0 + 70}" font-size="24" font-weight="700" fill="{TEXT}">{escape(title)}</text>')
    b.append(f'<text x="{x0 + 24}" y="{y0 + 94}" font-size="14" fill="{accent}">{escape(tagline)}</text>')
    lines = textwrap.wrap(desc, 56)
    assert len(lines) <= 3, (name, lines)
    for i, line in enumerate(lines):
        b.append(f'<text x="{x0 + 24}" y="{y0 + 120 + i * 19}" font-size="13.5" fill="{MUTED}">{escape(line)}</text>')
    tx = x0 + 24
    for t in tags:
        tw = len(t) * 7.3 + 18
        b.append(f'<rect x="{tx}" y="{y0 + ch - 34}" width="{tw}" height="22" rx="5" fill="{BG}" stroke="{CHIP_EDGE}"/>')
        b.append(f'<text x="{tx + tw / 2}" y="{y0 + ch - 18.5}" font-size="12" fill="{TEXT}" text-anchor="middle">{escape(t)}</text>')
        tx += tw + 8
    assert tx < x0 + cw, name
    write(name, svg(W, H, "\n".join(b)))


# ---------------------------------------------------------------- skills pinout
def pinout():
    W, H = 1200, 620
    cx, cy, cw, ch = 440, 210, 320, 200
    b = []
    groups = {
        "left": ("LANGUAGES", CYAN, ["C", "C++", "Java", "Python", "JavaScript", "TypeScript", "Dart", "Kotlin"]),
        "right": ("AI / ML", MAG, ["Keras", "YOLOv8", "MediaPipe", "TinyML", "Edge Impulse", "Computer Vision", "Jupyter", "Colab"]),
        "top": ("WEB & APP", GREEN, ["React", "Angular", "FastAPI", "MySQL", "Firebase", "Flutter"]),
        "bottom": ("HARDWARE & TOOLS", COPPER, ["ESP32-S3", "Arduino", "AWS", "Git", "Figma", "Android Studio"]),
    }
    pin = 1
    # left
    _, col, items = groups["left"]
    for i, s in enumerate(items):
        y = cy + 18 + i * 23.5
        d = f"M{cx} {y} H{cx - 110}"
        b.append(trace(d, col, 2.2 + i * 0.15, i * 0.4))
        b.append(f'<rect x="{cx - 14}" y="{y - 4}" width="14" height="8" rx="2" fill="{COPPER}"/>')
        b.append(f'<circle cx="{cx - 110}" cy="{y}" r="4" fill="{col}"/>')
        b.append(f'<text x="{cx - 122}" y="{y + 5}" font-size="15" fill="{TEXT}" text-anchor="end">{escape(s)}</text>')
        b.append(f'<text x="{cx + 10}" y="{y + 4}" font-size="10" fill="{MUTED}">{pin}</text>')
        pin += 1
    # bottom
    _, col, items = groups["bottom"]
    for i, s in enumerate(items):
        x = cx + 35 + i * 50
        b.append(trace(f"M{x} {cy + ch} V{cy + ch + 50}", col, 2 + i * 0.2, i * 0.3))
        b.append(f'<rect x="{x - 4}" y="{cy + ch}" width="8" height="14" rx="2" fill="{COPPER}"/>')
        b.append(f'<circle cx="{x}" cy="{cy + ch + 50}" r="4" fill="{col}"/>')
        b.append(f'<text x="{x + 5}" y="{cy + ch + 62}" font-size="15" fill="{TEXT}" text-anchor="end" transform="rotate(-90 {x + 5} {cy + ch + 62})">{escape(s)}</text>')
        b.append(f'<text x="{x}" y="{cy + ch - 10}" font-size="10" fill="{MUTED}" text-anchor="middle">{pin}</text>')
        pin += 1
    # right (numbered bottom to top, like a real DIP/QFP)
    _, col, items = groups["right"]
    for i, s in enumerate(items):
        y = cy + 18 + i * 23.5
        d = f"M{cx + cw} {y} H{cx + cw + 110}"
        b.append(trace(d, col, 2.3 + i * 0.15, i * 0.5))
        b.append(f'<rect x="{cx + cw}" y="{y - 4}" width="14" height="8" rx="2" fill="{COPPER}"/>')
        b.append(f'<circle cx="{cx + cw + 110}" cy="{y}" r="4" fill="{col}"/>')
        b.append(f'<text x="{cx + cw + 122}" y="{y + 5}" font-size="15" fill="{TEXT}">{escape(s)}</text>')
        b.append(f'<text x="{cx + cw - 10}" y="{y + 4}" font-size="10" fill="{MUTED}" text-anchor="end">{pin + len(items) - 1 - 2 * i}</text>')
    pin += len(items)
    # top
    _, col, items = groups["top"]
    for i, s in enumerate(items):
        x = cx + 35 + i * 50
        b.append(trace(f"M{x} {cy} V{cy - 50}", col, 2.1 + i * 0.2, i * 0.35))
        b.append(f'<rect x="{x - 4}" y="{cy - 14}" width="8" height="14" rx="2" fill="{COPPER}"/>')
        b.append(f'<circle cx="{x}" cy="{cy - 50}" r="4" fill="{col}"/>')
        b.append(f'<text x="{x + 5}" y="{cy - 62}" font-size="15" fill="{TEXT}" transform="rotate(-90 {x + 5} {cy - 62})">{escape(s)}</text>')
        b.append(f'<text x="{x}" y="{cy + 18}" font-size="10" fill="{MUTED}" text-anchor="middle">{pin + len(items) - 1 - i}</text>')
    # chip
    b.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" fill="{CHIP}" stroke="url(#sig)" stroke-width="2.5" filter="url(#glow)"/>')
    b.append(f'<circle cx="{cx + 34}" cy="{cy + 40}" r="5" fill="{CHIP_EDGE}"/>')
    b.append(f'<text x="{cx + cw / 2}" y="{cy + 100}" font-size="44" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="3" filter="url(#glow)">YS-32</text>')
    b.append(f'<text x="{cx + cw / 2}" y="{cy + 128}" font-size="15" fill="url(#sig)" text-anchor="middle" letter-spacing="3">SKILL CORE</text>')
    b.append(f'<text x="{cx + cw / 2}" y="{cy + 152}" font-size="11" fill="{MUTED}" text-anchor="middle">28 I/O · 2024–2028</text>')
    # legend
    lx = 28
    for key in ("left", "top", "right", "bottom"):
        lbl, col, _ = groups[key]
        b.append(f'<rect x="{lx}" y="24" width="12" height="12" rx="2" fill="{col}"/>')
        b.append(f'<text x="{lx + 20}" y="35" font-size="13" fill="{MUTED}" letter-spacing="1">{escape(lbl)}</text>')
        lx += len(lbl) * 7.8 + 52
    b.append(f'<text x="{W - 28}" y="35" font-size="12" fill="{MUTED}" text-anchor="end">FIG. 1 — PINOUT (TOP VIEW)</text>')
    write("pinout.svg", svg(W, H, "\n".join(b)))


# ---------------------------------------------------------------- achievements test bench
def testbench():
    rows = [
        ("STEM Innovators", "1st Place"),
        ("IEEE PES SBC Project Presentation 2025", "3rd Place"),
        ("SRM SindhanAI Hackathon", "Finalist · Top 4"),
        ("Embrix Vegathon", "Finalist"),
        ("DSA practice", "600+ solved"),
        ("KPRIET Extracurricular Excellence", "2024–25"),
    ]
    W = 1200
    lh = 34
    H = 110 + (len(rows) + 2) * lh
    b = []
    b.append(f'<rect x="0" y="0" width="{W}" height="44" rx="16" fill="#161b22"/><rect x="0" y="28" width="{W}" height="16" fill="#161b22"/>')
    for k, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        b.append(f'<circle cx="{28 + k * 22}" cy="22" r="7" fill="{c}"/>')
    b.append(f'<text x="{W / 2}" y="27" font-size="13" fill="{MUTED}" text-anchor="middle">test_bench.log — achievements</text>')
    y = 86
    n = 0

    def line(content, y, n):
        return f'<g class="ln" style="animation-delay:{0.3 + n * 0.45:.2f}s"><text x="40" y="{y}" font-size="18" xml:space="preserve">{content}</text></g>'

    b.append(line(f'<tspan fill="{GREEN}">$</tspan><tspan fill="{TEXT}"> ./run_tests --suite=achievements</tspan>', y, n))
    y += lh + 6
    n += 1
    for name, result in rows:
        dots = "." * (46 - len(name))
        b.append(line(f'<tspan fill="{GREEN}" font-weight="700">[PASS]</tspan><tspan fill="{TEXT}"> {escape(name)} </tspan>'
                      f'<tspan fill="#3a4766">{dots}</tspan><tspan fill="{COPPER}" font-weight="700"> {escape(result)}</tspan>', y, n))
        y += lh
        n += 1
    y += 10
    b.append(line(f'<tspan fill="{GREEN}" font-weight="700">{len(rows)} passed</tspan><tspan fill="{MUTED}">, 0 failed · certifications: 7 · leadership roles: 2</tspan>', y, n))
    b.append(f'<rect x="40" y="{y + 16}" width="10" height="20" fill="{GREEN}" class="blink"/>')
    style = ".ln { animation: fadein 0.5s ease-out backwards; }"
    write("achievements.svg", svg(W, H, "\n".join(b), style))


header()
section("div-projects.svg", "PROJECTS", CYAN, MAG)
section("div-stack.svg", "TECH STACK", GREEN, CYAN)
section("div-achievements.svg", "ACHIEVEMENTS", COPPER, MAG)
section("div-stats.svg", "ACTIVITY", MAG, CYAN)

card("card-circuitsight.svg", "U2 · RESEARCH", "CircuitSight", "Can AI models read a circuit diagram?",
     "A benchmark of solver-verified schematic tasks, free-tier model results, and a web app to explore where models get circuits right and wrong.",
     ["Python", "LLM Eval", "Benchmark", "Web App"], "636 TASKS", CYAN)
card("card-kone.svg", "U3 · EDGE AI", "KONE AeroShaft AI", "Predictive maintenance for elevators",
     "ESP32-S3 with six sensors and an on-device neural net for 8 traction-motor fault classes. Cross-checked signals cut false alarms, no cloud needed.",
     ["C++", "ESP32-S3", "TinyML", "FFT"], "98.5% ACC", MAG)
card("card-pactly.svg", "U4 · WEB", "Pactly", "Every deal, sealed in chat",
     "Campus peer-to-peer app for tasks, buy/sell/rent and ride sharing. Live Deal Cards, Scam Guard before you pay, and Ride Rooms.",
     ["TypeScript", "Chat SDK", "Real-time"], "NEXCONN '26", GREEN)
card("card-calorie.svg", "U5 · VISION", "Real-Time Calorie Estimator", "Computer-vision fitness tracker",
     "Detects and classifies exercises live with pose estimation, estimates calories burned, and gives on-screen feedback.",
     ["Python", "MediaPipe", "Computer Vision"], "LIVE CV", ORANGE)
card("card-gesturex.svg", "U6 · WEARABLE", "GestureX Smart Glove", "Assistive communication & home automation",
     "Reads finger patterns with flex sensors and an MPU6050, sends them over Bluetooth, switches home relays, and flags help gestures and falls.",
     ["C++", "ESP32", "Bluetooth", "IMU"], "4 FLEX + IMU", BLUE)
card("card-triageiq.svg", "U7 · NLP", "TriageIQ", "AI search-term decision engine",
     "Sorts Google Ads search terms into Promote / Block / Ignore with confidence scores and explanations, flagging uncertain cases for review.",
     ["Python", "ML", "NLP"], "3-WAY TRIAGE", YELLOW)

pinout()
testbench()
print("ok", sorted(os.listdir(OUT)))
