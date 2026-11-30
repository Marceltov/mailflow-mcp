"""MkDocs hook: draws every `sequenceDiagram` and `flowchart` in the pages as inline SVG in the site's look.

The source stays Mermaid in the page, so GitHub renders it too. Understood: participant, actor, `->>`, `-->>` and
`Note over` one participant; in a flowchart nodes (`[]`, `{}`, `[()]`), labelled edges and one `subgraph`, as a chain of
nodes with at most one exit to the side of each; anything else stops the build. Each diagram is drawn twice, for wide and for narrow screens, and
CSS shows one. Steps taken by the `actor` (the reader) are filled pills, the others plain text. Colours: extra.css.
"""

import base64
import re
import textwrap
from html import escape
from pathlib import Path

import material

ICONS = Path(material.__file__).parent / "templates/.icons/material"
ICON = {
    "Claude": "creation",
    "Client": "creation",
    "MCP client": "creation",
    "mailflow-mcp": "connection",
    "Authentik": "key-outline",
    "Reverse proxy": "web",
    "Sign-in": "lock-outline",
    "17 tools": "tools",
    "GuardedTransport": "shield-check-outline",
    "/data": "database-lock-outline",
    "a tool call": "hammer-wrench",
    "a pull request": "source-pull",
    "main": "source-branch",
    "done": "check",
    "question": "help-circle-outline",
    "refused": "close-circle-outline",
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


LOGO = base64.b64encode((Path(__file__).parents[1] / "docs/assets/mailflow.svg").read_bytes()).decode()


def icon(name, actor=False):
    if name.startswith("MailFlow"):
        # Not `href`: Material's instant navigation sets .href on every element that has one, and an SVG image's is
        # read-only, so the script stops and the page never changes.
        return f'<image width="24" height="24" xlink:href="data:image/svg+xml;base64,{LOGO}"/>'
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


FLOW = re.compile(r"^```mermaid\nflowchart \w+\n(.*?)^```$", re.M | re.S)
NODE = r'(?P<id{0}>\w+)(?:\[\("?/?(?P<store{0}>[^)"]+)"?\)\]|\["?(?P<box{0}>[^\]"]+)"?\]|\{{(?P<ask{0}>[^}}]+)\}})?'
EDGE = re.compile(NODE.format(1) + r'\s*(?:--\s+(?P<word>\w+)\s+-->|(?:-->|-\.->)(?:\|"?(?P<label>[^|"]+)"?\|)?)\s*' + NODE.format(2))


def parse_flow(source):
    """Nodes {id: (lines, kind)}, edges [(from, to, label)] and the subgraph (title, ids)."""
    nodes, edges, group, inside = {}, [], None, False

    def node(m, n, key):
        for kind in ("store", "box", "ask"):
            if text := m[f"{kind}{n}"]:
                nodes[key] = (("/" if kind == "store" else "") + text).split("<br/>"), kind
        nodes.setdefault(key, ([key], "box"))
        if inside:
            group[1].append(key)

    for line in filter(None, map(str.strip, source.splitlines())):
        if m := re.fullmatch(r'subgraph \w+\["(.+)"\]', line):
            group, inside = (m[1], []), True
        elif line == "end":
            inside = False
        elif m := EDGE.fullmatch(line):
            a, b = m["id1"], m["id2"]
            node(m, 1, a)
            node(m, 2, b)
            edges.append((a, b, m["label"] or m["word"] or ""))
        else:
            raise ValueError(f"docs_hooks/diagrams.py can't draw this line: {line}")
    return nodes, edges, group


def chain(nodes, edges):
    """The longest way through the flow; of two as long, the one written last."""

    def longest(key):
        ways = [longest(b) for a, b, _ in edges if a == key]
        return [key, *max(reversed(ways), key=len, default=[])]

    [start] = set(nodes) - {b for _, b, _ in edges}
    return longest(start)


def box(x, y, w, h, lines, kind, font):
    """A node: its icon at the left, its lines beside it."""
    name = lines[0].rstrip(":")
    pic = icon("question" if kind == "ask" else "refused" if kind == "refused" else name)
    text = "".join(
        f'<text x="{x + 46:.1f}" y="{y + h / 2 + font * 1.3 * (i - (len(lines) - 1) / 2) + font * 0.36:.1f}" font-size="{font}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    shape = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="14"/>'
    return f'<g class="mf-flow-{kind}">{shape}<g transform="translate({x + 13:.1f},{y + h / 2 - 12:.1f})">{pic}</g>{text}</g>'


def draw_flow(nodes, edges, group, font, kind):
    spine = chain(nodes, edges)
    exits = {a: (b, label) for a, b, label in edges if b not in spine}
    down = {a: (b, label) for a, b, label in edges if b in spine}
    if set(nodes) != set(spine) | {b for b, _ in exits.values()}:
        raise ValueError("docs_hooks/diagrams.py draws a chain with one exit per node; this flowchart is wider")

    def width(keys):
        return max((max(map(len, nodes[k][0])) for k in keys), default=0) * font * CHAR + 68

    main, side = width(spine), width([b for b, _ in exits.values()]) if exits else 0
    label_room = (max(len(label) for _, label in exits.values()) * font * CHAR + 46) if exits else 0
    if kind == "narrow":  # the exits go under their node, to the right
        label_room = 0
    pad = 22 if group else 2
    total = pad * 2 + main + label_room + side
    if kind == "narrow":
        total = max(pad * 2 + main, pad + 60 + side + pad)
    parts, back, x, cx, y, top, bottom = [], [], pad, pad + (30 if kind == "narrow" and exits else main / 2), 2, None, None
    for i, key in enumerate(spine):
        lines, shape = nodes[key]
        if group and key in group[1] and top is None:
            y += 34
            top = y - 30
        h = 30 + round(len(lines) * font * 1.3)
        refusing = shape == "ask"
        look = "ask" if refusing else "done" if lines == ["done"] else "box"
        parts.append(box(x, y, main, h, lines, look, font))
        end = y + h
        if key in exits:
            b, word = exits[key]
            lines_b = nodes[b][0]
            hb = 30 + round(len(lines_b) * font * 1.3)
            exit_look = "refused" if refusing else "box"
            if kind == "wide":
                yb, xb = y + (h - hb) / 2, x + main + label_room
                back.append(f'<path class="mf-flow-exit" d="M{x + main:.1f},{y + h / 2:.1f} H{xb - 11:.1f}"/>')
                parts.append(f'<path class="mf-seq-tip" d="M{xb - 2:.1f},{y + h / 2:.1f} l-10,-5 v10 z"/>')
                middle = x + main + (label_room - 10) / 2
                parts.append(
                    f'<text class="mf-flow-word" x="{middle:.1f}" y="{y + h / 2 - 7:.1f}" font-size="{font - 1}" text-anchor="middle">{escape(word)}</text>'
                )
                end = max(end, yb + hb)
            else:
                xb, yb = x + 58, end + 30
                back.append(f'<path class="mf-flow-exit" d="M{xb + 26:.1f},{end:.1f} V{yb - 11:.1f}"/>')
                parts.append(f'<path class="mf-seq-tip" d="M{xb + 26:.1f},{yb - 2:.1f} l-5,-10 h10 z"/>')
                parts.append(f'<text class="mf-flow-word" x="{xb + 38:.1f}" y="{yb - 10:.1f}" font-size="{font - 1}">{escape(word)}</text>')
                end = yb + hb
            parts.append(box(xb, yb, side, hb, lines_b, exit_look, font))
        if group and key in group[1]:
            bottom = end + 18
        if key in down:
            following, word = down[key]
            gap = 46
            if group and key in group[1] and following not in group[1]:
                gap += 24
            entering = group and following in group[1] and key not in group[1]
            to = end + gap + (34 if entering else 0)
            back.append(f'<path class="mf-seq-arrow" d="M{cx:.1f},{y + h} V{to - 11:.1f}"/>')
            parts.append(f'<path class="mf-seq-tip" d="M{cx:.1f},{to - 2:.1f} l-5,-10 h10 z"/>')
            begin = f'dur="2.4s" begin="{i * 0.4:.1f}s" repeatCount="indefinite"'
            parts.append(f'<circle class="mf-seq-dot" cx="0" cy="0" r="4"><animateMotion path="M{cx:.1f},{y + h} V{to - 11:.1f}" {begin}/></circle>')
            below = end + (26 if not (group and key in group[1] and following not in group[1]) else 46)
            parts.append(f'<text class="mf-flow-word" x="{cx + 14:.1f}" y="{below:.1f}" font-size="{font - 1}">{escape(word)}</text>')
            y = end + gap
        else:
            y = end
    if group:
        frame = f'<rect class="mf-flow-group" x="2" y="{top:.1f}" width="{total - 4:.1f}" height="{bottom - top:.1f}" rx="18"/>'
        back.insert(0, frame)
        parts.append(f'<text class="mf-flow-title" x="{total - 16:.1f}" y="{top + 19:.1f}" font-size="{font - 2}" text-anchor="end">{escape(group[0])}</text>')
        y = max(y, bottom)
    words = ". ".join(f"{' '.join(nodes[a][0])}, {w or 'then'}: {' '.join(nodes[b][0])}" for a, b, w in edges)
    return (
        f'<svg class="mf-seq-{kind}" viewBox="0 0 {total:.0f} {y + 2:.0f}" role="img" aria-label="{escape(words)}" style="max-width:{total:.0f}px">'
        f"{''.join(back)}{''.join(parts)}</svg>"
    )


def flow(match):
    parsed = parse_flow(match[1])
    return f'<figure class="mf-seq mf-flow">{draw_flow(*parsed, 14, "wide")}{draw_flow(*parsed, 13, "narrow")}</figure>'


def on_page_markdown(markdown, **_):
    return FLOW.sub(flow, FENCE.sub(figure, markdown))
