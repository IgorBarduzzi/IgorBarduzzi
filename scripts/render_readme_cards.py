#!/usr/bin/env python3
"""
Renderiza os cards SVG animados do perfil do GitHub em cards/.

Identidade visual alinhada ao portfólio editorial de Igor Barduzzi:
- Papel editorial (#F4F2EC), tinta carvão (#121413) e três cores de destaque:
  Esmeralda (#1F6E4A), Carvão (#181B19) e Ocre (#D4A359).
- Tipografia embutida como WOFF base64: Instrument Serif, Plus Jakarta Sans e JetBrains Mono.
- Somente recursos suportados pelo GitHub dentro de <img>: CSS keyframes, SMIL e fontes embutidas.
- Respeita prefers-reduced-motion e possui modo STATIC=1 para pré-visualização.
"""
import base64
import datetime
import json
import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")
PORTRAIT = os.path.join(ROOT, "igor-ascii.svg")

# ---- tokens da identidade visual --------------------------------------------
PAPER = "#F4F2EC"
PAPER_DEEP = "#E8E5DC"
PAPER_CARD = "#FAF9F5"
INK = "#121413"
INK_SOFT = "#434845"
MUTED = "#707672"
RULE = "#DCD9CF"

EMERALD = "#1F6E4A"
EMERALD_BRIGHT = "#34D399"
EMERALD_SOFT = "#E4EFE9"
EMERALD_BORDER = "#C3DCCE"
CHARCOAL = "#181B19"
OCHRE = "#D4A359"
TEAL = "#0F766E"

W = 880
GAP = 12
BOTTOM = 12

SERIF = "'Instrument Serif', Georgia, serif"
SANS = "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Plus Jakarta Sans", "normal", 400, "sans-400.woff"),
    "sans-b": ("Plus Jakarta Sans", "normal", 600, "sans-600.woff"),
    "mono": ("JetBrains Mono", "normal", 400, "mono-400.woff"),
}

MONTHS_PT = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.3)}70%{opacity:1;transform:scale(1.15)}100%{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.28}}
@keyframes nudge{0%,100%{transform:none}50%{transform:translateX(4px)}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
@keyframes tilein{0%{opacity:0;transform:translateY(76px) scale(.68) rotate(-7deg)}55%{opacity:1;transform:translateY(-8px) scale(1.04) rotate(1.6deg)}75%{transform:translateY(3px) scale(.985) rotate(-.6deg)}90%{transform:translateY(-1px) scale(1.005) rotate(.2deg)}100%{opacity:1;transform:none}}
@keyframes slidein{from{opacity:0;transform:translateX(-22px)}to{opacity:1;transform:none}}
@keyframes arrowin{0%{opacity:0;transform:translateX(-24px)}60%{opacity:1;transform:translateX(5px)}100%{opacity:1;transform:none}}
@keyframes roll{from{transform:translateY(54px)}to{transform:none}}
@keyframes sheen{0%{transform:translateX(-260px) skewX(-20deg)}22%,100%{transform:translateX(420px) skewX(-20deg)}}
@keyframes ring{0%{opacity:.65;transform:scale(.2)}100%{opacity:0;transform:scale(2.4)}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .85s ease-out both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .38s ease-out both}
.live{animation:pulse 1.8s ease-in-out infinite}
.n{transform-box:fill-box;animation:nudge 1.9s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 1.9s ease-in-out infinite}
.ti{opacity:0;transform-box:fill-box;transform-origin:50% 60%;animation:tilein 1.05s cubic-bezier(.2,.8,.2,1) both}
.sl{opacity:0;transform-box:fill-box;animation:slidein .55s cubic-bezier(.2,.7,.2,1) both}
.ai{opacity:0;transform-box:fill-box;animation:arrowin .65s cubic-bezier(.2,.7,.2,1) both}
.ro{transform-box:fill-box;animation:roll .75s cubic-bezier(.15,.8,.2,1) both}
.sh{animation:sheen 5.4s ease-in-out infinite}
.rg{opacity:0;transform-box:fill-box;transform-origin:center;animation:ring 1s ease-out both}
@media (prefers-reduced-motion: reduce){.r,.f,.p,.live,.n,.nu,.ti,.sl,.ai,.ro,.rg{animation:none!important;opacity:1!important;transform:none!important}.sh,.rg{display:none}}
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


def svg(w, h, body, fonts, label, extra_css="", left=0, right=0, bottom=BOTTOM):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    w, h = w + left + right, h + bottom
    css = font_face(fonts) + BASE_CSS + extra_css
    if os.environ.get("STATIC"):
        css += ".r,.f,.p,.live,.n,.nu,.ti,.sl,.ai,.ro{animation:none!important;opacity:1!important;transform:none!important}.sh,.rg{display:none}"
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


# ---- 1 · hero ---------------------------------------------------------------
def hero():
    h = 408
    with open(PORTRAIT, "r", encoding="utf-8") as f:
        src = f.read()
    rows = re.findall(r'<text xml:space="preserve"[^>]*\by="([\d.]+)"[^>]*>(.*?)</text>', src, re.S)
    portrait = []
    for i, (y, txt) in enumerate(rows):
        portrait.append(
            f'<text class="f" style="animation-delay:{0.20 + i * 0.020:.3f}s;animation-duration:.32s" '
            f'xml:space="preserve" x="20" y="{y}" fill="{INK}" font-size="11.2" font-weight="600" '
            f'textLength="800" lengthAdjust="spacing">{txt}</text>'
        )

    scale = 0.42
    body = f"""
<defs>
  <linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="0">
    <stop offset="0" stop-color="{INK}"/><stop offset=".40" stop-color="{INK}"/>
    <stop offset=".50" stop-color="{EMERALD}"/><stop offset=".60" stop-color="{INK}"/>
    <stop offset="1" stop-color="{INK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-600 0;600 0;600 0"
      keyTimes="0;.42;1" dur="7s" begin="1.5s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>
<g class="f" {d(0)}>
  <rect class="live" x="48" y="45" width="8" height="8" rx="2" fill="{EMERALD}"/>
  <text x="66" y="53" font-family="{MONO}" font-size="11.5" letter-spacing="1" fill="{MUTED}">ENGENHEIRO DA COMPUTAÇÃO · FULL STACK</text>
</g>
<text class="r" {d(0.14)} x="44" y="168" font-family="{SERIF}" font-size="108" letter-spacing="-2.2" fill="{INK}">Igor</text>
<text class="r" {d(0.28)} x="44" y="272" font-family="{SERIF}" font-style="italic" font-size="108" letter-spacing="-2.2" fill="url(#shine)">Barduzzi</text>
<g class="r" {d(0.50)}>
  {text_lines(48, 320, ["Sistemas web do zero ao ar, automações", "úteis, IA local e visão computacional."], 26, f'font-family="{SANS}" font-size="17" fill="{INK_SOFT}"')}
</g>
<g class="f" {d(0.75)}>
  <text x="48" y="382" font-family="{MONO}" font-size="12" fill="{INK}">linkedin.com/in/igor-barduzzi</text>
  <text class="nu" x="266" y="382" font-family="{MONO}" font-size="12.5" fill="{EMERALD}">&#8599;</text>
</g>
<g transform="translate(508 38) scale({scale}) translate(-20 -37)" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
  {''.join(portrait)}
</g>
"""
    write(
        "hero.svg",
        svg(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            "Igor Barduzzi. Engenheiro da Computação e Desenvolvedor Full Stack. Sistemas web, automações, IA local e visão computacional.",
        ),
    )


# ---- 2 · emerald contribution heatmap ---------------------------------------
EMERALD_RAMP = [PAPER_DEEP, "#C6E6D5", "#86CFA9", "#45AE7A", EMERALD, "#134E34"]


def level_for(c):
    return 0 if c == 0 else 1 if c <= 3 else 2 if c <= 8 else 3 if c <= 16 else 4 if c <= 25 else 5


def heatmap(data):
    days = data["days"]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7  # domingo = 0
    cell, step, gx, gy = 12, 15, 44, 94
    cells, months, seen = [], [], set()
    for i, day in enumerate(days):
        k = i + lead
        col, row = divmod(k, 7)
        date = datetime.date.fromisoformat(day["date"])
        if date.day <= 7 and (date.year, date.month) not in seen and row == 0:
            seen.add((date.year, date.month))
            months.append((col, MONTHS_PT[date.month]))
        c = day["count"]
        delay = 0.85 + col * 0.026 + row * 0.018
        plural = "contribuições" if c != 1 else "contribuição"
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{gx + col * step}" y="{gy + row * step}" '
            f'width="{cell}" height="{cell}" rx="3" fill="{EMERALD_RAMP[level_for(c)]}">'
            f'<title>{day["date"]}: {c} {plural}</title></rect>'
        )
    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3
    labels = "".join(
        f'<text x="{gx + col * step}" y="{gy + 7 * step + 16}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{m}</text>'
        for col, m in months if col < ncols - 12
    )
    legend_x = right - len(EMERALD_RAMP) * 14
    legend = "".join(
        f'<rect x="{legend_x + i * 14}" y="{gy + 7 * step + 6}" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(EMERALD_RAMP)
    )
    h = gy + 7 * step + 42
    total = data["total_contributions"]
    total_str = f"{total:,}".replace(",", ".")
    body = f"""
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>
<text class="r" {d(0.7)} x="42" y="60" font-family="{SERIF}" font-size="34" fill="{INK}">Todo dia, <tspan font-style="italic" fill="{EMERALD}">em esmeralda</tspan></text>
<text class="f" {d(0.75)} x="{right}" y="58" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="0.9" fill="{MUTED}">{total_str} CONTRIBUIÇÕES · ATUALIZADO DIARIAMENTE</text>
{''.join(cells)}
<g class="f" {d(2.1)}>{labels}
<text x="{legend_x - 8}" y="{gy + 7 * step + 16}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">menos</text>
{legend}
<text x="{legend_x + len(EMERALD_RAMP) * 14 + 4}" y="{gy + 7 * step + 16}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">mais</text></g>
"""
    write(
        "heatmap.svg",
        svg(W, h, body, ["serif", "serif-i", "mono"], f"Gráfico de contribuições: {total_str} no último ano"),
    )


# ---- 3 · three pillar tiles -------------------------------------------------
TILE_W, TILE_H = 880 / 3 - 8, 212


def count_up(num, word, x, y, attrs, begin, dur=1.05, frames=18):
    m = re.match(r"([\d.]+)(.*)", num)
    val, suf = float(m.group(1)), m.group(2)
    dec = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
    tail = f' <tspan font-style="italic">{escape(word)}</tspan>'
    if os.environ.get("STATIC"):
        return f'<text x="{x}" y="{y}" {attrs}>{escape(num)}{tail}</text>'
    out = []
    for i in range(frames + 1):
        e = 1 - (1 - i / frames) ** 3
        txt = num if i == frames else f"{val * e:.{dec}f}{suf}"
        on = begin + dur * i / frames
        off = "" if i == frames else f'<set attributeName="opacity" to="0" begin="{begin + dur * (i + 1) / frames:.3f}s"/>'
        out.append(
            f'<text x="{x}" y="{y}" {attrs} opacity="0">{escape(txt)}{tail}'
            f'<set attributeName="opacity" to="1" begin="{on:.3f}s"/>{off}</text>'
        )
    return "".join(out)


def tile(name, label, color, on, accent_ring, num, word, blurb, delay, pos):
    lines = wrap(blurb, 32)
    blurb_svg = "".join(
        f'<text class="r" {d(delay + 0.72 + i * 0.09)} x="24" y="{154 + i * 20}" font-family="{SANS}" '
        f'font-size="13.5" fill="{on}" opacity=".90">{escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    body = f"""
<defs>
  <clipPath id="card"><rect width="{TILE_W:.3f}" height="{TILE_H}" rx="14"/></clipPath>
  <clipPath id="slot"><rect x="0" y="60" width="{TILE_W:.3f}" height="62"/></clipPath>
  <linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<g class="ti" {d(delay)}>
  <g clip-path="url(#card)">
    <rect width="{TILE_W:.3f}" height="{TILE_H}" fill="{color}"/>
    <circle class="rg" {d(delay + 0.48)} cx="{TILE_W - 40:.2f}" cy="{TILE_H - 40}" r="58" fill="none" stroke="{accent_ring}" stroke-opacity=".45" stroke-width="2"/>
    <rect class="sh" style="animation-delay:{delay + 1.3:.2f}s" x="0" y="-20" width="90" height="{TILE_H + 40}" fill="url(#gl)" transform="translate(-260 0)"/>
  </g>
  <text class="sl" {d(delay + 0.32)} x="24" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{on}" opacity=".92">{escape(label)}</text>
  <g class="ai" {d(delay + 0.46)}><text class="n" style="animation-delay:{delay + 1.2:.2f}s" x="248" y="38" font-family="{MONO}" font-size="14" fill="{accent_ring}">&#8594;</text></g>
  <g clip-path="url(#slot)"><g class="ro" {d(delay + 0.42)}>
    {count_up(num, word, 22, 110, f'font-family="{SERIF}" font-size="44" fill="{on}"', delay + 0.42)}
  </g></g>
  {blurb_svg}
</g>
"""
    write(
        f"{name}.svg",
        svg(
            TILE_W, TILE_H, body, ["serif", "serif-i", "sans", "mono"],
            f"{label}: {num} {word}. {blurb}",
            left=4 * pos, right=8 - 4 * pos,
        ),
    )


# ---- 4 · editorial stack & formation card -----------------------------------
STACK_COLS = [
    ("01", "Web & Produto", [
        ("TypeScript", True), ("React", True), ("Next.js", True),
        ("Node.js", True), ("Tailwind", False), ("Fastify", False), ("WebSockets", False),
    ]),
    ("02", "Python, IA & Visão", [
        ("Python", True), ("FastAPI", True), ("n8n", True),
        ("Ollama", True), ("OpenCV", True), ("MediaPipe", False), ("YOLO", False),
    ]),
    ("03", "Dados & Infra", [
        ("PostgreSQL", True), ("SQLite", False), ("Prisma", True),
        ("Docker", True), ("Linux", False), ("Git", False), ("Power BI", False),
    ]),
]


def stack_card():
    h = 252
    col_x = [42, 320, 598]
    col_w = 248
    parts = []

    for ci, (num, title, skills) in enumerate(STACK_COLS):
        cx = col_x[ci]
        delay = 2.8 + ci * 0.14
        col_items = [
            f'<text x="{cx}" y="130" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{EMERALD}">{num}</text>',
            f'<text x="{cx + 24}" y="130" font-family="{SANS}" font-weight="600" font-size="14" fill="{INK}">{escape(title)}</text>',
        ]

        px, py = cx, 148
        pill_h = 24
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
                f'<text x="{px + pw / 2:.1f}" y="{py + 15.5}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{fg}">{escape(name)}</text>'
            )
            px += pw + gap_x

        parts.append(f'<g class="r" {d(delay)}>{"".join(col_items)}</g>')
        if ci < 2:
            vx = cx + col_w + 15
            parts.append(f'<rect class="f" {d(2.85)} x="{vx}" y="114" width="1" height="114" fill="{RULE}"/>')

    body = f"""
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>
<text class="f" {d(2.65)} x="42" y="42" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{MUTED}">STACK &amp; FORMAÇÃO</text>
<text class="r" {d(2.70)} x="42" y="80" font-family="{SERIF}" font-size="34" fill="{INK}">Ferramentas do <tspan font-style="italic" fill="{EMERALD}">dia a dia</tspan></text>
<text class="f" {d(2.75)} x="{W - 42}" y="76" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="0.8" fill="{MUTED}">ENGENHARIA DA COMPUTAÇÃO · USJT</text>
<rect class="f" {d(2.75)} x="42" y="98" width="{W - 84}" height="1" fill="{RULE}"/>
{''.join(parts)}
"""
    write(
        "stack.svg",
        svg(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "Stack técnica e formação: Bacharelado em Engenharia da Computação pela USJT. TypeScript, React, Next.js, Python, FastAPI, n8n, OpenCV, PostgreSQL e Docker.",
        ),
    )


# ---- 5 · section title (light & dark mode aware) ----------------------------
def section_title(text, italic, theme):
    fg = "#F3F2EE" if theme == "dark" else INK
    accent = EMERALD_BRIGHT if theme == "dark" else EMERALD
    body = (
        f'<text class="r" {d(3.25)} x="2" y="44" font-family="{SERIF}" font-size="34" fill="{fg}">{escape(text)} '
        f'<tspan font-style="italic" fill="{accent}">{escape(italic)}</tspan></text>'
    )
    write(
        f"title-projects-{theme}.svg",
        svg(W, 58, body, ["serif", "serif-i"], f"{text} {italic}", bottom=0),
    )


# ---- 6 · repo cards (2x2 grid) ----------------------------------------------
REPO_W, REPO_H = 880 / 2 - 6, 168
REPOS = [
    (
        "ergopulse",
        "Suíte de visão computacional em tempo real para ergonomia, contagem de exercícios por FSM e gestos espaciais.",
        "Python · FastAPI · MediaPipe · React",
        EMERALD,
    ),
    (
        "duzzi-ai-assistant",
        "Assistente de voz 100% local e offline com Llama 3 via Ollama, Faster-Whisper, wake word e interface WebSocket.",
        "Python · Ollama · Faster-Whisper",
        CHARCOAL,
    ),
    (
        "license-plate-detection-ocr",
        "Pipeline ALPR para detecção e leitura automática de placas veiculares com YOLO, OpenCV (CLAHE) e OCR Mercosul.",
        "Python · YOLO · OpenCV · OCR",
        OCHRE,
    ),
    (
        "headless-og-generator",
        "Microsserviço em TypeScript e Fastify para geração dinâmica de imagens Open Graph com Satori, Resvg e cache.",
        "TypeScript · Fastify · Satori · Docker",
        TEAL,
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


def repo_card(idx, name, desc, stack_meta, color, stars):
    col = idx % 2
    delay = 3.40 + idx * 0.12
    meta = f"{stack_meta}  ·  ★ {stars}" if stars else stack_meta
    left = 0 if col == 0 else 6
    right = 6 if col == 0 else 0
    body = f"""
<rect width="{REPO_W:.1f}" height="{REPO_H}" rx="14" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{REPO_W - 1:.1f}" height="{REPO_H - 1}" rx="13.5" fill="none" stroke="{RULE}" stroke-width="1"/>
<g class="r" {d(delay)}>
  <rect x="26" y="29" width="9" height="9" rx="2.5" fill="{color}"/>
  <text x="44" y="38.5" font-family="{SANS}" font-weight="600" font-size="17.5" fill="{INK}">{escape(name)}</text>
  <text class="nu" style="animation-delay:{delay + 0.8:.2f}s" x="{REPO_W - 26:.1f}" y="38" text-anchor="end" font-family="{MONO}" font-size="13.5" fill="{MUTED}">&#8599;</text>
  {text_lines(26, 70, wrap(desc, 50), 21, f'font-family="{SANS}" font-size="13.5" fill="{INK_SOFT}"')}
  <text x="26" y="{REPO_H - 22}" font-family="{MONO}" font-size="11" fill="{MUTED}">{escape(meta)}</text>
</g>
"""
    write(
        f"repo-{name}.svg",
        svg(
            REPO_W, REPO_H, body, ["sans", "sans-b", "mono"],
            f"{name}: {desc}",
            left=left, right=right,
        ),
    )


if __name__ == "__main__":
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)

    hero()
    heatmap(data)
    tile(
        "pillar-vision", "VISÃO & EDGE", EMERALD, "#FAF9F5", "#A7F3D0",
        "60", "fps",
        "OpenCV, MediaPipe e YOLO em tempo real na máquina local.",
        2.15, 0,
    )
    tile(
        "pillar-ai", "IA LOCAL", CHARCOAL, "#F4F2EC", EMERALD_BRIGHT,
        "100%", "offline",
        "Llama 3 via Ollama, Whisper, RAG e automações no n8n.",
        2.35, 1,
    )
    tile(
        "pillar-eng", "ENGENHARIA", OCHRE, INK, INK,
        "15+", "sistemas",
        "TypeScript, React, Next.js, Python e PostgreSQL (USJT).",
        2.55, 2,
    )
    stack_card()
    section_title("O que venho", "construindo", "dark")
    section_title("O que venho", "construindo", "light")
    stars = repo_stars()
    for i, (name, desc, stack_meta, color) in enumerate(REPOS):
        repo_card(i, name, desc, stack_meta, color, stars.get(name, 0))
