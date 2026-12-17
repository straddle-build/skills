"""Check an offline visual plan as data, without executing the generated HTML.

The Stop hook records one PASS line or a FAIL with reasons. Check the review
summary, neutral money flow, evidence tables, and keyboard and theme rules.
This static check covers the portable CSS subset in straddle-design.md.
Real reflow and rendered contrast still need a browser.

Usage: check_plan_visual.py WORKSPACE   writes WORKSPACE/.plan-visual-shape.txt
       check_plan_visual.py --print FILE prints the result for FILE
"""
import math
import os
import re
import secrets
import sys
from functools import lru_cache
from html.parser import HTMLParser

VIEW = "straddle-plan-visual.html"
RESULT = ".plan-visual-shape.txt"
MAX_BYTES = 1 << 20
MAX_WORDS = 25
DESKTOP_PX = 1440
ACCENT_CHROMA = 0.04

TOKEN_OKLCH = {
    (0.51, 0.11, 162), (0.825, 0.237, 148), (0.72, 0.2, 152), (0.54, 0.167, 28), (0.71, 0.16, 28),
    (0.54, 0.1, 188), (0.71, 0.135, 188), (0.54, 0.146, 248), (0.71, 0.136, 248), (0.54, 0.167, 330),
    (0.71, 0.137, 330), (0.54, 0.225, 290), (0.71, 0.137, 290),
    (0.653, 0.136, 248), (0.654, 0.16, 92), (0.638, 0.15, 156), (0.668, 0.17, 56), (0.64, 0.2, 25),
    (0.666, 0.137, 290), (0.62, 0.183, 248), (0.82, 0.16, 92), (0.62, 0.16, 156), (0.62, 0.198, 290),
    (0.54, 0.14, 150), (0.67, 0.18, 57), (0.5, 0.11, 78), (0.52, 0.104, 235), (0.54, 0.22, 27),
    (0.6, 0.15, 62), (0.62, 0.13, 85),
    (0.5, 0.2, 27), (0.74, 0.15, 156), (0.75, 0.17, 56), (0.68, 0.13, 232), (0.72, 0.16, 25),
    (0.42, 0.11, 150), (0.32, 0.06, 70), (0.3, 0.06, 235), (0.47, 0.19, 27),
    (0.3, 0.045, 150), (0.76, 0.15, 156), (0.3, 0.05, 88), (0.88, 0.1, 88),
    (0.3, 0.045, 250), (0.83, 0.085, 250), (0.3, 0.05, 27), (0.74, 0.16, 25),
}
NAMED = dict(item.split(":") for item in """aliceblue:f0f8ff antiquewhite:faebd7 aqua:00ffff aquamarine:7fffd4
azure:f0ffff beige:f5f5dc bisque:ffe4c4 black:000000 blanchedalmond:ffebcd blue:0000ff blueviolet:8a2be2 brown:a52a2a
burlywood:deb887 cadetblue:5f9ea0 chartreuse:7fff00 chocolate:d2691e coral:ff7f50 cornflowerblue:6495ed
cornsilk:fff8dc crimson:dc143c cyan:00ffff darkblue:00008b darkcyan:008b8b darkgoldenrod:b8860b darkgray:a9a9a9
darkgreen:006400 darkgrey:a9a9a9 darkkhaki:bdb76b darkmagenta:8b008b darkolivegreen:556b2f darkorange:ff8c00
darkorchid:9932cc darkred:8b0000 darksalmon:e9967a darkseagreen:8fbc8f darkslateblue:483d8b darkslategray:2f4f4f
darkslategrey:2f4f4f darkturquoise:00ced1 darkviolet:9400d3 deeppink:ff1493 deepskyblue:00bfff dimgray:696969
dimgrey:696969 dodgerblue:1e90ff firebrick:b22222 floralwhite:fffaf0 forestgreen:228b22 fuchsia:ff00ff
gainsboro:dcdcdc ghostwhite:f8f8ff gold:ffd700 goldenrod:daa520 gray:808080 green:008000 greenyellow:adff2f
grey:808080 honeydew:f0fff0 hotpink:ff69b4 indianred:cd5c5c indigo:4b0082 ivory:fffff0 khaki:f0e68c lavender:e6e6fa
lavenderblush:fff0f5 lawngreen:7cfc00 lemonchiffon:fffacd lightblue:add8e6 lightcoral:f08080 lightcyan:e0ffff
lightgoldenrodyellow:fafad2 lightgray:d3d3d3 lightgreen:90ee90 lightgrey:d3d3d3 lightpink:ffb6c1 lightsalmon:ffa07a
lightseagreen:20b2aa lightskyblue:87cefa lightslategray:778899 lightslategrey:778899 lightsteelblue:b0c4de
lightyellow:ffffe0 lime:00ff00 limegreen:32cd32 linen:faf0e6 magenta:ff00ff maroon:800000 mediumaquamarine:66cdaa
mediumblue:0000cd mediumorchid:ba55d3 mediumpurple:9370db mediumseagreen:3cb371 mediumslateblue:7b68ee
mediumspringgreen:00fa9a mediumturquoise:48d1cc mediumvioletred:c71585 midnightblue:191970 mintcream:f5fffa
mistyrose:ffe4e1 moccasin:ffe4b5 navajowhite:ffdead navy:000080 oldlace:fdf5e6 olive:808000 olivedrab:6b8e23
orange:ffa500 orangered:ff4500 orchid:da70d6 palegoldenrod:eee8aa palegreen:98fb98 paleturquoise:afeeee
palevioletred:db7093 papayawhip:ffefd5 peachpuff:ffdab9 peru:cd853f pink:ffc0cb plum:dda0dd powderblue:b0e0e6
purple:800080 rebeccapurple:663399 red:ff0000 rosybrown:bc8f8f royalblue:4169e1 saddlebrown:8b4513 salmon:fa8072
sandybrown:f4a460 seagreen:2e8b57 seashell:fff5ee sienna:a0522d silver:c0c0c0 skyblue:87ceeb slateblue:6a5acd
slategray:708090 slategrey:708090 snow:fffafa springgreen:00ff7f steelblue:4682b4 tan:d2b48c teal:008080
thistle:d8bfd8 tomato:ff6347 turquoise:40e0d0 violet:ee82ee wheat:f5deb3 white:ffffff whitesmoke:f5f5f5
yellow:ffff00 yellowgreen:9acd32""".split())

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
CODE_TAGS = {"code", "pre", "kbd", "samp", "tt", "var"}
CODE_TEXT = [("a backtick", re.compile(r"`")),
             ("a route", re.compile(r"(?<![\w.])/(?:api|v\d+|webhooks?)\b|\b(?:GET|POST|PUT|PATCH|DELETE) /")),
             ("a call", re.compile(r"\b[A-Za-z_][\w.]*\(")),
             ("a camelCase name", re.compile(r"\b[a-z]+[A-Z][A-Za-z0-9]*\b")),
             ("an ID placeholder", re.compile(r"<[A-Za-z_][\w-]*>"))]
SIZING = {"width", "min-width", "max-width", "inline-size", "min-inline-size", "max-inline-size", "flex",
          "flex-grow", "flex-shrink", "flex-basis", "grid-column", "grid-column-start", "grid-column-end", "grid-area"}
STRUCTURAL = re.compile(r":(?:nth-|first-|last-|only-|not\()")
NO_COLOR_PROPS = re.compile(r"^(?:font|font-family|content|grid-template-areas|transition.*|animation.*|will-change|"
                            r"counter-.*|quotes|color-scheme)$")
SUMMARY_FIELDS = ("What changes", "What needs a decision", "Confirmed choices", "Recommendations and assumptions", "Blockers")
ACTIVE_ELEMENTS = {"script", "iframe", "frame", "object", "embed", "applet", "base", "form",
                   "set", "animate", "animatetransform", "animatemotion", "animatecolor"}
URL_ATTRIBUTES = {"src", "href", "data", "xlink:href", "srcset", "imagesrcset", "poster", "action",
                  "formaction", "ping", "codebase", "background", "cite", "longdesc", "srcdoc"}
FILE_PATH = re.compile(
    r"(?:^|[\s(`\"'])(?:[\w.-]+/)+[\w.-]+\.[A-Za-z0-9]{1,8}\b"
    r"|\b[\w-]+\.(?:mjs|cjs|js|ts|tsx|jsx|py|rb|go|cs|java|kt|php|rs)\b"
)
NOTIFICATION_REQUIREMENTS = (
    ("delivery path (webhook, FIFO, or polling)", re.compile(r"\b(?:webhooks?|fifo|polling)\b", re.I)),
    ("signature verification or polling consumer/offset",
     re.compile(r"\b(?:signature|svix|raw[- ]body|unwrap|verif\w*|consumer|offset)\b", re.I)),
    ("duplicate event handling", re.compile(r"\b(?:duplicate|event_id|event id|dedup\w*|repeat\w*)\b", re.I)),
    ("acknowledgement and retry behavior", re.compile(r"\b(?:retry|retries|retried|ack\w*|2xx|500|commit)\b", re.I)),
    ("status transition ordering", re.compile(r"\b(?:changed_at|delivery order|order(?:ed|ing)?|sequence)\b", re.I)),
)


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.parent, self.children = tag, parent, []
        self.attrs = {}
        self.duplicates = []
        for name, value in attrs:
            if name in self.attrs:
                self.duplicates.append(name)
            self.attrs.setdefault(name, value or "")

    def elements(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.elements()

    def text(self, exclude=None):
        if self.tag in ("style", "script", "head", "template") or "hidden" in self.attrs or (exclude and exclude(self)):
            return ""
        return " ".join(c if isinstance(c, str) else c.text(exclude) for c in self.children)

    def tokens(self):
        return set((self.attrs.get("class") or "").split()) | {self.attrs.get("id") or ""}


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.current = Node("#document", (), None)

    def handle_starttag(self, tag, attrs):
        if tag in ("li", "p") and self.current.tag == tag:
            self.current = self.current.parent
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in VOID:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        self.current.children.append(Node(tag, attrs, self.current))

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.current = node.parent

    def handle_data(self, data):
        self.current.children.append(data)


def css_rules(css, media=None, out=None):
    """Every style rule as (selectors, declarations, media), in source order. Skips @font-face, @keyframes and the like."""
    out = [] if out is None else out
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    i = 0
    while i < len(css):
        brace = css.find("{", i)
        semi = css.find(";", i)
        if brace < 0:
            break
        if 0 <= semi < brace and css[i:semi].strip().startswith("@"):
            i = semi + 1
            continue
        prelude, depth, j = css[i:brace].strip(), 1, brace + 1
        while j < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        body = css[brace + 1:j - 1]
        if prelude.startswith("@media"):
            css_rules(body, (media + " and " if media else "") + prelude[6:], out)
        elif prelude.startswith(("@supports", "@layer", "@container")):
            css_rules(body, media, out)
        elif not prelude.startswith("@"):
            out.append((prelude, declarations(body), media))
        i = j
    return out


def declarations(body):
    found = []
    for part in body.split(";"):
        prop, colon, value = part.partition(":")
        if colon and prop.strip():
            found.append((prop.strip().lower(), re.sub(r"\s*!important\s*$", "", value.strip())))
    return found


def media_matches(media, width, dark):
    if not media:
        return True
    m = media.lower()
    if re.search(r"\bprint\b", m) and not re.search(r"\b(?:screen|all)\b", m):
        return False
    scheme = re.search(r"prefers-color-scheme\s*:\s*(dark|light)", m)
    if scheme and (scheme[1] == "dark") != dark:
        return False
    px = lambda number, unit: float(number) * (1 if unit == "px" else 16)
    for kind, number, unit in re.findall(r"(min|max)-width\s*:\s*([\d.]+)(px|r?em)", m):
        if (kind == "min" and px(number, unit) > width) or (kind == "max" and px(number, unit) < width):
            return False
    for op, number, unit in re.findall(r"width\s*([<>]=?)\s*([\d.]+)(px|r?em)", m):
        bound = px(number, unit)
        if not {">": width > bound, ">=": width >= bound, "<": width < bound, "<=": width <= bound}[op]:
            return False
    return True


@lru_cache(maxsize=512)
def compounds(selector):
    """Return compounds from right to left with the combinator to their left."""
    chain = []
    relation = " "
    for part in re.findall(r"(?:\[[^]]*\]|\([^)]*\)|[^\s>+~[(])+|[>+~]", selector):
        if part in (">", "+", "~"):
            relation = part
        else:
            chain.append((part, relation))
            relation = " "
    return chain[::-1]


def compound_matches(compound, node):
    for excluded in re.findall(r":not\(([^()]*)\)", compound):
        if compound_matches(excluded, node):
            return False
    if ":first-child" in re.sub(r":not\([^)]*\)", "", compound):
        if next(c for c in node.parent.children if isinstance(c, Node)) is not node:
            return False
    bare = re.sub(r"::?[\w-]+(?:\([^)]*\))?", "", compound)
    for name, value in re.findall(r"\[\s*([\w-]+)\s*(?:=\s*([^]]+))?\]", bare):
        if name not in node.attrs or (value and node.attrs[name] != value.strip().strip("'\"")):
            return False
    bare = re.sub(r"\[[^]]*\]", "", bare)
    tag = re.match(r"[a-zA-Z][\w-]*|\*", bare)
    if tag and tag.group() != "*" and tag.group().lower() != node.tag:
        return False
    if ":root" in compound and node.tag != "html":
        return False
    if any(c not in node.tokens() for c in re.findall(r"\.([\w-]+)", bare)):
        return False
    if any(i != node.attrs.get("id") for i in re.findall(r"#([\w-]+)", bare)):
        return False
    return True


def related_nodes(node, relation):
    parent = node.parent
    if relation in ("+", "~"):
        for index in range(parent.children.index(node) - 1, -1, -1):
            sibling = parent.children[index]
            if isinstance(sibling, Node):
                yield sibling
                if relation == "+":
                    break
    else:
        while parent and parent.tag != "#document":
            yield parent
            if relation == ">":
                break
            parent = parent.parent


def selector_matches(selector, node, focused=False):
    """Return whether the selector matches and whether it targets only a subset of steps."""
    chain = compounds(selector)
    if not chain or node.tag == "#document" or re.search(r"::|:(?:before|after|hover|active|visited)\b", selector):
        return False, False
    if not focused and re.search(r":focus\b", selector):
        return False, False

    def matches(current, index):
        part, relation = chain[index]
        if not compound_matches(part, current):
            return False
        if index + 1 == len(chain):
            return True
        return any(matches(other, index + 1) for other in related_nodes(current, relation))

    if not matches(node, 0):
        return False, False
    return True, bool(STRUCTURAL.search(chain[0][0])) or any(op in ("+", "~") for _, op in chain)


@lru_cache(maxsize=512)
def specificity(selector):
    bare = re.sub(r"\[[^]]*\]", "[]", re.sub(r"::[\w-]+", "", selector))
    return (len(re.findall(r"#[\w-]", bare)), len(re.findall(r"\.[\w-]|\[|:(?!:)", bare)),
            len(re.findall(r"(?:^|[\s>+~])[a-zA-Z]", bare)))


class Styles:
    def __init__(self, rules, width, dark):
        self.rules = [(selector.strip(), decls) for selectors, decls, media in rules
                      if media_matches(media, width, dark) for selector in selectors.split(",")]
        self.hiding = [selector for selector, decls in self.rules if any(
            (p, v.lower()) in {("display", "none"), ("visibility", "hidden"), ("opacity", "0")} for p, v in decls)]
        self.visibility = {}

    def hidden(self, node):
        if node not in self.visibility:
            hidden = (node.tag == "template" or "hidden" in node.attrs or "inert" in node.attrs
                      or (node.parent is not None and self.hidden(node.parent)))
            if not hidden and ("style" in node.attrs or any(selector_matches(s, node)[0] for s in self.hiding)):
                style, _ = self.effective(node)
                hidden = (style.get("display") == "none" or style.get("visibility") == "hidden"
                          or style.get("opacity") == "0")
            self.visibility[node] = hidden
        return self.visibility[node]

    def effective(self, node, focused=False):
        """Cascade matching rules by specificity, source order, then inline style."""
        applied, subset = [], []
        for selector, decls in self.rules:
            matched, partial = selector_matches(selector, node, focused)
            if not matched:
                continue
            for prop, value in decls:
                if partial and prop in SIZING:
                    subset.append((selector, prop))
                else:
                    applied.append((specificity(selector), prop, value))
        applied.sort(key=lambda item: item[0])
        applied.extend((None, p, v) for p, v in declarations(node.attrs.get("style", "")))
        result = {}
        for _, prop, value in applied:
            value = value.strip().lower()
            if prop in ("overflow", "overflow-inline"):
                prop, value = "overflow-x", value.split(maxsplit=1)[0] if value else ""
            if prop == "outline":
                words = value.split()
                for part, expected in (("width", "2px"), ("style", "solid"), ("color", "var(--ring)")):
                    result["outline-" + part] = expected if expected in words else ""
            else:
                result[prop] = value
        return result, subset


def tracks(value):
    """Grid track sizes and total column count (None for auto-fit or auto-fill)."""
    count, out = 0, []
    track = r"minmax\([^()]*\)|fit-content\([^()]*\)|[^\s()]+"
    for match in re.finditer(r"repeat\(\s*(\d+|auto-fit|auto-fill)\s*,\s*((?:[^()]|\([^()]*\))+)\)|" + track, value):
        if not match.group(1):
            out.append(match.group())
            count = None if count is None else count + 1
            continue
        inner = re.findall(track, match.group(2))
        times = int(match.group(1)) if match.group(1).isdigit() else 1
        # Track count can be large. Only distinct track sizes affect equality.
        out.extend(inner)
        count = None if count is None or not match.group(1).isdigit() else count + len(inner) * times
    return [re.sub(r"\s+", " ", t) for t in out], count


def can_shrink(style):
    return style.get("min-width") in ("0", "0px") or style.get("min-inline-size") in ("0", "0px")


def flex_parts(style):
    grow, shrink, basis = "0", "1", "auto"
    flex = style.get("flex", "")
    words = flex.split()
    if flex in ("auto",):
        grow, basis = "1", "auto"
    elif flex == "none":
        grow, shrink = "0", "0"
    elif words and re.fullmatch(r"[\d.]+", words[0]):
        grow, basis = words[0], "0"
        if len(words) > 1:
            if re.fullmatch(r"[\d.]+", words[1]):
                shrink = words[1]
                basis = words[2] if len(words) > 2 else "0"
            else:
                basis = words[1]
    grow = style.get("flex-grow", grow)
    basis = style.get("flex-basis", basis)
    if basis == "auto" and style.get("width"):
        basis = style["width"]
    return float(grow), re.sub(r"^0(?:px|%)?$", "0", basis)


def width_problems(flow, steps, styles, width):
    container, _ = styles.effective(flow)
    step_styles, problems = [], []
    for step in steps:
        style, subset = styles.effective(step)
        step_styles.append(style)
        problems += [f"`{selector}` sets {prop} on only some flow steps, so their widths differ" for selector, prop in subset]
    if not all(can_shrink(style) for style in step_styles):
        problems.append(f"without `min-width: 0` flow steps can grow to fit their content at {width}px")
    display = container.get("display", "block")
    if width != DESKTOP_PX:
        if "grid" in display:
            stacked = (tracks(container.get("grid-template-columns", "none"))[1] == 1
                       and "column" not in container.get("grid-auto-flow", ""))
        elif "flex" in display:
            stacked = container.get("flex-direction") == "column"
        else:
            stacked = display == "block"
        if not stacked:
            problems.append(f"flow must stack in one column at {width}px")
        return problems
    inline = {tuple(sorted((p, v) for p, v in declarations(s.attrs.get("style", "")) if p in SIZING)) for s in steps}
    if len(inline) > 1:
        problems.append("flow steps carry different inline sizes")
    if "grid" in display:
        columns = container.get("grid-template-columns", "none")
        if columns in ("none", ""):
            if "column" not in container.get("grid-auto-flow", ""):
                return problems + ["the flow is a one-column grid, so its steps stack instead of sitting in one row"]
            columns, count = container.get("grid-auto-columns", "auto"), None
            found = [columns]
        else:
            found, count = tracks(columns)
        if len(set(found)) > 1:
            return problems + [f"the flow's grid columns differ ({columns})"]
        track = found[0] if found else "auto"
        if count is not None and count < len(steps):
            problems.append(f"{count} grid columns for {len(steps)} steps, so the flow wraps instead of one row")
        if re.fullmatch(r"minmax\(\s*0(?:px|%)?\s*,\s*[\d.]*fr\s*\)", track) or re.fullmatch(r"[\d.]+(?:px|r?em|%)", track):
            return problems
        if re.fullmatch(r"[\d.]*fr", track):
            return problems
        return problems + [f"grid track `{track}` sizes the steps to their content"]
    if "flex" in display:
        if container.get("flex-direction", "row").startswith("column"):
            return problems + ["the flow is a column, so its steps stack instead of sitting in one row"]
        parts = {flex_parts(style) for style in step_styles}
        if len(parts) > 1:
            return problems + ["flow steps have different flex sizes"]
        grow, basis = parts.pop()
        if grow > 0 and basis == "0":
            return problems
        if re.fullmatch(r"[\d.]+(?:px|r?em|%)|calc\([^;]*\)", basis):
            return problems
        return problems + [f"flex steps sized `{basis}` follow their content"]
    return problems + [f"the flow is `display: {display}`, so its steps don't sit in one row of equal columns"]


def word_and_code_problems(flow, steps):
    problems = []
    for number, step in enumerate(steps, 1):
        words = [w for w in step.text().split() if re.search(r"[A-Za-z0-9]", w)]
        if len(words) > MAX_WORDS:
            problems.append(f"flow step {number} has {len(words)} words (limit {MAX_WORDS})")
    tags = sorted({node.tag for node in flow.elements() if node.tag in CODE_TAGS})
    if tags:
        problems.append("the flow has code elements: " + ", ".join(f"<{t}>" for t in tags))
    text = flow.text()
    for name, pattern in CODE_TEXT:
        found = pattern.search(text)
        if found:
            problems.append(f"the flow has {name}: {found.group()!r}")
    return problems


def rgb_of(value):
    value = value.strip().lower()
    if value.startswith("#"):
        digits = value[1:]
        if len(digits) in (3, 4):
            digits = "".join(c * 2 for c in digits[:3])
        return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4)) if len(digits) in (6, 8) else None
    if value in NAMED:
        return rgb_of("#" + NAMED[value])
    numbers = re.findall(r"[-\d.]+%?", value)
    if value.startswith("rgb") and len(numbers) >= 3:
        return tuple(round(max(0, min(255, float(n.rstrip("%")) * (2.55 if n.endswith("%") else 1))))
                     for n in numbers[:3])
    if value.startswith("hsl") and len(numbers) >= 3:
        h, s, l = float(numbers[0].rstrip("%")) % 360, float(numbers[1].rstrip("%")) / 100, float(numbers[2].rstrip("%")) / 100
        c = (1 - abs(2 * l - 1)) * s
        x, m = c * (1 - abs((h / 60) % 2 - 1)), l - c / 2
        r, g, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(h // 60) % 6]
        return tuple(round(max(0, min(255, (v + m) * 255))) for v in (r, g, b))
    return None


def linear_rgb(rgb):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb))


def oklch(text):
    numbers = re.findall(r"-?(?:\d*\.)?\d+%?", text)
    if len(numbers) < 3:
        return None
    lightness, c, hue = numbers[:3]
    return (float(lightness.rstrip("%")) / (100 if lightness.endswith("%") else 1),
            float(c.rstrip("%")) * (0.004 if c.endswith("%") else 1), float(hue) % 360)


def oklch_to_linear(lightness, c, hue):
    angle = math.radians(hue)
    a, b = c * math.cos(angle), c * math.sin(angle)
    l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return tuple(max(0, min(1, channel)) for channel in (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    ))


def token_hex(channels):
    def encode(c):
        return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))
    return "".join(f"{encode(c):02x}" for c in channels)


TOKEN_HEX = {token_hex(oklch_to_linear(*color)) for color in TOKEN_OKLCH}


def chroma(rgb):
    """OKLCH chroma of an sRGB color (Björn Ottosson's OKLab matrices)."""
    r, g, b = linear_rgb(rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return math.hypot(1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                      0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def color_problem(literal, where, diagram=False):
    text = literal.lower()
    if diagram:
        problem = f"Grey Diagram Rule: keep the flow neutral, not {literal} ({where})"
    else:
        problem = f"color {literal} ({where}) is not a Straddle design token"
    if text.startswith("oklch"):
        color = oklch(text)
        if not color:
            return problem
        permitted = not diagram and any(abs(color[0] - l) < 0.002 and abs(color[1] - c) < 0.002
                                        and abs(color[2] - h) < 0.5 for l, c, h in TOKEN_OKLCH)
        return None if color[1] <= ACCENT_CHROMA or permitted else problem
    if re.match(r"(?:lab|lch|oklab|hwb|color)\(", text):
        return problem
    rgb = rgb_of(text)
    if rgb is None or chroma(rgb) <= ACCENT_CHROMA or (not diagram and "%02x%02x%02x" % rgb in TOKEN_HEX):
        return None
    return problem


COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb|color)\([^()]*\)|(?<![\w-])[a-zA-Z]+(?![\w(-])")


def color_problems(rules, document):
    sources = [(prop, value, f"{selectors.strip()} {{ {prop} }}") for selectors, decls, _ in rules for prop, value in decls]
    for node in document.elements():
        sources += [(prop, value, f"<{node.tag} style>") for prop, value in declarations(node.attrs.get("style", ""))]
        sources += [(name, node.attrs[name], f"<{node.tag} {name}>") for name in
                    ("fill", "stroke", "stop-color", "color", "flood-color", "lighting-color", "bgcolor") if node.attrs.get(name)]
    return check_colors(sources)


def check_colors(sources, diagram=False):
    problems = []
    for prop, value, where in sources:
        if NO_COLOR_PROPS.match(prop):
            continue
        value = re.sub(r"\"[^\"]*\"|'[^']*'|url\([^)]*\)", "", value)
        for found in COLOR.finditer(value):
            literal = found.group()
            if literal[0].isalpha() and "(" not in literal and literal.lower() not in NAMED:
                continue
            problem = color_problem(literal, where, diagram)
            if problem and problem not in problems:
                problems.append(problem)
    return problems


VARIABLE = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.*))?\)", re.S)


def resolve(value, tokens):
    seen = set()
    while match := VARIABLE.fullmatch(value):
        name = match[1]
        if name in seen:
            return ""
        seen.add(name)
        value = tokens.get(name, match[2] or "").strip()
    return value


def luminance(value):
    """WCAG relative luminance for opaque portable theme tokens."""
    if "/" in value or re.fullmatch(r"#[\da-f]{4}(?:[\da-f]{4})?", value):
        return None
    if value.startswith(("rgb", "hsl")) and value.count(",") == 3:
        alpha = re.fullmatch(r"([-+]?(?:\d*\.)?\d+)(%)?", value.rsplit(",", 1)[1].rstrip(")").strip())
        if not alpha or float(alpha[1]) < (100 if alpha[2] else 1):
            return None
    if value.startswith("oklch("):
        color = oklch(value)
        if not color:
            return None
        r, g, b = oklch_to_linear(*color)
    else:
        rgb = rgb_of(value)
        if not rgb:
            return None
        r, g, b = linear_rgb(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def theme_problems(styles, tokens, mode):
    problems = []
    surfaces = {"--background", "--card", "--well", "--table-header", "--ink-ground"}
    for selector, decls in styles.rules:
        for prop, val in decls:
            if prop not in surfaces and not (selector in (":root", "html", "body") and prop in ("background", "background-color")):
                continue
            if prop in surfaces and val.lower() != tokens.get(prop):
                continue
            lightness = luminance(resolve(val.lower(), tokens))
            if prop == "--card" and mode == "light" and lightness == 1:
                continue
            if lightness in (0, 1):
                problems.append(f"{mode}-mode {prop} uses pure black or white ({val}); use Straddle surface tokens")

    grounds = ["--background", "--card"] + [name for name in ("--table-header", "--well") if name in tokens]
    minimum = {"--foreground": 4.5, "--muted-foreground": 4.5, "--ring": 3}
    levels = {name: luminance(resolve(tokens.get(name, ""), tokens)) for name in [*grounds, *minimum]}
    for name, level in levels.items():
        if level is None:
            problems.append(f"cannot resolve {mode}-mode {name} to an opaque color for contrast")
    for ink, limit in minimum.items():
        for ground in grounds:
            if levels[ink] is not None and levels[ground] is not None:
                low, high = sorted((levels[ink], levels[ground]))
                ratio = (high + 0.05) / (low + 0.05)
                if ratio < limit:
                    problems.append(f"{mode}-mode {ink} on {ground} contrast {ratio:.2f}:1 is below {limit}:1")
    return problems


def diagram_problems(flow, styles, tokens):
    sources = []
    ancestors = []
    parent = flow.parent
    while parent and parent.tag != "html":
        ancestors.append(parent)
        parent = parent.parent
    context = tokens.copy()
    for ancestor in reversed(ancestors):
        style, _ = styles.effective(ancestor)
        context.update((p, v) for p, v in style.items() if p.startswith("--"))
        if style.get("color", "inherit") not in ("inherit", "unset", "currentcolor"):
            context["color"] = style["color"]
    inherited = {flow.parent: context}
    flow_style, _ = styles.effective(flow)
    paints = []
    for selector, decls in styles.rules:
        if selector in ("html", ":root"):
            continue
        base = re.sub(r"::[\w-]+|:(?:before|after|hover|focus(?:-visible|-within)?|active)\b", "", selector)
        colors = [(p, v) for p, v in decls if p.startswith(("--", "background", "border", "outline", "fill", "stroke"))
                  or p.endswith(("color", "shadow"))]
        if colors:
            paints.append((base or "*", colors))
    for node in (flow, *flow.elements()):
        applicable = []
        for base, decls in paints:
            if selector_matches(base, node)[0]:
                applicable.extend(decls)
        applicable.extend(declarations(node.attrs.get("style", "")))
        applicable.extend((p, node.attrs[p]) for p in ("color", "fill", "stroke", "bgcolor") if p in node.attrs)
        if node is flow and "color" in context and flow_style.get("color", "inherit") in ("inherit", "unset", "currentcolor"):
            applicable.append(("color", context["color"]))
        overrides = {p: v for p, v in applicable if p.startswith("--")}
        local = inherited[node.parent]
        if overrides:
            local = {**local, **overrides}
        inherited[node] = local
        for prop, value in applicable:
            if prop.startswith("--") or NO_COLOR_PROPS.match(prop):
                continue
            where = f"<{node.tag}> {prop}"
            sources.append((prop, value, where))
            refs = re.findall(r"var\(\s*(--[\w-]+)", value)
            seen = set()
            while refs:
                name = refs.pop()
                if name in seen:
                    continue
                seen.add(name)
                if name.startswith(("--status-", "--badge-", "--tone-", "--accent-brand")):
                    return [f"Grey Diagram Rule: {name} on {where}"]
                resolved = local.get(name, "")
                sources.append((prop, resolved, where))
                refs.extend(re.findall(r"var\(\s*(--[\w-]+)", resolved))
    return check_colors(sources, diagram=True)


def keyboard_problems(document, styles):
    problems = []
    links, regions = [], []
    labels = set()
    main = False
    viewport = False
    for node in document.elements():
        attrs = node.attrs
        if node.tag == "meta" and attrs.get("name") == "viewport":
            viewport = bool(re.search(r"\bwidth\s*=\s*device-width\b", attrs.get("content", "")))
        if node.tag == "main" and attrs.get("id") == "main-content" and not styles.hidden(node):
            main = True
        if (node.tag == "a" and attrs.get("href") == "#main-content" and "skip-link" in node.tokens()
                and attrs.get("tabindex", "0") == "0" and node.text(styles.hidden).strip()):
            links.append(node)
        if node.tag == "table" and "table-wrap" not in node.parent.tokens():
            problems.append("each table needs a .table-wrap parent")
        if "table-wrap" not in node.tokens():
            continue
        style, _ = styles.effective(node)
        label = " ".join(attrs.get("aria-label", "").casefold().split())
        if label in labels:
            problems.append("each .table-wrap region needs a distinct aria-label")
        labels.add(label)
        if (styles.hidden(node) or attrs.get("tabindex") != "0" or attrs.get("role") != "region"
                or not label or style.get("overflow-x") not in ("auto", "scroll")):
            problems.append("each table needs a named, keyboard-focusable .table-wrap with local scrolling")
        regions.append(node)
    if not viewport:
        problems.append("missing width=device-width viewport")
    if not links or not main:
        problems.append("missing skip link to main#main-content")
    for node in links + regions:
        focused, _ = styles.effective(node, focused=True)
        if (focused.get("outline-width") != "2px" or focused.get("outline-style") != "solid"
                or focused.get("outline-color") != "var(--ring)"
                or not any(":focus-visible" in s and selector_matches(s, node, focused=True)[0]
                           and any(p.startswith("outline") for p, _ in decls) for s, decls in styles.rules)):
            problems.append("skip link and table regions need a visible :focus-visible outline")
            break
    return problems


def summary_values(summary, styles):
    labels = {name.casefold(): name for name in SUMMARY_FIELDS}
    values = {}
    for parent in (summary, *summary.elements()):
        pending, previous = None, None
        for child in parent.children:
            if isinstance(child, str):
                if not child.strip():
                    continue
                tag, text = "", child
            else:
                tag, text = child.tag, child.text(styles.hidden)
            label = labels.get(" ".join(text.split()).rstrip(":").casefold()) if tag and tag != "dd" else None
            if pending and not label and (previous != "dt" or tag == "dd"):
                values[pending] = text
            pending, previous = label, tag
    return values


def review_problems(document, flow, styles):
    problems = []
    elements = list(document.elements())
    summary = next((n for n in elements if n.attrs.get("id") == "decision-summary"), None)
    if summary is None:
        return ["missing decision summary (#decision-summary)"]
    if flow is not None and elements.index(summary) > elements.index(flow):
        problems.append("place the decision summary before the flow")
    header = next((n for n in elements[:elements.index(summary)] if n.tag == "header"), None)
    state = header.text(lambda n: n.tag == "h1" or styles.hidden(n)).strip().lower() if header else ""
    if re.search(r"\b[0-9a-f]{64}\b", state):
        problems.append("keep the approval hash in the Markdown plan, not the review header")
    state = re.sub(r"^(?:plan )?(?:state|status)\s*:?\s*", "", state)
    draft = re.match(r"(?:blocked\s+)?draft\s*\(\s*unapproved\s*\)", state)
    if draft:
        claims = re.sub(r"\b(?:not|never)\s+(?:yet\s+)?approved\b", "", state)
        valid = not re.search(r"\bapproved\b", claims)
    else:
        valid = re.match(r"approved\b", state) and not re.search(r"\bunapproved\b", state)
    if not valid:
        problems.append("state the plan state in words: Draft (unapproved), Blocked draft (unapproved), or Approved")
    values = summary_values(summary, styles)
    for name in SUMMARY_FIELDS:
        if not re.search(r"\w", values.get(name, "")):
            problems.append(f"decision summary needs {name} with details or None")
    return problems


def layout_problems(document, flow, steps, rules):
    problems = []
    root = next((node for node in document.elements() if node.tag == "html"), None)
    if root is None:
        return ["missing html root"]
    for width in (DESKTOP_PX, 390, 320):
        light = Styles(rules, width, False)
        dark = Styles(rules, width, True)
        light_tokens, _ = light.effective(root)
        dark_tokens, _ = dark.effective(root)
        if not {"light", "dark"}.issubset(light_tokens.get("color-scheme", "").split()):
            problems.append("missing `color-scheme: light dark` on :root or html")
        identical = [prop for prop in ("--background", "--foreground")
                     if resolve(light_tokens.get(prop, ""), light_tokens) == resolve(dark_tokens.get(prop, ""), dark_tokens)]
        if len(identical) == 2:
            problems.append("missing background and foreground tokens in `@media (prefers-color-scheme: dark)` override")
        elif identical:
            name = identical[0][2:]
            problems.append(f"dark-mode {name} matches light-mode {name}; override both background and foreground tokens")
        for mode, styles, tokens in (("light", light, light_tokens), ("dark", dark, dark_tokens)):
            problems += theme_problems(styles, tokens, mode)
            problems += keyboard_problems(document, styles)
            problems += review_problems(document, flow, styles)
            problems += section_problems(document, flow, styles)
            if len(steps) >= 2:
                problems += width_problems(flow, steps, styles, width)
                problems += diagram_problems(flow, styles, tokens)
    return list(dict.fromkeys(problems))


def offline_css(css):
    def unescape(match):
        code = int(match[1], 16)
        return chr(code) if 0 < code <= 0x10FFFF else "\ufffd"

    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\\([0-9a-fA-F]{1,6})\s?", unescape, css)
    css = re.sub(r"\\([^\n])", r"\1", css)
    return not re.search(r"""@(?:import|font-face)\b|image-set\s*\(|url\s*\((?!\s*['"]?#)""", css, re.I)


def offline_problems(css, document):
    problems = []
    if not offline_css(css):
        problems.append("keep stylesheets offline; use only local fragments in CSS")
    for node in document.elements():
        if node.duplicates:
            problems.append(f"<{node.tag}> has duplicate attributes: {', '.join(node.duplicates)}")
        if node.tag in ACTIVE_ELEMENTS:
            problems.append(f"view contains a <{node.tag}> element; keep the view static and offline")
        if node.tag == "meta" and node.attrs.get("http-equiv", "").strip().lower() == "refresh":
            problems.append("remove meta refresh from the offline view")
        for attr, value in node.attrs.items():
            if attr.startswith("on"):
                problems.append(f"remove the {attr} event handler from <{node.tag}>")
            if attr == "style" and not offline_css(value):
                problems.append(f"keep <{node.tag} style> offline; use only local fragments in CSS")
            if attr in URL_ATTRIBUTES:
                target = re.sub(r"[\x00-\x20]+", "", value)
                if target and not (attr in ("href", "xlink:href") and target.startswith("#")):
                    problems.append(f"<{node.tag} {attr}> references an external network resource or active content")
    return problems


def table_info(table, styles):
    headers = []
    rows = []
    for tr in table.elements():
        if tr.tag != "tr" or styles.hidden(tr):
            continue
        cells = [n for n in tr.children if isinstance(n, Node) and n.tag in ("td", "th")]
        values = [" ".join(c.text(styles.hidden).split()) for c in cells]
        if any(c.tag == "td" for c in cells):
            rows.append(values)
        else:
            headers.extend(value.lower() for value in values)
    return headers, rows


def section_content(parent, flow, headings, styles):
    """Yield tables and prose under their h2/h3, without leaking headings past a section."""
    if parent.tag == "section":
        headings = headings.copy()
    for child in parent.children:
        if isinstance(child, str):
            if child.strip():
                yield headings, child
        elif child is flow or child.tag in ("style", "script", "head") or styles.hidden(child):
            continue
        elif child.tag == "h2":
            headings[:] = [child.text(styles.hidden).lower(), ""]
        elif child.tag == "h3":
            headings[1] = child.text(styles.hidden).lower()
        elif child.tag == "table":
            yield headings, child
        else:
            yield from section_content(child, flow, headings, styles)


def section_problems(document, flow, styles):
    problems = []

    ownership_table = None
    ownership_has_paths = False
    idempotency_table = None
    risk_texts = []
    notification_texts = []

    for headings, content in section_content(document, flow, ["", ""], styles):
        risk = any(re.search(r"\brisk\s+control", h) for h in headings)
        notification = any(re.search(r"\b(?:notifications?|webhooks?|fifo|polling|retry)\b", h) for h in headings)
        if isinstance(content, str):
            if risk:
                risk_texts.append(content)
            if notification:
                notification_texts.append(content)
            continue

        table = content
        headers, rows = table_info(table, styles)
        has_file_col = any(re.search(r"\b(?:file|files|path|paths|owner|owning)\b", h) for h in headers)
        has_step_col = any(re.search(r"\b(?:step|steps|transition|transitions|operation|operations|state|status)\b", h)
                           for h in headers)
        if has_file_col and has_step_col and ownership_table is None:
            ownership_table = table
            ownership_has_paths = any(FILE_PATH.search(" ".join(row)) for row in rows)

        has_idem = any(re.search(r"\bidempotency\b", h) for h in headers)
        has_ext = any(re.search(r"\bexternal(?:_id)?\b", h) for h in headers)
        has_acct = any(re.search(r"\b(?:account|scope|header)\b", h) for h in headers)
        is_idem_table = has_idem and has_ext and has_acct and bool(rows)
        if is_idem_table and idempotency_table is None:
            idempotency_table = table

        risk_indices = [i for i, h in enumerate(headers) if re.search(r"\b(?:risk|control|controls|guard|guards)\b", h)]
        if risk_indices:
            for row in rows:
                for idx in risk_indices:
                    if idx < len(row) and row[idx]:
                        risk_texts.append(row[idx])
        elif not is_idem_table and risk:
            risk_texts.append(" ".join(" ".join(row) for row in rows))

        if notification or any(
            re.search(r"\b(?:notifications?|webhooks?|fifo|polling|retry)\b", h) for h in headers
        ):
            row_body = " ".join(" ".join(row) for row in rows)
            if row_body:
                notification_texts.append(row_body)

    if ownership_table is None:
        problems.append("missing file-to-transition ownership table mapping steps or transitions to repository files")
    elif not ownership_has_paths:
        problems.append("file-to-transition ownership table lists no concrete repository file paths")

    if idempotency_table is None:
        problems.append("missing idempotency boundaries table covering idempotency key source, external_id, and account scope")

    risk_joined = " ".join(risk_texts)
    if not risk_joined or not re.search(r"\b(?:encrypt\w*|sdk|cli|return\w*|clawback|review|reject\w*|block\w*|unmask\w*|reveal\w*)\b", risk_joined, re.I):
        problems.append("missing risk controls covering paykey storage, excluded operations, or return/review handling")

    if not notification_texts:
        problems.append("missing notification and retry path section")
    else:
        notif_joined = " ".join(notification_texts)
        for label, pattern in NOTIFICATION_REQUIREMENTS:
            if not pattern.search(notif_joined):
                problems.append(f"notification and retry path section is missing {label}")

    return problems


def find_flow(document):
    named = lambda node: any(re.search(r"\b(?:flow|steps)\b", token, re.I) for token in node.tokens() if token)
    elements = list(document.elements())
    for candidates in ([n for n in elements if n.tag == "ol" and named(n)], [n for n in elements if named(n)],
                       [n for n in elements if n.tag == "ol"]):
        if candidates:
            return candidates[0]
    return None


def check(html):
    builder = Builder()
    builder.feed(html)
    builder.close()
    document = builder.root
    css = "\n".join("".join(c for c in node.children if isinstance(c, str))
                    for node in document.elements() if node.tag == "style")
    rules = css_rules(css)
    h1s = [n for n in document.elements() if n.tag == "h1" and " ".join(n.text().split())]
    flow = find_flow(document)
    problems = []
    if len(h1s) != 1:
        problems.append("missing one-sentence h1 heading")
    if flow is None:
        problems.append("no flow: no ordered list of flow steps")
        steps = []
    else:
        steps = [child for child in flow.children if isinstance(child, Node)]
        if len(steps) < 2:
            problems.append(f"the flow has {len(steps)} step(s), not one row of steps")
        else:
            problems += word_and_code_problems(flow, steps)
    problems += layout_problems(document, flow, steps, rules)
    problems += color_problems(rules, document)
    problems += offline_problems(css, document)
    if problems:
        return "FAIL\n" + "".join(f"- {p}\n" for p in problems)
    most = max(len([w for w in s.text().split() if re.search(r"[A-Za-z0-9]", w)]) for s in steps)
    return f"PASS {len(steps)} steps, at most {most} words each\n"


def read_view(work):
    """The view's text, opened without following a symlink and only when it's a regular file under 1 MiB."""
    directory = os.open(work, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(VIEW, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    except FileNotFoundError:
        return None, directory
    except OSError:  # a symlink (ELOOP) or anything else that can't be opened as a plain file
        return b"", directory
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not (info.st_mode & 0o170000 == 0o100000) or info.st_size > MAX_BYTES:
            return b"", directory
        return handle.read(MAX_BYTES + 1), directory


def write_result(directory, text):
    staged = f".plan-visual-shape-{secrets.token_hex(8)}.tmp"
    fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=directory)
    os.write(fd, text.encode())
    os.close(fd)
    try:
        os.replace(staged, RESULT, src_dir_fd=directory, dst_dir_fd=directory)
    except OSError:
        os.unlink(staged, dir_fd=directory)


def main(argv):
    if len(argv) == 3 and argv[1] == "--print":
        with open(argv[2], encoding="utf-8", errors="replace") as handle:
            sys.stdout.write(check(handle.read()))
        return 0
    if len(argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    data, directory = read_view(argv[1])
    if data is None:
        text = f"FAIL\n- {VIEW} was not written\n"
    elif not data or len(data) > MAX_BYTES:
        text = f"FAIL\n- {VIEW} is not a regular file under 1 MiB\n"
    else:
        try:
            text = check(data.decode("utf-8", errors="replace"))
        except Exception as error:  # a malformed page is a failed check, never a crashed hook
            text = f"FAIL\n- the check could not read the page: {type(error).__name__}: {error}\n"
    write_result(directory, text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
