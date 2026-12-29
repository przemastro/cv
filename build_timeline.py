"""Run from the repo root with Python 3, Pillow and DejaVu Sans installed."""
from pathlib import Path
from html import escape
import re
from PIL import ImageFont

source = Path("TIMELINE.md").read_text(encoding="utf-8")
rows = re.split(r"^### ([\d–]+) · (.+)$", source, flags=re.M)[1:]
assert rows and len(rows) % 3 == 0
y = 24
parts = []
nodes = []
for year, title, body in zip(*[iter(rows)] * 3):
    year_id = int(year[:4])
    if year_id == 2024:
        body = re.sub(r"^I started working for [^\n]+$", "I started working for an online bookseller.", body, flags=re.M)
    accent = ("#ffce87" if year_id == 2027 else "#79e5d3" if year_id >= 2020
              else "#87c9ff" if year_id >= 2011 else "#c6b5ff")
    top = y
    nodes.append(top + 37)
    parts.append(f'<g id="year-{year_id}"><title>{escape(year+" · "+title)}</title>')
    parts.append(f'<circle cx="142" cy="{top+37}" r="12" fill="{accent}" opacity=".16"/>')
    parts.append(f'<circle cx="142" cy="{top+37}" r="6" fill="{accent}"/>')
    parts.append(f'<text x="120" y="{top+43}" text-anchor="end" fill="{accent}" font-weight="bold" font-size="17">{year}</text>')
    card = len(parts)
    y += 44
    for line in [title] + body.splitlines():
        if not line.strip() or line.startswith(("<a ", "---")):
            continue
        heading = line == title
        bold = heading or line.startswith("**")
        color = accent if heading else "#ffffff" if bold else "#d2dfec"
        size = 23 if heading else 17
        font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
        plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line).replace("*", "")
        lines = [""]
        for word in plain.split():
            test = (lines[-1] + " " + word).strip()
            if font.getlength(test) > 678:
                lines.append(word)
            else:
                lines[-1] = test
        for text in lines:
            weight = 700 if bold else 400
            parts.append(f'<text x="194" y="{y}" fill="{color}" font-weight="{weight}" font-size="{size}">{escape(text)}</text>')
            y += 29 if heading else 24
        y += 6 if bold else 10
    parts.insert(card, f'<rect x="169" y="{top}" width="728" height="{y-top-3}" rx="14" fill="#112c40"/>')
    parts.append("</g>")
    y += 15
output = [f'<svg xmlns="http://www.w3.org/2000/svg" width="920" height="{y}" viewBox="0 0 920 {y}" font-family="DejaVu Sans, sans-serif">',
          '<title>Full timeline · 2027 plans to 1984</title>',
          f'<rect width="920" height="{y}" rx="20" fill="#0b192e"/>',
          f'<path d="M142 {nodes[0]} V{nodes[1]}" stroke="#ffce87" stroke-dasharray="5 6" stroke-width="2"/>',
          f'<path d="M142 {nodes[1]} V{nodes[-1]}" stroke="#507990" stroke-width="2"/>',
          *parts, '</svg>']
Path("career-history.svg").write_text("\n".join(output)+"\n", encoding="utf-8")
