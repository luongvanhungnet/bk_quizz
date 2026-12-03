"""Conservative text-only gate, not a semantic relevance or truth verifier."""
import re


def has_quiz_content(text: str, heading: str | None = None) -> bool:
    lines = []
    seen = set()
    for line in text.splitlines():
        value = re.sub(r"\s+", " ", line).strip(" \t•◼-|")
        if (not value or value == heading or not re.search(r"[^\W\d_]", value)
                or re.fullmatch(r"(?:https?://|www\.).*", value)):
            continue
        if value.casefold() not in seen:
            seen.add(value.casefold())
            lines.append(value)
    content = " ".join(lines)
    # A real short sentence can be useful; short headings and image labels cannot.
    return len(content) >= 100 or (
        len(re.findall(r"\w+", content)) >= 8 and bool(re.search(r"[.!?;:]", content))
    )
