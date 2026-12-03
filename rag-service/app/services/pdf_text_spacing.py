"""Recover omitted PDF word spaces from glyph positions, without guessing words."""
import re
import unicodedata

_MATH_FONT = re.compile(r"math|symbol|stix|cmsy|cmr", re.IGNORECASE)


def _latin(value: str) -> bool:
    return bool(value) and value.isalpha() and "LATIN" in unicodedata.name(value, "")


def spaced_line(spans: list[dict], direction=(1, 0)) -> str:
    """Insert only geometrically missing spaces between baseline Latin letters.

    Existing whitespace, glyphs, math fonts, superscripts and rotated text are kept.
    A 0.18-em gap is below a typical word space, but above normal letter kerning.
    """
    output: list[str] = []
    previous = None
    for span in spans:
        for char in span.get("chars", []):
            value = char["c"]
            if previous is not None and direction[0] > .99 and abs(direction[1]) < .01:
                prior, prior_span = previous
                size = max(float(span.get("size", 0)), float(prior_span.get("size", 0)))
                gap = char["bbox"][0] - prior["bbox"][2]
                same_baseline = abs(char["origin"][1] - prior["origin"][1]) <= size * .15
                math = _MATH_FONT.search(span.get("font", "")) or _MATH_FONT.search(prior_span.get("font", ""))
                if size > 0 and _latin(prior["c"]) and _latin(value) and same_baseline and not math and gap >= size * .18:
                    output.append(" ")
            output.append(value)
            previous = (char, span)
    return "".join(output)


def readable_page_text(page) -> str:
    lines = []
    for block in page.get_text("rawdict", sort=True).get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            text = spaced_line(line.get("spans", []), line.get("dir", (1, 0))).strip()
            if text:
                lines.append(text)
    return "\n".join(lines)


def repair_page_text(page, original_text: str) -> str:
    """Add geometry-supported spaces while retaining the original reading order.

    Math blocks can be ordered differently by PDF text/dict extraction. Match
    unique line glyph sequences, leaving ambiguous lines untouched.
    """
    positions = [i for i, c in enumerate(original_text) if not c.isspace()]
    compact = ''.join(original_text[i] for i in positions)
    insertions = set()
    for block in page.get_text('rawdict', sort=True).get('blocks', []):
        if block.get('type') != 0:
            continue
        for line in block.get('lines', []):
            readable = spaced_line(line.get('spans', []), line.get('dir', (1, 0)))
            key = ''.join(readable.split())
            if not key:
                continue
            start = compact.find(key)
            if start < 0:
                continue
            if compact.find(key, start + 1) >= 0:
                exact_lines = []
                candidate = start
                while candidate >= 0:
                    a = original_text.rfind('\n', 0, positions[candidate]) + 1
                    b = original_text.find('\n', positions[candidate + len(key) - 1])
                    if b < 0:
                        b = len(original_text)
                    if ''.join(original_text[a:b].split()) == key:
                        exact_lines.append(candidate)
                    candidate = compact.find(key, candidate + 1)
                if len(exact_lines) != 1:
                    continue
                start = exact_lines[0]
            offset = 0
            for char in readable:
                if char.isspace():
                    if 0 < offset < len(key):
                        before, after = positions[start + offset - 1], positions[start + offset]
                        if after == before + 1:
                            insertions.add(after)
                else:
                    offset += 1
    return ''.join((' ' if i in insertions else '') + c for i, c in enumerate(original_text))
