"""Draw the opening frame of the profile editor in its two README sizes."""

from html import escape
import re
from textwrap import wrap


def editor(profile: dict, compact: bool = False) -> str:
    width = 360 if compact else 846
    gutter = 42 if compact else 65
    text_x = gutter + (11 if compact else 21)
    heading_size = 30 if compact else 46
    body_size = 13 if compact else 17
    role_size = 13 if compact else 16
    row_step = 18 if compact else 24
    title_y = 81 if compact else 103
    marker = '<tspan fill="#79c0ff"># </tspan>'

    roles = profile["title"].split(" | ")
    role_lines = []
    for role in roles:
        if role_lines and len(role_lines[-1] + " · " + role) <= (36 if compact else 74):
            role_lines[-1] += " · " + role
        else:
            role_lines.append(role)

    sentences = re.split(r"(?<=[.!?])\s+", profile["bio"])
    excerpt = next((s for s in sentences if s.startswith("I build ")), sentences[0])
    body_lines = wrap(excerpt, width=36 if compact else 68)
    role_y = title_y + (27 if compact else 34)
    body_y = role_y + row_step * len(role_lines) + (10 if compact else 13)
    status_y = body_y + row_step * (len(body_lines) - 1) + (35 if compact else 40)
    height = status_y + (12 if compact else 15)

    def row(y, number, markup, size, color, weight="400"):
        delay = min(0.65 + 0.19 * number, 1.65)
        effect = "heading" if number == 1 else "row"
        return (
            f'<g class="{effect}" style="--delay:{delay:.2f}s">'
            f'<text x="{gutter - 12}" y="{y}" text-anchor="end" fill="#9198a1" '
            f'font-size="{11 if compact else 13}">{number:02}</text>'
            f'<text x="{text_x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}">{markup}</text></g>'
        )

    name = escape(profile["name"])
    cursor = '<tspan class="cursor" fill="#58a6ff">▍</tspan>'
    rows = [row(title_y, 1, marker + name + cursor, heading_size, "#f0f6fc", "700")]
    for index, role in enumerate(role_lines):
        rows.append(row(role_y + row_step * index, len(rows) + 1, escape(role), role_size, "#a5d6ff"))
    for index, line in enumerate(body_lines):
        rows.append(row(body_y + row_step * index, len(rows) + 1, escape(line), body_size, "#c9d1d9"))

    footer_top = status_y - (18 if compact else 21)
    status = "UTF-8" if compact else "Markdown  ·  UTF-8"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">{name} · about.md</title>
  <desc id="desc">{escape(profile["title"])}. {escape(excerpt)}</desc>
  <style>
    text {{ font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace; }}
    @media (prefers-reduced-motion: no-preference) {{
      .heading {{ animation: type .65s steps({len(profile["name"]) + 1}) .22s backwards; }}
      .cursor {{ animation: blink .56s steps(2) .88s 2; }}
      .row {{ animation: reveal .32s ease-out var(--delay) backwards; }}
      .underline {{ animation: trace .55s cubic-bezier(.65,0,.35,1) backwards; }}
    }}
    @keyframes type {{
      from {{ clip-path: inset(0 {width-text_x-heading_size*1.2:.1f}px 0 0) view-box; }}
      to {{ clip-path: inset(0 {width-text_x-heading_size*.6*(len(profile["name"])+3):.1f}px 0 0) view-box; }}
    }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes reveal {{ from {{ opacity: 0; transform: translateY(3px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes trace {{ from {{ transform: translateX({width-128}px); }} to {{ transform: translateX(0); }} }}
  </style>
  <rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="7" fill="#0d1117" stroke="#484f58"/>
  <path d="M1 7Q1 1 7 1H{width-7}Q{width-1} 1 {width-1} 7V39H1Z" fill="#161b22"/>
  <g fill="none" stroke="#30363d">
    <path d="M1 39.5H{width-1} M127.5 1V39 M{gutter}.5 40V{footer_top} M1 {footer_top}.5H{width-1}"/>
  </g>
  <g font-size="{13 if compact else 14}">
    <text x="17" y="25" fill="#79c0ff">◆</text>
    <text x="38" y="25" fill="#f0f6fc">about.md</text>
    <text x="{width-17}" y="25" fill="#a0a9b5" text-anchor="end">~/profile/</text>
  </g>
  <path class="underline" d="M1 39H127" fill="none" stroke="#58a6ff" stroke-width="2"/>
  {''.join(rows)}
  <g font-size="{11 if compact else 13}">
    <text x="16" y="{status_y}" fill="#a0a9b5"><tspan fill="#79c0ff">⑂ </tspan>main</text>
    <text x="{width-17}" y="{status_y}" text-anchor="end" fill="#a0a9b5">{status}</text>
  </g>
</svg>
'''
