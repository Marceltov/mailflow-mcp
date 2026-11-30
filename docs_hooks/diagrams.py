"""MkDocs hook: draws every `sequenceDiagram` in the pages as inline SVG in the site's look.

The source stays Mermaid in the page, so GitHub renders it too. Understood: participant, actor, `->>`, `-->>` and
`Note over` one participant; anything else stops the build. Each diagram is drawn twice, for wide and for narrow screens, and
CSS shows one. Steps taken by the `actor` (the reader) are filled pills, the others plain text. Colours: extra.css.
"""

import re
import textwrap
from html import escape
from pathlib import Path

import material

ICONS = Path(material.__file__).parent / "templates/.icons/material"
ICON = {
    "Claude": "creation",
    "Client": "creation",
    "Sign-in": "lock-outline",
    "mailflow-mcp": "connection",
    "MailFlow": "email-outline",
    "Authentik": "key-outline",
}
FENCE = re.compile(r"^```mermaid\nsequenceDiagram\n(.*?)^```$", re.M | re.S)
MESSAGE = re.compile(r"(\w+)(-->>|->>)(\w+): (.+)")
CHAR = 0.56  # average width of a character in Inter, in em


def parse(source):
    people, steps = {}, []
    for line in filter(None, map(str.strip, source.splitlines())):
        if m := re.fullmatch(r"(participant|actor) (\w+) as (.+)", line):
            people[m[2]] = (m[3], m[1] == "actor")
        elif (m := MESSAGE.fullmatch(line)) and m[1] in people and m[3] in people:
            steps.append((m[1], m[3], m[4], m[2] == "-->>"))
        elif (m := re.fullmatch(r"Note over (\w+): (.+)", line)) and m[1] in people:
            steps.append((m[1], None, m[2], False))
        else:
            raise ValueError(f"docs_hooks/diagrams.py can't draw this line: {line}")
    return people, steps


def icon(name, actor):
    svg = (ICONS / f"{'account' if actor else ICON.get(name, 'cube-outline')}.svg").read_text(encoding="utf-8")
    return re.search(r'<path d="[^"]+"\s*/>', svg)[0]


def draw(people, steps, width, font, kind):
    pitch = width / len(people)
    x = {p: pitch * (i + 0.5) for i, p in enumerate(people)}
    card, head = min(pitch - 8, 156), 72
    parts, y = [], head + 14
    for i, (a, b, text, reply) in enumerate(steps):
        you = people[a][1]
        mid = (x[a] + x[b]) / 2 if b else x[a]
        # As wide as the arrow, or as a readable line of text where the arrow is short.
        room = max(abs(x[a] - x[b]) - 24 if b else 0, 11 * font)
        lines = textwrap.wrap(text, max(8, int(room / (font * CHAR))), break_long_words=False)
        w = max(map(len, lines)) * font * CHAR + 24
        mid = min(max(mid, w / 2 + 2), width - w / 2 - 2)
        line = font * 1.3
        h = len(lines) * line + 8
        group = [f'<g class="{"mf-seq-you" if you and b else "mf-seq-note" if not b else "mf-seq-step"}">']
        if (you and b) or not b:
            group.append(f'<rect x="{mid - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h / 2, 13):.1f}"/>')
        for n, t in enumerate(lines):
            group.append(f'<text x="{mid:.1f}" y="{y + 4 + line * (n + 0.75):.1f}" font-size="{font}" text-anchor="middle">{escape(t)}</text>')
        y += h
        if b:
            y += 9
            d = 1 if x[b] > x[a] else -1
            start, end = x[a] + 7 * d, x[b] - 3 * d
            group.append(f'<path class="mf-seq-arrow{" mf-seq-reply" if reply else ""}" d="M{start:.1f},{y:.1f} H{end - 8 * d:.1f}"/>')
            group.append(f'<path class="mf-seq-tip" d="M{end:.1f},{y:.1f} l{-10 * d},-5 v10 z"/>')
            group.append(f'<circle class="mf-seq-from" cx="{x[a]:.1f}" cy="{y:.1f}" r="4"/>')
            group.append(
                f'<circle class="mf-seq-dot" r="4"><animateMotion path="M{start:.1f},{y:.1f} H{end - 8 * d:.1f}"'
                f' dur="2.4s" begin="{i * 0.3:.1f}s" repeatCount="indefinite"/></circle>'
            )
        y += 18
        parts.append("".join([*group, "</g>"]))
    heads = []
    for p, (name, actor) in people.items():
        heads.append(f'<path class="mf-seq-life" d="M{x[p]:.1f},{head} V{y:.1f}"/>')
        heads.append(
            f'<g class="mf-seq-head"><rect x="{x[p] - card / 2:.1f}" y="1" width="{card:.1f}" height="{head - 2}" rx="14"/>'
            f'<g transform="translate({x[p] - 12:.1f},12)">{icon(name, actor)}</g>'
            f'<text x="{x[p]:.1f}" y="57" font-size="{min(font, 13, (card - 4) / (len(name) * 0.6)):.1f}" text-anchor="middle">{escape(name)}</text></g>'
        )
    words = ". ".join(f"{people[a][0]} to {people[b][0]}: {t}" if b else f"{people[a][0]}: {t}" for a, b, t, _ in steps)
    return (
        f'<svg class="mf-seq-{kind}" viewBox="0 0 {width} {y:.0f}" role="img" aria-label="{escape(words)}" style="max-width:{width}px">'
        f"{''.join(heads)}{''.join(parts)}</svg>"
    )


def figure(match):
    people, steps = parse(match[1])
    wide = draw(people, steps, max(560, 180 * len(people)), 14, "wide")
    return f'<figure class="mf-seq">{wide}{draw(people, steps, 340, 13, "narrow")}</figure>'


def on_page_markdown(markdown, **_):
    return FENCE.sub(figure, markdown)
