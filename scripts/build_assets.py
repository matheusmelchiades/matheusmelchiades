"""Build the README SVGs (Matt Surf design system).

Usage: python scripts/build_assets.py path/to/archivo-latin-wdth-normal.woff2
Needs fonttools + brotli. Text is converted to outlines because GitHub
does not load web fonts inside SVG images.
"""
import re, sys, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONT = sys.argv[1]
_cache = {}

def font(wght, wdth):
    k = (wght, wdth)
    if k not in _cache:
        _cache[k] = instantiateVariableFont(TTFont(FONT), {"wght": wght, "wdth": wdth})
    return _cache[k]

def text(txt, size, x=0, base=0, wght=400, wdth=100, anchor="start"):
    f = font(wght, wdth); gs = f.getGlyphSet(); cmap = f.getBestCmap(); s = size / 1000
    width = sum(gs[cmap[ord(c)]].width for c in txt) * s
    cx = x - (width / 2 if anchor == "middle" else width if anchor == "end" else 0)
    out = []
    for c in txt:
        g = gs[cmap[ord(c)]]
        p = SVGPathPen(gs); g.draw(TransformPen(p, (s, 0, 0, -s, cx, base)))
        if p.getCommands(): out.append(re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), p.getCommands()))
        cx += g.width * s
    return " ".join(out), width

THEMES = {
    "dark":  dict(ink="#EAF6F4", mut="#A7C4C6", sky1="#0D3640", sky2="#14535F", line="#EAF6F433"),
    "light": dict(ink="#0B2229", mut="#3E5359", sky1="#8FD0EA", sky2="#FFE6C2", line="#0B22292E"),
}
SUN, ONSUN, DEEP, SAND = "#FF6D33", "#0B2229", "#0D3640", "#F3E6CF"
W1, W2, W3 = "#22B9B0", "#0E7F86", "#0A5C66"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

logo = (ROOT / "assets" / "logo-mark.svg").read_text()
LOGO = re.sub(r"<metadata[\s\S]*?</metadata>", "", re.search(r"<svg[^>]*>([\s\S]*)</svg>", logo).group(1))

def wave(y, amp, w, h, step=140):
    d = f"M0 {y}"
    for x in range(0, w * 2, step):
        d += f" Q{x + step/4} {y - amp} {x + step/2} {y} T{x + step} {y}"
    return d + f" L{w * 2} {h} L0 {h}Z"

def svg(w, h, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f"<style>{style}{REDUCED}</style>{body}</svg>\n")

def banner(t):
    w, h = 900, 240
    c = THEMES[t]
    name, _ = text("Matheus Maciel", 54, 44, 112, 900, 125)
    role, _ = text("Fullstack developer · TypeScript, Node.js, React, Python, Go", 19, 46, 150, 560, 100)
    style = ("@keyframes d{to{transform:translateX(-280px)}}"
             "@keyframes p{50%{transform:scale(1.04)}}"
             ".a{animation:d 7s linear infinite}.b{animation:d 10s linear infinite}.c{animation:d 14s linear infinite}"
             ".s{animation:p 5s ease-in-out infinite;transform-origin:256px 256px}")
    body = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sky1"]}"/>'
            f'<stop offset="1" stop-color="{c["sky2"]}"/></linearGradient><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>'
            f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#g)"/>'
            f'<g transform="translate(694 26) scale(.31)"><g class="s">{LOGO}</g></g>'
            f'<path fill="{c["ink"]}" d="{name}"/><path fill="{c["mut"]}" d="{role}"/>'
            f'<g class="c"><path fill="{W1}" d="{wave(186, 9, w, h)}"/></g>'
            f'<g class="b"><path fill="{W2}" d="{wave(204, 8, w, h)}"/></g>'
            f'<g class="a"><path fill="{W3}" d="{wave(222, 7, w, h)}"/></g></g>')
    return svg(w, h, "Matheus Maciel, fullstack developer", body, style)

PHRASES = [
    "Building applytide, an AI job-application agent with an MCP server",
    "At bolttech since 2022, shipping insurtech microservices",
    "TypeScript, Node.js and React by day; Python and Go for services",
    "When the code ships, I paddle out",
]

def typing(t):
    w, h, n, per = 900, 52, len(PHRASES), 4.0
    c = THEMES[t]; total = n * per; body = ""; cur = []
    for i, ph in enumerate(PHRASES):
        d, tw = text(ph, 22, 0, 34, 600, 100, "start")
        x0 = (w - tw) / 2
        d, _ = text(ph, 22, x0, 34, 600, 100)
        a, b = i * per / total, (i + 1) * per / total
        k = lambda f: round(a + (b - a) * f, 4)
        kt = sorted(set([0, k(0), k(.4), k(.85), k(1), 1]))
        vals = {0: 0, k(0): 0, k(.4): tw + 6, k(.85): tw + 6, k(1): 0, 1: 0}
        body += (f'<clipPath id="k{i}"><rect x="{x0 - 2:.1f}" y="0" height="{h}" width="0">'
                 f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" '
                 f'keyTimes="{";".join(map(str, kt))}" values="{";".join(f"{vals[x]:.1f}" for x in kt)}"/></rect></clipPath>'
                 f'<path clip-path="url(#k{i})" fill="{c["ink"]}" d="{d}"/>')
        cur += [(k(0), x0), (k(.4), x0 + tw + 4), (k(.85), x0 + tw + 4), (k(.98), x0)]
    cur.append((1, cur[0][1]))
    ks = [k for k, _ in cur]
    body += (f'<rect y="12" width="3" height="28" fill="{SUN}">'
             f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" keyTimes="{";".join(map(str, ks))}" values="{";".join(f"{v:.1f}" for _, v in cur)}"/>'
             f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    return svg(w, h, "; ".join(PHRASES), body)

BOARDS = [  # name, colour, kind, line under the name
    ("applytide", SUN, "AI job-application agent"),
    ("cutline", SAND, "WSL cutline scenarios"),
    ("fundb", "#02A9B1", "Cognitive database in Rust"),
    ("chess-game", "#91B8F1", "Browser chess, vanilla JS"),
]
BOARD = "M110 14 C150 40 162 150 160 240 C158 300 140 336 110 340 C80 336 62 300 60 240 C58 150 70 40 110 14Z"

def board(i, t):
    name, col, line = BOARDS[i]
    c = THEMES[t]; w, h = 220, 440
    label, _ = text(name, 22, 0, 0, 900, 125, "middle")
    title, tw = text(name, 20, 110, 392, 850, 118, "middle")
    if tw > 210: title, _ = text(name, 17, 110, 392, 850, 112, "middle")
    sub, _ = text(line, 13.5, 110, 418, 500, 100, "middle")
    style = ("@keyframes b{50%{transform:translateY(-8px) rotate(1.5deg)}}"
             f".f{{animation:b 4s ease-in-out infinite;animation-delay:-{i}s;transform-origin:110px 180px}}")
    stripe = "#0B2229" if col != SUN else SAND
    body = (f'<defs><clipPath id="c"><path d="{BOARD}"/></clipPath></defs><g class="f">'
            f'<path d="{BOARD}" transform="translate(7 8)" fill="#082830" opacity=".55"/>'
            f'<path d="{BOARD}" fill="{col}"/>'
            f'<g clip-path="url(#c)"><rect x="40" y="214" width="140" height="10" fill="{stripe}" opacity=".85"/>'
            f'<rect x="40" y="252" width="140" height="10" fill="{stripe}" opacity=".85"/></g>'
            f'<path d="M110 22 V332" stroke="#0B2229" stroke-opacity=".35" stroke-width="2"/>'
            f'<path d="M110 310 l-7 26 h14z" fill="#0B2229" opacity=".7"/>'
            f'<g transform="translate(118 120) rotate(90)"><path fill="{ONSUN}" d="{label}"/></g></g>'
            f'<path fill="{c["ink"]}" d="{title}"/><path fill="{c["mut"]}" d="{sub}"/>')
    return svg(w, h, f"{name}: {line}", body, style)

def shore(t):
    w, h = 900, 150
    big, _ = text("Let's build something.", 30, 450, 98, 900, 125, "middle")
    sub, _ = text("Open to remote roles", 16, 450, 128, 500, 100, "middle")
    style = "@keyframes d{to{transform:translateX(-280px)}}.w{animation:d 12s linear infinite}"
    top = THEMES[t]
    body = (f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs><g clip-path="url(#r)">'
            f'<rect width="{w}" height="{h}" fill="{SAND}"/>'
            f'<g class="w"><path fill="{DEEP}" d="M0 0 H{w*2} V26 ' +
            " ".join(f"Q{x-35} 46 {x-70} 26 T{x-140} 26" for x in range(w * 2, 0, -140)) +
            ' V0 Z"/></g>'
            f'<path fill="#0B2229" d="{big}"/><path fill="#3E5359" d="{sub}"/></g>')
    return svg(w, h, "Let's build something. Open to remote roles.", body, style)

def button(label, primary):
    d, tw = text(label, 16, 0, 0, 800, 112)
    w = int(tw + 48); h = 44
    d, _ = text(label, 16, w / 2, 28, 800, 112, "middle")
    fill = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="21" fill="{SUN if primary else SAND}" stroke="#0B2229" stroke-width="{0 if primary else 2}"/>'
    return svg(w, h, label, fill + f'<path fill="#0B2229" d="{d}"/>')

def main():
    for t in THEMES:
        (OUT / f"banner-{t}.svg").write_text(banner(t))
        (OUT / f"typing-{t}.svg").write_text(typing(t))
        for i, b in enumerate(BOARDS):
            (OUT / f"board-{b[0]}-{t}.svg").write_text(board(i, t))
    (OUT / "shore.svg").write_text(shore("light"))
    for lab, f, p in [("Portfolio", "btn-portfolio", True), ("LinkedIn", "btn-linkedin", False), ("Email", "btn-email", False)]:
        (OUT / f"{f}.svg").write_text(button(lab, p))

main()
