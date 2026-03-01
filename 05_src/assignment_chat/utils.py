import re
from typing import List

# Guardrail: forbidden topics
FORBIDDEN_TOPICS = [
    "cats",
    "dogs",
    "horoscope",
    "zodiac",
    "taylor swift",
]


def contains_forbidden_topic(text: str) -> List[str]:
    """Return a list of forbidden topic keywords found in `text` (case-insensitive)."""
    found = []
    t = text.lower()
    for kw in FORBIDDEN_TOPICS:
        if kw in t:
            found.append(kw)
    return found


def truncate_memory(messages: List[str], max_chars: int = 4000) -> List[str]:
    """Simple memory truncation: keep most recent messages until under limit."""
    out = []
    total = 0
    for m in reversed(messages):
        if total + len(m) > max_chars:
            break
        out.append(m)
        total += len(m)
    return list(reversed(out))

