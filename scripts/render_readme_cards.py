#!/usr/bin/env python3
"""
Renderiza os cards SVG animados do perfil do GitHub em cards/.

Arquitetura autoral inspirada no design editorial suíço do portfólio de Igor Barduzzi:
- Hero assimétrico dividido (62% card escuro #121413 + 38% diagrama vetorial animado #F4F2EC)
- Matriz de Stack & Formação em 3 colunas (sem métricas forçadas nem heatmap duplicado)
- Grade 2x2 de projetos públicos com micro-animações técnicas próprias para cada repositório
- Fontes subset WOFF embutidas em base64: Space Grotesk, Plus Jakarta Sans e JetBrains Mono
- Respeita prefers-reduced-motion e possui modo STATIC=1 para pré-visualização.
"""
import base64
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")

# ---- tokens da identidade visual --------------------------------------------
DARK = "#121413"
DARK_ELEV = "#1A1E1C"
DARK_RULE = "#252B28"
INK_LIGHT = "#F4F2EC"
INK_LIGHT_SOFT = "#A8B0AC"
INK_LIGHT_MUTED = "#727C77"

PAPER = "#F4F2EC"
PAPER_CARD = "#FAF9F5"
PAPER_DEEP = "#E8E5DC"
INK = "#121413"
INK_SOFT = "#434845"
MUTED = "#707672"
RULE = "#DCD9CF"

EMERALD = "#1F6E4A"
EMERALD_BRIGHT = "#34D399"
EMERALD_SOFT = "#E4EFE9"
EMERALD_BORDER = "#C3DCCE"
OCHRE = "#D4A359"
OCHRE_BRIGHT = "#E6B86E"
TEAL = "#0F766E"
TEAL_BRIGHT = "#2DD4BF"

W = 880
GAP = 12
BOTTOM = 12

DISPLAY = "'Space Grotesk', system-ui, -apple-system, sans-serif"
SANS = "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "display": ("Space Grotesk", "normal", 700, "display-700.woff"),
    "sans": ("Plus Jakarta Sans", "normal", 400, "sans-400.woff"),
    "sans-b": ("Plus Jakarta Sans", "normal", 600, "sans-600.woff"),
    "mono": ("JetBrains Mono", "normal", 400, "mono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes draw{from{stroke-dashoffset:240}to{stroke-dashoffset:0}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.28}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(2.5px,-2.5px)}}
@keyframes scan{0%,100%{transform:translateY(0)}50%{transform:translateY(18px)}}
@keyframes target{0%,100%{transform:scale(1);opacity:.95}50%{transform:scale(1.16);opacity:.45}}
@keyframes wave1{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
@keyframes wave2{0%,100%{transform:scaleY(.85)}50%{transform:scaleY(.3)}}
@keyframes wave3{0%,100%{transform:scaleY(.45)}50%{transform:scaleY(.95)}}
@keyframes sheen{0%{transform:translateX(-48px) skewX(-18deg)}35%,100%{transform:translateX(64px) skewX(-18deg)}}
.r{opacity:0;animation:rise .68s cubic-bezier(.22,1,.36,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .72s ease-out both}
.dr{stroke-dasharray:240;stroke-dashoffset:240;animation:draw .85s cubic-bezier(.22,1,.36,1) both}
.live{animation:pulse 2s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 2.1s ease-in-out infinite}
.sc{animation:scan 2.6s ease-in-out infinite}
.tg{transform-box:fill-box;transform-origin:center;animation:target 2.2s ease-in-out infinite}
.w1{transform-box:fill-box;transform-origin:center;animation:wave1 1.15s ease-in-out infinite}
.w2{transform-box:fill-box;transform-origin:center;animation:wave2 1.35s ease-in-out infinite}
.w3{transform-box:fill-box;transform-origin:center;animation:wave3 1.05s ease-in-out infinite}
.sh{animation:sheen 4.2s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.f,.dr,.live,.nu,.sc,.tg,.w1,.w2,.w3,.sh{animation:none!important;opacity:1!important;transform:none!important;stroke-dashoffset:0!important}}
"""


def font_face(keys):
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        with open(os.path.join(FONTS, fn), "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
        )
    return "".join(out)


def svg(w, h, body, fonts, label, left=0, right=0, bottom=BOTTOM):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    w, h = w + left + right, h + bottom
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC"):
        css += ".r,.f,.dr,.live,.nu,.sc,.tg,.w1,.w2,.w3{animation:none!important;opacity:1!important;transform:none!important;stroke-dashoffset:0!important}.sh{display:none}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.3f}" height="{h}" viewBox="0 0 {w:.3f} {h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
        f"<style>{css}</style>{body}</svg>"
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote cards/{name} ({len(content) // 1024} KB)")


def d(s):
    return f'style="animation-delay:{s:.2f}s"'


def wrap(text, n):
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > n:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def text_lines(x, y, lines, lh, attrs):
    return "".join(
        f'<text x="{x}" y="{y + i * lh}" {attrs}>{escape(l)}</text>'
        for i, l in enumerate(lines)
    )


# ---- 1A · hero left (62% dark architectural card) ---------------------------
HERO_H = 316
BIO_W = W * 0.62 - 6   # 539.6 -> + 6 right = 545.6 (exact 62%)
ARCH_W = W * 0.38 - 6  # 328.4 -> + 6 left  = 334.4 (exact 38%)


def hero_bio():
    body = f"""
<defs>
  <pattern id="vgrid" width="54" height="54" patternUnits="userSpaceOnUse">
    <path d="M 54 0 L 0 0 0 54" fill="none" stroke="#ffffff" stroke-opacity="0.032" stroke-width="1"/>
  </pattern>
  <linearGradient id="glow" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{EMERALD_BRIGHT}" stop-opacity="0.14"/>
    <stop offset="60%" stop-color="{EMERALD_BRIGHT}" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect width="{BIO_W:.1f}" height="{HERO_H}" rx="14" fill="{DARK}"/>
<rect width="{BIO_W:.1f}" height="{HERO_H}" rx="14" fill="url(#vgrid)"/>
<rect width="{BIO_W:.1f}" height="{HERO_H}" rx="14" fill="url(#glow)"/>
<rect x="0.5" y="0.5" width="{BIO_W - 1:.1f}" height="{HERO_H - 1}" rx="13.5" fill="none" stroke="{DARK_RULE}" stroke-width="1"/>

<g class="f" {d(0.05)}>
  <circle class="live" cx="38" cy="34" r="3.5" fill="{EMERALD_BRIGHT}"/>
  <text x="50" y="38" font-family="{MONO}" font-size="10.5" letter-spacing="0.9" fill="{INK_LIGHT}">IGOR BARDUZZI</text>
  <text x="150" y="38" font-family="{MONO}" font-size="10.5" fill="{INK_LIGHT_MUTED}">·  ENG. DA COMPUTAÇÃO</text>
  <text x="{BIO_W - 34:.1f}" y="38" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.6" fill="{INK_LIGHT_MUTED}">SP, BR</text>
</g>
<rect class="f" {d(0.10)} x="34" y="54" width="{BIO_W - 68:.1f}" height="1" fill="{DARK_RULE}"/>

<g class="r" {d(0.18)}>
  <text x="34" y="114" font-family="{DISPLAY}" font-weight="700" font-size="35" letter-spacing="-1.1" fill="{INK_LIGHT}">Engenharia de software,</text>
</g>
<g class="r" {d(0.30)}>
  <text x="34" y="158" font-family="{DISPLAY}" font-weight="700" font-size="35" letter-spacing="-1.1" fill="{INK_LIGHT}">automação e <tspan fill="{EMERALD_BRIGHT}">IA aplicada.</tspan></text>
  <path class="dr" {d(0.62)} d="M 244 170 Q 340 164 434 169" fill="none" stroke="{EMERALD_BRIGHT}" stroke-width="2.6" stroke-linecap="round"/>
</g>

<g class="r" {d(0.46)}>
  {text_lines(34, 206, [
      "Bacharel em Engenharia da Computação pela USJT.",
      "Desenvolvo sistemas web full stack, integrações e",
      "aplicações com modelos locais e visão computacional.",
  ], 22, f'font-family="{SANS}" font-size="13.8" fill="{INK_LIGHT_SOFT}"')}
</g>

<g class="f" {d(0.68)}>
  <rect x="34" y="274" width="{BIO_W - 68:.1f}" height="1" fill="{DARK_RULE}"/>
  <text x="34" y="297" font-family="{MONO}" font-size="10.5" letter-spacing="0.7" fill="{INK_LIGHT_MUTED}">FULL STACK · TYPESCRIPT · PYTHON · VISÃO COMPUTACIONAL</text>
</g>
"""
    write(
        "hero-bio.svg",
        svg(
            BIO_W, HERO_H, body, ["display", "sans", "mono"],
            "Igor Barduzzi. Engenheiro da Computação (USJT). Engenharia de software, automação e IA aplicada.",
            left=0, right=6,
        ),
    )


# ---- 1B · hero right (38% animated architecture flow diagram) ---------------
def hero_arch():
    nx, nw, nh = 22, 256, 56
    y1, y2, y3 = 64, 148, 232
    cx = nx + nw / 2  # 150
    rx = nx + nw      # 278
    loop_x = 304

    static = bool(os.environ.get("STATIC"))
    pulses = ""
    if not static:
        pulses = f"""
  <circle r="3.2" fill="{EMERALD}">
    <animateMotion dur="2.1s" repeatCount="indefinite" path="M {cx} {y1 + nh} L {cx} {y2}"/>
  </circle>
  <circle r="3.2" fill="{OCHRE}">
    <animateMotion dur="2.1s" begin="0.7s" repeatCount="indefinite" path="M {cx} {y2 + nh} L {cx} {y3}"/>
  </circle>
  <circle r="2.8" fill="{EMERALD_BRIGHT}">
    <animateMotion dur="3.6s" begin="1.1s" repeatCount="indefinite"
      path="M {rx} {y3 + nh/2} L {loop_x} {y3 + nh/2} L {loop_x} {y1 + nh/2} L {rx} {y1 + nh/2}"/>
  </circle>
"""

    body = f"""
<defs>
  <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="0.8" fill="{INK}" fill-opacity="0.10"/>
  </pattern>
</defs>
<rect width="{ARCH_W:.1f}" height="{HERO_H}" rx="14" fill="{PAPER}"/>
<rect width="{ARCH_W:.1f}" height="{HERO_H}" rx="14" fill="url(#dots)"/>
<rect x="0.5" y="0.5" width="{ARCH_W - 1:.1f}" height="{HERO_H - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>

<g class="f" {d(0.15)}>
  <text x="22" y="38" font-family="{MONO}" font-size="10.5" letter-spacing="0.9" fill="{MUTED}">ARQUITETURA · FLUXO</text>
  <circle class="live" cx="{ARCH_W - 24:.1f}" cy="34" r="3" fill="{EMERALD}"/>
</g>

<!-- Circuit connectors -->
<g class="f" {d(0.35)}>
  <line x1="{cx}" y1="{y1 + nh}" x2="{cx}" y2="{y2}" stroke="{RULE}" stroke-width="1.5"/>
  <line x1="{cx}" y1="{y2 + nh}" x2="{cx}" y2="{y3}" stroke="{RULE}" stroke-width="1.5"/>
  <path d="M {rx} {y3 + nh/2} L {loop_x} {y3 + nh/2} L {loop_x} {y1 + nh/2} L {rx} {y1 + nh/2}"
        fill="none" stroke="{RULE}" stroke-width="1.3" stroke-dasharray="3 3"/>
  {pulses}
</g>

<!-- Node 01: Interface & Web -->
<g class="r" {d(0.26)}>
  <rect x="{nx}" y="{y1}" width="{nw}" height="{nh}" rx="10" fill="{PAPER_CARD}" stroke="{RULE}" stroke-width="1"/>
  <rect x="{nx + 12}" y="{y1 + 14}" width="24" height="24" rx="6" fill="{EMERALD_SOFT}" stroke="{EMERALD_BORDER}" stroke-width="0.8"/>
  <text x="{nx + 24}" y="{y1 + 30}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{EMERALD}">01</text>
  <text x="{nx + 46}" y="{y1 + 25}" font-family="{DISPLAY}" font-weight="700" font-size="13.5" fill="{INK}">Interface &amp; Web</text>
  <text x="{nx + 46}" y="{y1 + 42}" font-family="{MONO}" font-size="10" fill="{MUTED}">React · Next.js · TypeScript</text>
</g>

<!-- Node 02: APIs & Automação -->
<g class="r" {d(0.40)}>
  <rect x="{nx}" y="{y2}" width="{nw}" height="{nh}" rx="10" fill="{DARK}" stroke="{DARK_RULE}" stroke-width="1"/>
  <rect x="{nx + 12}" y="{y2 + 14}" width="24" height="24" rx="6" fill="#1F2A24" stroke="{EMERALD}" stroke-width="0.8"/>
  <text x="{nx + 24}" y="{y2 + 30}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{EMERALD_BRIGHT}">02</text>
  <text x="{nx + 46}" y="{y2 + 25}" font-family="{DISPLAY}" font-weight="700" font-size="13.5" fill="{INK_LIGHT}">APIs &amp; Automação</text>
  <text x="{nx + 46}" y="{y2 + 42}" font-family="{MONO}" font-size="10" fill="{INK_LIGHT_SOFT}">FastAPI · Node · n8n · SQL</text>
</g>

<!-- Node 03: IA Local & Visão -->
<g class="r" {d(0.54)}>
  <rect x="{nx}" y="{y3}" width="{nw}" height="{nh}" rx="10" fill="{PAPER_CARD}" stroke="{RULE}" stroke-width="1"/>
  <rect x="{nx + 12}" y="{y3 + 14}" width="24" height="24" rx="6" fill="#F5ECD8" stroke="#E5CE9E" stroke-width="0.8"/>
  <text x="{nx + 24}" y="{y3 + 30}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#9A6B22">03</text>
  <text x="{nx + 46}" y="{y3 + 25}" font-family="{DISPLAY}" font-weight="700" font-size="13.5" fill="{INK}">IA Local &amp; Visão</text>
  <text x="{nx + 46}" y="{y3 + 42}" font-family="{MONO}" font-size="10" fill="{MUTED}">Ollama · OpenCV · YOLO</text>
</g>
"""
    write(
        "hero-arch.svg",
        svg(
            ARCH_W, HERO_H, body, ["display", "mono"],
            "Fluxo de arquitetura: Interface e Web, APIs e Automação, IA Local e Visão Computacional.",
            left=6, right=0,
        ),
    )


# ---- 2 · stack & formação matrix (100%) -------------------------------------
STACK_COLS = [
    ("Web & Produto", [
        ("TypeScript", True), ("React", True), ("Next.js", True),
        ("Node.js", True), ("Tailwind", False), ("Fastify", False), ("WebSockets", False),
    ]),
    ("Python, IA & Visão", [
        ("Python", True), ("FastAPI", True), ("n8n", True),
        ("Ollama", True), ("OpenCV", True), ("MediaPipe", False), ("YOLO", False),
    ]),
    ("Dados & Infra", [
        ("PostgreSQL", True), ("SQLite", False), ("Prisma", True),
        ("Docker", True), ("Linux", False), ("Git", False), ("Power BI", False),
    ]),
]


def stack_card():
    h = 216
    col_x = [36, 316, 596]
    col_w = 248
    parts = []

    for ci, (title, skills) in enumerate(STACK_COLS):
        cx = col_x[ci]
        delay = 0.72 + ci * 0.12
        col_items = [
            f'<text x="{cx}" y="86" font-family="{DISPLAY}" font-weight="700" font-size="15.5" letter-spacing="-0.3" fill="{INK}">{escape(title)}</text>',
        ]

        px, py = cx, 102
        pill_h = 25
        gap_x, gap_y = 6, 7
        for name, primary in skills:
            pw = max(52, round(len(name) * 6.9 + 18))
            if px + pw > cx + col_w:
                px = cx
                py += pill_h + gap_y
            bg = EMERALD_SOFT if primary else PAPER_DEEP
            fg = EMERALD if primary else INK_SOFT
            bd = EMERALD_BORDER if primary else RULE
            col_items.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="{pill_h}" rx="6" fill="{bg}" stroke="{bd}" stroke-width="0.9"/>'
                f'<text x="{px + pw / 2:.1f}" y="{py + 16}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{fg}">{escape(name)}</text>'
            )
            px += pw + gap_x

        parts.append(f'<g class="r" {d(delay)}>{"".join(col_items)}</g>')
        if ci < 2:
            vx = cx + col_w + 16
            parts.append(f'<rect class="f" {d(0.75)} x="{vx}" y="70" width="1" height="122" fill="{RULE}"/>')

    body = f"""
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>
<g class="f" {d(0.64)}>
  <text x="36" y="36" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{EMERALD}">01 — STACK &amp; FORMAÇÃO</text>
  <text x="{W - 36}" y="36" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.8" fill="{MUTED}">BACHARELADO EM ENG. DA COMPUTAÇÃO · USJT</text>
</g>
<rect class="f" {d(0.68)} x="36" y="52" width="{W - 72}" height="1" fill="{RULE}"/>
{''.join(parts)}
"""
    write(
        "stack.svg",
        svg(
            W, h, body, ["display", "mono"],
            "Stack técnica e formação em Engenharia da Computação (USJT): TypeScript, React, Next.js, Python, FastAPI, n8n, Ollama, OpenCV, PostgreSQL e Docker.",
        ),
    )


# ---- 3 · adaptive Swiss section divider (dark & light) ----------------------
def section_title(theme):
    fg = "#F3F2EE" if theme == "dark" else INK
    accent = EMERALD_BRIGHT if theme == "dark" else EMERALD
    rule_col = "#2A302D" if theme == "dark" else RULE
    body = f"""
<g class="r" {d(1.02)}>
  <text x="2" y="20" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{accent}">02 — PROJETOS EM DESTAQUE</text>
  <text x="2" y="48" font-family="{DISPLAY}" font-weight="700" font-size="24" letter-spacing="-0.5" fill="{fg}">Repositórios públicos</text>
  <rect x="268" y="40" width="{W - 270}" height="1" fill="{rule_col}"/>
</g>
"""
    write(
        f"title-projects-{theme}.svg",
        svg(W, 60, body, ["display", "mono"], "Projetos em destaque: Repositórios públicos", bottom=4),
    )


# ---- 4 · repo cards (2x2 with bespoke technical micro-animations) -----------
REPO_W, REPO_H = W / 2 - 6, 184  # 434 x 184 -> +6 = 440 (exact 50%)


def icon_ergopulse():
    return f"""
  <rect x="0" y="0" width="42" height="42" rx="10" fill="{DARK}"/>
  <circle cx="21" cy="21" r="11" fill="none" stroke="{EMERALD_BRIGHT}" stroke-opacity="0.35" stroke-width="1.2"/>
  <circle class="tg" cx="21" cy="21" r="6" fill="none" stroke="{EMERALD_BRIGHT}" stroke-width="1.4"/>
  <circle cx="21" cy="21" r="2.2" fill="{EMERALD_BRIGHT}"/>
  <line x1="21" y1="6" x2="21" y2="11" stroke="{EMERALD_BRIGHT}" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="21" y1="31" x2="21" y2="36" stroke="{EMERALD_BRIGHT}" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="6" y1="21" x2="11" y2="21" stroke="{EMERALD_BRIGHT}" stroke-width="1.2" stroke-linecap="round"/>
  <line x1="31" y1="21" x2="36" y2="21" stroke="{EMERALD_BRIGHT}" stroke-width="1.2" stroke-linecap="round"/>
"""


def icon_duzzi():
    return f"""
  <rect x="0" y="0" width="42" height="42" rx="10" fill="{DARK}"/>
  <rect class="w1" x="10" y="13" width="2.8" height="16" rx="1.4" fill="{EMERALD_BRIGHT}"/>
  <rect class="w2" x="15" y="10" width="2.8" height="22" rx="1.4" fill="{EMERALD_BRIGHT}"/>
  <rect class="w3" x="20" y="8" width="2.8" height="26" rx="1.4" fill="{INK_LIGHT}"/>
  <rect class="w2" x="25" y="11" width="2.8" height="20" rx="1.4" fill="{EMERALD_BRIGHT}"/>
  <rect class="w1" x="30" y="14" width="2.8" height="14" rx="1.4" fill="{EMERALD_BRIGHT}"/>
"""


def icon_alpr():
    return f"""
  <rect x="0" y="0" width="42" height="42" rx="10" fill="{DARK}"/>
  <path d="M 10 16 L 10 11 L 15 11 M 27 11 L 32 11 L 32 16 M 32 26 L 32 31 L 27 31 M 15 31 L 10 31 L 10 26"
        fill="none" stroke="{OCHRE_BRIGHT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="13" y="18" width="16" height="6" rx="1.5" fill="none" stroke="{INK_LIGHT}" stroke-opacity="0.45" stroke-width="1"/>
  <line class="sc" x1="11" y1="12" x2="31" y2="12" stroke="{OCHRE_BRIGHT}" stroke-width="1.6" stroke-linecap="round"/>
"""


def icon_og():
    return f"""
  <defs>
    <clipPath id="ogc"><rect x="8" y="11" width="26" height="20" rx="3"/></clipPath>
    <linearGradient id="ogsh" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".5" stop-color="{TEAL_BRIGHT}" stop-opacity=".45"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="42" height="42" rx="10" fill="{DARK}"/>
  <g clip-path="url(#ogc)">
    <rect x="8" y="11" width="26" height="20" rx="3" fill="#1A2422" stroke="{TEAL_BRIGHT}" stroke-width="1.2"/>
    <rect x="12" y="16" width="12" height="2.4" rx="1" fill="{INK_LIGHT}"/>
    <rect x="12" y="21" width="17" height="2" rx="1" fill="{TEAL_BRIGHT}" fill-opacity="0.75"/>
    <rect x="12" y="25" width="9" height="2" rx="1" fill="{INK_LIGHT}" fill-opacity="0.4"/>
    <rect class="sh" x="0" y="8" width="16" height="26" fill="url(#ogsh)"/>
  </g>
"""


REPOS = [
    (
        "ergopulse",
        "VISÃO COMPUTACIONAL",
        "Suíte de visão computacional em tempo real para ergonomia, contagem de exercícios por FSM e gestos espaciais.",
        "Python · FastAPI · MediaPipe · React",
        EMERALD,
        icon_ergopulse,
    ),
    (
        "duzzi-ai-assistant",
        "IA LOCAL & VOZ",
        "Assistente de voz 100% local e offline com Llama 3 via Ollama, Faster-Whisper, wake word e interface WebSocket.",
        "Python · Ollama · Faster-Whisper",
        DARK,
        icon_duzzi,
    ),
    (
        "license-plate-detection-ocr",
        "DEEP LEARNING · ALPR",
        "Pipeline para detecção e leitura automática de placas veiculares com YOLO, filtros OpenCV (CLAHE) e OCR Mercosul.",
        "Python · YOLO · OpenCV · OCR",
        OCHRE,
        icon_alpr,
    ),
    (
        "headless-og-generator",
        "BACKEND · PERFORMANCE",
        "Microsserviço em TypeScript e Fastify para geração dinâmica de imagens Open Graph com Satori, Resvg e cache.",
        "TypeScript · Fastify · Satori · Docker",
        TEAL,
        icon_og,
    ),
]


def repo_stars():
    stars = {}
    try:
        import requests
        for name, *_ in REPOS:
            r = requests.get(
                f"https://api.github.com/repos/IgorBarduzzi/{name}",
                headers={"User-Agent": "profile-readme-bot/1.0"},
                timeout=10,
            )
            if r.ok:
                stars[name] = r.json().get("stargazers_count", 0)
    except Exception as e:
        print(f"stars unavailable: {e}")
    return stars


def repo_card(idx, name, tag, desc, stack_meta, accent, icon_fn, stars):
    col = idx % 2
    delay = 1.15 + idx * 0.12
    meta = f"{stack_meta}  ·  ★ {stars}" if stars else stack_meta
    left = 0 if col == 0 else 6
    right = 6 if col == 0 else 0
    clip_id = f"rc{idx}"

    body = f"""
<defs>
  <clipPath id="{clip_id}"><rect width="{REPO_W:.1f}" height="{REPO_H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#{clip_id})">
  <rect width="{REPO_W:.1f}" height="{REPO_H}" fill="{PAPER_CARD}"/>
  <rect x="0" y="0" width="{REPO_W:.1f}" height="3" fill="{accent}"/>
</g>
<rect x="0.5" y="0.5" width="{REPO_W - 1:.1f}" height="{REPO_H - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>

<g class="r" {d(delay)}>
  <text x="26" y="34" font-family="{MONO}" font-size="9.8" letter-spacing="0.9" fill="{MUTED}">{escape(tag)}</text>
  <text x="26" y="57" font-family="{DISPLAY}" font-weight="700" font-size="18.5" letter-spacing="-0.4" fill="{INK}">{escape(name)}</text>
  <g transform="translate({REPO_W - 68:.1f} 20)">
    {icon_fn()}
  </g>
  {text_lines(26, 86, wrap(desc, 49), 20, f'font-family="{SANS}" font-size="13.3" fill="{INK_SOFT}"')}
  <rect x="26" y="{REPO_H - 42}" width="{REPO_W - 52:.1f}" height="1" fill="{RULE}"/>
  <text x="26" y="{REPO_H - 19}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{escape(meta)}</text>
  <text x="{REPO_W - 42:.1f}" y="{REPO_H - 19}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{INK}">código</text>
  <text class="nu" style="animation-delay:{delay + 0.6:.2f}s" x="{REPO_W - 26:.1f}" y="{REPO_H - 19}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{EMERALD}">&#8599;</text>
</g>
"""
    write(
        f"repo-{name}.svg",
        svg(
            REPO_W, REPO_H, body, ["display", "sans", "mono"],
            f"{name}: {desc}",
            left=left, right=right,
        ),
    )


if __name__ == "__main__":
    hero_bio()
    hero_arch()
    stack_card()
    section_title("dark")
    section_title("light")
    stars = repo_stars()
    for i, (name, tag, desc, stack_meta, accent, icon_fn) in enumerate(REPOS):
        repo_card(i, name, tag, desc, stack_meta, accent, icon_fn, stars.get(name, 0))
