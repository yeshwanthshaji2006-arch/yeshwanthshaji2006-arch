"""Generate the profile README graphics: an editorial, professional style
with light circuit-trace accents. Usage: python generate.py <output_dir>"""
import os
import sys
import textwrap
from html import escape

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Inter, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, 'Liberation Mono', Menlo, monospace"
BG = "#0b1220"
SURFACE = "#0f1829"
BORDER = "#1e2a3f"
TRACE = "#1f3346"
TEXT = "#e8eef6"
SOFT = "#b6c2d2"
MUTED = "#7d8ba1"
TEAL = "#5eead4"
AMBER = "#f5b84a"


def svg(w, h, body, style="", bg=True):
    back = f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>' if bg else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
.s {{ font-family: {SANS}; }}
.m {{ font-family: {MONO}; }}
.pulse {{ fill: none; stroke-dasharray: 10 220; stroke-linecap: round; animation: flow 5s linear infinite; }}
@keyframes flow {{ from {{ stroke-dashoffset: 230; }} to {{ stroke-dashoffset: 0; }} }}
{style}
</style>
<defs>
  <radialGradient id="halo" cx="0.85" cy="0.1" r="0.7"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.10"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
  <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{TRACE}" stop-opacity="0"/><stop offset="0.35" stop-color="{TRACE}"/></linearGradient>
</defs>
{back}
{body}
</svg>
'''


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def t(x, y, s, size, fill, cls="s", weight=400, anchor="start", spacing=0, extra=""):
    return (f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}" {extra}>{escape(s)}</text>')


def node(x, y, r=4, fill=BG, stroke=TEAL):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


# ------------------------------------------------------------------ header
def header():
    W, H = 1200, 400
    b = [f'<rect width="{W}" height="{H}" rx="18" fill="url(#halo)"/>']
    # light circuit motif, right side only
    paths = [
        f"M{W} 70 H1010 L980 100 H890",
        f"M{W} 110 H1040 L1010 140 H940 L920 160 H850",
        f"M{W} 150 H1070 L1050 170 H990",
        f"M{W} 200 H1020 L1000 220 H900",
        f"M{W} 240 H1090 L1060 270 H1000",
    ]
    ends = [(890, 100), (850, 160), (990, 170), (900, 220), (1000, 270)]
    for i, d in enumerate(paths):
        b.append(f'<path d="{d}" fill="none" stroke="{TRACE}" stroke-width="1.5"/>')
        b.append(f'<path d="{d}" class="pulse" stroke="{TEAL}" stroke-width="1.5" stroke-opacity="0.8" '
                 f'style="animation-duration:{4 + i * 0.9:.1f}s;animation-delay:-{i * 1.3:.1f}s"/>')
    for x, y in ends:
        b.append(node(x, y, 3.5, BG, "#2c4a60"))
    # text block
    b.append(t(64, 84, "ELECTRONICS & COMMUNICATION ENGINEERING  ·  KPRIET  ·  CLASS OF 2028", 12.5, TEAL, "m", 500, spacing=1.5))
    b.append(t(60, 160, "Yeshwanth S", 68, TEXT, weight=700, spacing=-1))
    b.append(t(64, 204, "Building intelligent systems, from the sensor to the screen.", 22, SOFT))
    b.append(t(64, 238, "AI / ML    ·    Edge AI & TinyML    ·    Embedded systems    ·    Full-stack web", 15, MUTED, "m"))
    # metric strip
    b.append(f'<line x1="64" y1="282" x2="{W - 64}" y2="282" stroke="{BORDER}"/>')
    metrics = [("636", "circuit tasks benchmarked"), ("98.5%", "on-device fault accuracy"),
               ("600+", "DSA problems solved"), ("8.57", "CGPA")]
    colw = (W - 128) / 4
    for i, (num, lbl) in enumerate(metrics):
        x = 64 + i * colw
        if i:
            b.append(f'<line x1="{x - 24}" y1="306" x2="{x - 24}" y2="360" stroke="{BORDER}"/>')
        b.append(t(x, 336, num, 32, TEXT, weight=700))
        b.append(t(x, 360, lbl, 13, MUTED, "m"))
    write("header.svg", svg(W, H, "\n".join(b)))


# ------------------------------------------------------------------ section title
def section(name, num, title):
    W, H = 1200, 72
    tw = len(title) * 13.8
    x1 = 112 + tw + 24
    b = [t(0, 46, num, 15, TEAL, "m", 600, spacing=1),
         t(40, 46, title, 28, TEXT, weight=700, spacing=-0.3),
         f'<path d="M{x1} 40 H{W - 150} L{W - 130} 20 H{W - 12}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>',
         f'<path d="M{x1} 40 H{W - 150} L{W - 130} 20 H{W - 12}" class="pulse" stroke="{TEAL}" stroke-width="1.5" style="animation-duration:6s"/>',
         node(x1, 40, 3.5), node(W - 12, 20, 3.5)]
    write(name, svg(W, H, "\n".join(b), bg=False))


# ------------------------------------------------------------------ project card
def card(name, eyebrow, title, desc, tags, metric, metric_lbl):
    W, H = 600, 260
    x0, y0 = 6, 6
    cw, ch = W - 12, H - 12
    b = [f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="16" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>',
         f'<path d="M{x0 + 1} 60 V{y0 + 22} Q{x0 + 1} {y0 + 1} {x0 + 22} {y0 + 1}" fill="none" stroke="{TEAL}" stroke-width="2"/>']
    b.append(t(34, 52, eyebrow, 12, TEAL, "m", 600, spacing=1.5))
    b.append(t(W - 34, 58, metric, 30, TEXT, weight=700, anchor="end"))
    b.append(t(W - 34, 80, metric_lbl, 11.5, MUTED, "m", anchor="end"))
    b.append(t(34, 112, title, 26, TEXT, weight=700, spacing=-0.3))
    lines = textwrap.wrap(desc, 68)
    assert len(lines) <= 3, (name, lines)
    for i, line in enumerate(lines):
        b.append(t(34, 146 + i * 22, line, 15, SOFT))
    b.append(f'<line x1="34" y1="{H - 52}" x2="{W - 34}" y2="{H - 52}" stroke="{BORDER}"/>')
    b.append(t(34, H - 26, "  ·  ".join(tags), 12.5, MUTED, "m"))
    if name != "card-triageiq.svg":
        b.append(t(W - 34, H - 26, "View repo →", 12.5, TEAL, "m", anchor="end"))
    write(name, svg(W, H, "\n".join(b), bg=False))


# ------------------------------------------------------------------ skills grid
def skills():
    W = 1200
    cols = [
        ("LANGUAGES", ["C", "C++", "Java", "Python", "JavaScript", "TypeScript", "Dart", "Kotlin"]),
        ("AI & ML", ["Keras", "YOLOv8", "MediaPipe", "TinyML", "Edge Impulse", "Computer Vision", "Jupyter", "Colab"]),
        ("WEB & APP", ["React", "Angular", "FastAPI", "MySQL", "Firebase", "Flutter", "Android Studio"]),
        ("HARDWARE & CLOUD", ["ESP32-S3", "Arduino", "AWS", "Git", "Figma"]),
    ]
    colw = 288
    gap = 16
    b = []
    max_y = 0
    trace_y = 22
    xs = [i * (colw + gap) + 6 for i in range(4)]
    b.append(f'<path d="M{xs[0] + 20} {trace_y} H{xs[-1] + 20}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>')
    b.append(f'<path d="M{xs[0] + 20} {trace_y} H{xs[-1] + 20}" class="pulse" stroke="{TEAL}" stroke-width="1.5" style="animation-duration:7s"/>')
    body = []
    for x, (head, items) in zip(xs, cols):
        body.append(f'<path d="M{x + 20} {trace_y} V60" stroke="{BORDER}" stroke-width="1.5"/>')
        body.append(node(x + 20, trace_y, 4))
        body.append(t(x + 34, 66, head, 12.5, TEAL, "m", 600, spacing=1.5))
        px, py = x + 20, 88
        for it in items:
            pw = len(it) * 7.9 + 26
            if px + pw > x + colw:
                px, py = x + 20, py + 40
            body.append(f'<rect x="{px}" y="{py}" width="{pw}" height="30" rx="15" fill="{SURFACE}" stroke="{BORDER}"/>')
            body.append(t(px + pw / 2, py + 20, it, 14, SOFT, anchor="middle"))
            px += pw + 8
        max_y = max(max_y, py + 30)
    H = max_y + 6
    write("skills.svg", svg(W, H, "\n".join(b + body), bg=False))


# ------------------------------------------------------------------ recognition grid
def recognition():
    tiles = [
        ("1st", "STEM Innovators", "First place"),
        ("3rd", "IEEE PES SBC 2025", "Project presentation"),
        ("Top 4", "SRM SindhanAI Hackathon", "Finalist"),
        ("Final", "Embrix Vegathon", "Finalist"),
        ("600+", "DSA practice", "Problems solved"),
        ("Award", "KPRIET Excellence", "Extracurricular · 2024–25"),
    ]
    W = 1200
    tw, th, gap = 384, 104, 24
    b = []
    for i, (rank, name, sub) in enumerate(tiles):
        x = (i % 3) * (tw + gap)
        y = (i // 3) * (th + gap) + 4
        b.append(f'<rect x="{x + 1}" y="{y}" width="{tw - 2}" height="{th}" rx="14" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>')
        b.append(t(x + 28, y + 64, rank, 30, AMBER, weight=700))
        b.append(f'<line x1="{x + 124}" y1="{y + 26}" x2="{x + 124}" y2="{y + th - 26}" stroke="{BORDER}"/>')
        b.append(t(x + 144, y + 48, name, 17, TEXT, weight=600))
        b.append(t(x + 144, y + 72, sub, 13, MUTED, "m"))
    H = 2 * th + gap + 8
    write("recognition.svg", svg(W, H, "\n".join(b), bg=False))


header()
section("sec-work.svg", "01", "Selected work")
section("sec-stack.svg", "02", "Toolkit")
section("sec-recognition.svg", "03", "Recognition")
section("sec-activity.svg", "04", "Activity")

card("card-circuitsight.svg", "RESEARCH · LLM EVALUATION", "CircuitSight",
     "Can AI models read a circuit diagram? A benchmark of solver-verified schematic tasks, free-tier model results, and a web app to explore them.",
     ["Python", "LLM Eval", "Web App"], "636", "verified tasks")
card("card-kone.svg", "EDGE AI · PREDICTIVE MAINTENANCE", "KONE AeroShaft AI",
     "ESP32-S3 with six sensors and an on-device neural net that catches 8 elevator motor fault classes early, with no cloud needed.",
     ["C++", "ESP32-S3", "TinyML", "FFT"], "98.5%", "val. accuracy")
card("card-pactly.svg", "WEB · NEXCONN BUILD CHALLENGE", "Pactly",
     "Every deal, sealed in chat. Campus peer-to-peer app for tasks, buy/sell/rent and ride sharing, with Live Deal Cards and Scam Guard.",
     ["TypeScript", "Chat SDK", "Real-time"], "3-in-1", "campus platform")
card("card-calorie.svg", "COMPUTER VISION · FITNESS", "Real-Time Calorie Estimator",
     "Detects and classifies exercises live with pose estimation, estimates calories burned, and gives on-screen feedback.",
     ["Python", "MediaPipe", "ML"], "Live", "pose tracking")
card("card-gesturex.svg", "WEARABLE · ASSISTIVE TECH", "GestureX Smart Glove",
     "Reads finger patterns with flex sensors and an MPU6050, controls home relays over Bluetooth, and flags help gestures and falls.",
     ["C++", "ESP32", "Bluetooth", "IMU"], "5", "on-glove sensors")
card("card-triageiq.svg", "NLP · DECISION ENGINE", "TriageIQ",
     "Sorts Google Ads search terms into Promote, Block or Ignore with confidence scores and explanations, flagging uncertain cases for review.",
     ["Python", "ML", "NLP"], "3-way", "explainable triage")

skills()
recognition()
print("ok", sorted(os.listdir(OUT)))
