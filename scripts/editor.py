"""Static adaptation of ASCII Magic's pieces/tab-bar.js (see licenses/ascii-magic-art.txt).

https://github.com/kailashsr38/ascii-magic-art/blob/main/pieces/tab-bar.js
Keep the 80 x 20 cell layout. Cut it at tab and link boundaries for GitHub.
"""

import re
from html import escape

# Key, filename, narrow label, width in cells, file marker
FILES = (
    ("about", "about.md", "about", 14, "#79c0ff"),
    ("skills", "skills.json", "skills", 16, "#a5d6ff"),
    ("projects", "projects.py", "repos", 16, "#7ee787"),
    ("experience", "experience.log", "work", 18, "#d2a8ff"),
    ("services", "services.md", "setup", 16, "#f2cc60"),
)
INK, MUTED, EDGE, RULE = "#e6edf3", "#9aa5b1", "#596675", "#30363d"
BLUE, LILAC, STRING = "#79c0ff", "#d2a8ff", "#a5d6ff"
CONTACTS = (("Website", "Web", 20), ("Telegram", "TG", 14),
            ("LinkedIn", "LinkedIn", 18), ("Beus Research", "Research", 28))


def svg(width, height, content):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="#0d1117"/>
<g font-family="ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace" font-size="20" fill="{INK}">
{chr(10).join(content)}
</g>
</svg>
"""


def text(x, y, string, color=INK):
    return (f'<text x="{x*12}" y="{y*20+16}" fill="{color}" '
            f'xml:space="preserve">{escape(string)}</text>')


def path(d, color, weight=1.5):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{weight}"/>'


def title(compact):
    cols = 40 if compact else 80
    title = "denny@beus: ~/profile"
    w = cols * 12
    return svg(w, 60, [
        path(f"M6 60V16Q6 10 12 10H{w-12}Q{w-6} 10 {w-6} 16V60M6 50H{w-6}", EDGE),
        text(2, 1, "●", "#ff7b72"), text(4, 1, "●", "#f2cc60"), text(6, 1, "●", "#7ee787"),
        text((cols - len(title)) / 2, 1, title),
    ])


def contact(label, short, cells, compact):
    first, last = label == CONTACTS[0][0], label == CONTACTS[-1][0]
    w = cells * (6 if compact else 12)
    parts = []
    if first:
        parts += [path("M6 0V40", EDGE),
                  text(1 if compact else 3, 0, "16" if compact else "10", MUTED),
                  text(1 if compact else 3, 1, "17" if compact else "11", MUTED),
                  text(5 if compact else 7, 1, "▋")]
    if last:
        parts.append(path(f"M{w-6} 0V40", EDGE))
    x = (5 if compact else 7) if first else 0
    parts.append(text(x, 0, short if compact else f"[{label}]", BLUE))
    return svg(w, 40, parts)


def tab(file, active, compact):
    key, name, short, cells, color = file
    if compact:
        name, cells = short, cells // 2
    w = cells * 12
    first, last = key == "about", key == "services"
    parts = []
    if first:
        parts.append(path("M6 0V40", EDGE))
    if last:
        parts.append(path(f"M{w-6} 0V40", EDGE))
    if not last:
        parts.append(path(f"M{w-1} 0V30", RULE))
    start = (cells - len(name)) / 2
    if active and not compact:
        parts.append(text(start - 1.4, 0, "●", color))
    parts.append(text(start, 0, name, INK if active else MUTED))
    parts.append(path(f"M{12 if first else 0} 30H{w-12 if last else w}",
                      BLUE if active else RULE, 3 if active else 1.5))
    return svg(w, 40, parts)


def code(key, index, line, compact):
    if not line:
        return []
    x, y = (5 if compact else 7), index + 5
    if key == "skills":
        parts = []
        last = 0
        for match in re.finditer(r'"(?:[^"\\]|\\.)*"', line):
            parts.append(text(x + last, y, line[last:match.start()]))
            color = BLUE if line[match.end():].startswith(":") else STRING
            parts.append(text(x + match.start(), y, match.group(), color))
            last = match.end()
        parts.append(text(x + last, y, line[last:]))
        return parts
    if key == "experience":
        color = LILAC if re.match(r"\[?\d{4}", line) else INK
    elif key in ("projects", "services"):
        interval = (5 if compact else 3) * (2 if key == "services" else 1)
        color = BLUE if index % interval == 0 else INK
    else:
        color = BLUE if line.startswith("#") else INK
    return [text(x, y, line, color)]


def panes(file, lines, compact):
    """Keep the links in separate strips, including the contacts on line 10."""
    key, name, *_ = file
    cols, step = (40, 5) if compact else (80, 3)
    if len(lines) > 4 * step or any(len(line) > cols - (6 if compact else 9) for line in lines):
        raise ValueError(f"{name} exceeds the editor grid")
    w = cols * 12
    footer = 5 + 4 * step
    bounds = [3, 5 + step, 5 + step * 2, 5 + step * 3, 7 + step * 3, footer + 3]
    for part, (start, end) in enumerate(zip(bounds, bounds[1:])):
        height = (end - start) * 20
        content = []
        if not part:
            content.append(text(2, 3, "~/profile/" + name, MUTED))
        for i in range(max(0, start - 5), min(len(lines), end - 5)):
            content.append(text(1 if compact else 3, i + 5, str(i+1).rjust(2), MUTED))
            content.extend(code(key, i, lines[i], compact))
            if key == "skills" and i == len(lines) - 1:
                content.append(text((5 if compact else 7) + len(lines[i]), i+5, "▋"))
        if part == 4:
            y = footer * 20 + 10
            bottom = end * 20 - 10
            content.extend([
                path(f"M12 {y}H{w-12}", RULE),
                path(f"M6 {bottom-4}Q6 {bottom} 12 {bottom}H{w-12}Q{w-6} {bottom} {w-6} {bottom-4}", EDGE),
                text(2, footer+1, "◆ main", LILAC),
                text(11, footer+1, name if compact else f"5 files   {name}", MUTED),
                text(cols-7 if compact else cols-26, footer+1,
                     "UTF-8" if compact else f"Ln {len(lines)}, Col {len(lines[-1])+1}   UTF-8", MUTED),
            ])
        side = height - 14 if part == 4 else height
        frame = path(f"M6 0V{side}M{w-6} 0V{side}", EDGE)
        yield svg(w, height, [frame, f'<g transform="translate(0 {-start*20})">', *content, '</g>'])
