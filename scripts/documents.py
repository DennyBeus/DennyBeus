"""Fit the public portfolio into fixed-size, plain-text editor buffers."""

import json
import keyword
import re
from textwrap import wrap


def _about(profile, width, compact):
    title = profile["title"].replace(" | ", " · ")
    sentences = re.split(r"(?<=[.!?])\s+", profile["bio"])
    bio = next((s for s in sentences if s.startswith("I build ")), sentences[0])
    lines = [""] * (17 if compact else 11)
    lines[0] = "# " + profile["name"]
    roles = title.split(" · ") if compact else [title]
    for start, end, text in (
        (2, 6 if compact else 4, roles),
        (6 if compact else 4, 10 if compact else 7, wrap(bio, width)),
        (10 if compact else 7, len(lines) - 2, wrap("Currently working on AI agents and automation.", width)),
    ):
        if len(text) > end - start:
            raise ValueError("About text overlaps the next editor section")
        lines[start:start + len(text)] = text
    # The final two rows are reserved for contact links and the cursor.
    return lines


def _skills(items, width):
    categories = {
        "languages": ["Python", "SQL"],
        "machine_learning": ["sklearn and PyTorch"],
        "ai": ["AI, ML, and LLM integration", "RAG", "Agentic search"],
        "integration": ["REST, GraphQL, MCP, and A2A"],
    }
    split_tags = {
        "sklearn and PyTorch": ["scikit-learn", "PyTorch"],
        "REST, GraphQL, MCP, and A2A": ["REST", "GraphQL", "MCP", "A2A"],
        "SDD and openspec": ["SDD", "openspec"],
    }
    groups = {name: [] for name in (*categories, "engineering")}
    for item in items:
        group = next((key for key, tags in categories.items() if item in tags), "engineering")
        groups[group].extend(split_tags.get(item, [item]))

    indent = " " if width < 40 else "  "
    lines = ["{"]
    for key, values in groups.items():
        if not values:
            continue
        label = f'{indent}"{key}": '
        inline = label + json.dumps(values, ensure_ascii=False) + ","
        if len(inline) <= width:
            lines.append(inline)
            continue
        lines.append(label + "[")
        for index, value in enumerate(values):
            token = json.dumps(value, ensure_ascii=False)
            if index < len(values) - 1:
                token += ","
            if index and len(lines[-1]) + 1 + len(token) <= width:
                lines[-1] += " " + token
            else:
                lines.append(indent + "  " + token)
        if width < 40 and len(lines[-1]) + 2 <= width:
            lines[-1] += "],"
        else:
            lines.append(indent + "],")
    lines[-1] = lines[-1].removesuffix(",")
    return [*lines, "}"]


def _wrapped(text, width, limit):
    lines = wrap(text, width)
    if len(lines) > limit:
        lines = lines[:limit]
        lines[-1] = lines[-1][:width-1].rstrip() + "…"
    return lines


def _project(card, width, height):
    name = re.sub(r"\W", "_", card["name"])
    if not name.isidentifier() or keyword.iskeyword(name):
        name = "repo_" + name
    summary = card["description"]
    if len(summary) > width - 7:
        summary = re.split(r"(?<=[.!?])\s+", summary, maxsplit=1)[0]
    parts = _wrapped(summary, width - 7, height - 2)
    strings = [f"    {json.dumps(part + (' ' if i < len(parts) - 1 else ''), ensure_ascii=False)}"
               for i, part in enumerate(parts)]
    return [f"{name} = (", *strings, ")"]


def _cards(cards, slots, rows, width, *, projects=False):
    # Each block is a separate link. Its position must match its image slice.
    height = rows // slots
    lines = [""] * rows
    for index, card in enumerate(cards[:slots]):
        if projects:
            block = _project(card, width, height)
        else:
            block = [card["name"], *_wrapped(card["description"], width, height - 1)]
        start = index * height
        lines[start:start + len(block)] = block
    return lines


def documents(profile: dict, compact: bool = False) -> dict[str, list[str]]:
    width, rows = (34, 20) if compact else (71, 12)
    experience = []
    for entry in profile["experience"]:
        if experience:
            experience.append("")
        experience.extend([f'[{entry["dates"]}]', *wrap(entry["name"], width)])

    files = {
        "about": _about(profile, width, compact),
        "skills": _skills(profile["skills"], width),
        "projects": _cards(profile["projects"], 4, rows, width, projects=True),
        "experience": experience,
        "services": _cards(profile["services"], 2, rows, width),
    }
    for key, lines in files.items():
        if len(lines) > rows or any(len(line) > width for line in lines):
            raise ValueError(f"{key} does not fit the {width} x {rows} editor buffer")
    return files
