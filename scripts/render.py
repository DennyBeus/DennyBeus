"""Generate one horizontally scrollable, fixed-height GitHub README editor."""

from html import escape
from pathlib import Path

from scripts.documents import documents
from scripts.editor import CONTACTS, FILES, contact, panes, tab, title
from scripts.portfolio import fetch_portfolio

ROOT = Path(__file__).resolve().parents[1]
COMPACT = "(max-width: 640px), (min-width: 768px) and (max-width: 1023px)"
PAD = '<img align="top" width="16" alt="" src="./assets/gutter.svg">'


def picture(name, alt, width=100):
    return (f'<picture><source media="{COMPACT}" srcset="./assets/narrow/{name}.svg">'
            f'<img align="top" width="{width:g}%" src="./assets/{name}.svg" '
            f'alt="{escape(alt)}"></picture>')


def strip(parts, initial, *, repeat=False):
    # GitHub's pre has 16px of padding. Include it on both sides of each
    # fragment so scrolling from either direction lands on the same pixels.
    result = []
    for i, (url, image) in enumerate(parts):
        extra = ' tabindex="-1"' if repeat else ""
        before = PAD if i == 0 and not initial else ""
        after = PAD if i == len(parts) - 1 else ""
        result.append(f'<a href="{escape(url)}"{extra}>{before}{image}{after}</a>')
    return "".join(result)


def panel_url(profile, key, part):
    if key in ("projects", "services"):
        i = min(part, 3) if key == "projects" else min(part, 3) // 2
        if i < len(profile[key]):
            return profile[key][i]["url"]
    return None


def render(profile):
    assets = {"gutter.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="1"/>\n'}
    for compact in (True, False):
        prefix = "narrow/" if compact else ""
        files = documents(profile, compact)
        assets[prefix + "title.svg"] = title(compact)
        for i, item in enumerate(CONTACTS):
            assets[f"{prefix}contact-{i}.svg"] = contact(*item, compact)
        for file in FILES:
            key = file[0]
            for active in (False, True):
                suffix = "-active" if active else ""
                assets[f"{prefix}tab-{key}{suffix}.svg"] = tab(file, active, compact)
            for i, svg in enumerate(panes(file, files[key], compact)):
                if key != "about" or i != 3:
                    assets[f"{prefix}{key}-{i}.svg"] = svg

    # Start flush with the pre's left padding. A second copy of about.md
    # gives its fragment the same two gutters as every other destination.
    rows = [[] for _ in range(7)]
    for index, file in enumerate((FILES[0], *FILES)):
        key = file[0]
        heading = picture("title", "denny@beus: ~/profile")
        dest_id = key if index else "profile"
        before = PAD if index else ""
        rows[0].append(f'<a id="{dest_id}" tabindex="-1">{before}{heading}{PAD}</a>')
        tabs = []
        for dest, name, _, cells, _ in FILES:
            suffix = "-active" if dest == key else ""
            image = picture(f"tab-{dest}{suffix}", name, cells * 100 / 80)
            tabs.append((f"#user-content-{dest}", image))
        rows[1].append("<span>" + strip(tabs, initial=index == 0, repeat=index > 0) + "</span>")
        bounds = [0, 3, 6, 9, 11, 12]
        for part, (start, end) in enumerate(zip(bounds, bounds[1:])):
            if key == "about" and part == 3:
                parts = [(profile["links"][label], picture(f"contact-{i}", label, cells * 100 / 80))
                         for i, (label, _, cells) in enumerate(CONTACTS)]
            else:
                alt = " ".join(files[key][start:end]).strip()
                url = panel_url(profile, key, part)
                image = picture(f"{key}-{part}", alt)
                if not url or not alt:
                    rows[part+2].append(f'<a id="pane-{index}-{part}">{before}{image}{PAD}</a>')
                    continue
                parts = [(url, image)]
            rows[part+2].append(strip(parts, initial=index == 0))
    grid = "\n".join("".join(row) for row in rows)
    return (f'<!-- Generated from https://dennybeus.github.io/ by python3 -m scripts.render -->\n'
            f'<pre>{grid}</pre>\n'), assets


if __name__ == "__main__":
    markdown, assets = render(fetch_portfolio())
    for name, svg in assets.items():
        path = ROOT / "assets" / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(svg, encoding="utf-8")
    (ROOT / "README.md").write_text(markdown, encoding="utf-8")
