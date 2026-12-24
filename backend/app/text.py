"""Tokenising, keyword filtering and a small fixed spelling-alias map.

Everything here is plain text processing on the local machine. There is no
model, no API call and no synonym database: matching is literal words after
lowercasing, plus the short alias list below.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List

# Words that carry no skill signal on their own. Kept deliberately plain.
STOP_WORDS = frozenset(
    """
    a an the and or but if then than that this these those of in on at to for
    with without from by as is are was were be been being it its their our your
    you we they he she i me my us do does did not no nor have has had will would
    should could can may might must about into over under across per via using
    use used work working works experience experienced skills skill ability role
    job candidate candidates required require requires requirement requirements
    preferred responsibilities responsible including include includes etc also
    other others more most such very well strong good excellent great plus bonus
    years year month months day days team teams company companies position
    positions apply application applicants opportunity opportunities looking
    join joining help helping support supporting new best high level knowledge
    understanding familiar familiarity hands hand based within while where when
    who whom which what how why all any both each few many some own same so only
    own up down out off again further once here there why how's
    build builds building built develop develops developed developing write writes
    writing written maintain maintains maintaining hire hires hiring hired expect
    expects expected need needs needed daily handle handles handling practice
    practices developer developers engineer engineers intern interns internship
    month months week weeks closely comfortable similar ship internal
    """.split()
)

# Fixed, unambiguous spelling variants only. This is not semantic matching:
# "java" and "javascript" stay different terms.
TOKEN_ALIASES: Dict[str, str] = {
    "nodejs": "node.js",
    "reactjs": "react.js",
    "vuejs": "vue.js",
    "nextjs": "next.js",
    "expressjs": "express.js",
    "nestjs": "nest.js",
    "csharp": "c#",
    "dotnet": "net",
    "postgres": "postgresql",
    "k8s": "kubernetes",
    "golang": "go",
    "py": "python",
    "js": "javascript",
    "ts": "typescript",
}

# Characters that may legitimately appear inside a technical term, so "c++",
# "node.js" and "ci/cd" stay one token.
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#./]*")
_TRAILING = "./"


def normalize_token(raw: str) -> str:
    """Lowercase, trim edge punctuation and apply the alias map."""
    token = raw.strip().lower().strip(_TRAILING)
    while token and token[-1] in _TRAILING and len(token) > 1:
        token = token[:-1]
    return TOKEN_ALIASES.get(token, token)


def tokenize(text: str) -> List[str]:
    """Split text into normalised tokens, keeping technical punctuation."""
    if not text:
        return []
    return [normalize_token(m) for m in TOKEN_RE.findall(text.lower())]


def is_keyword(token: str) -> bool:
    """True when a token is worth counting as a skill keyword."""
    if len(token) < 2 or token in STOP_WORDS:
        return False
    # Numbers and version-like fragments ("3.5", "2025") carry no skill signal.
    if not any(ch.isalpha() for ch in token):
        return False
    return True


def keyword_weights(text: str) -> Counter:
    """Frequency of each keyword in a job description.

    Repetition is a crude stand-in for importance, not evidence that a skill
    is essential, so callers must present it that way.
    """
    return Counter(t for t in tokenize(text) if is_keyword(t))


def keyword_set(text: str) -> set:
    return {t for t in tokenize(text) if is_keyword(t)}


def adjacent_pairs(tokens: List[str]) -> List[str]:
    """Adjacent two-word combinations, e.g. "machine learning"."""
    pairs = []
    for first, second in zip(tokens, tokens[1:]):
        if is_keyword(first) and is_keyword(second):
            pairs.append(f"{first} {second}")
    return pairs
