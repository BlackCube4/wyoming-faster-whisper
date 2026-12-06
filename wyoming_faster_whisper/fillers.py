"""Drop hesitation sounds from the start of a transcript."""

import re
from typing import Dict, Optional

from .const import base_language

# Sounds that are not words in any language this server is likely to see.
_COMMON = r"uh+m*|äh+m*|öh+m*|ehm+|ah+|oh+|hm+|mh+"

# More per language. Not for every language: "um" and "er" are German words a
# command can start with ("Um sieben Uhr ...", "Er soll ...").
_EXTRA: Dict[str, str] = {"en": r"um+|er+m*"}

_PUNCTUATION = r"[\s,.!?…-]*"


def _pattern(sounds: str) -> "re.Pattern[str]":
    return re.compile(
        rf"^\s*(?:(?:{sounds})\b{_PUNCTUATION})+", re.IGNORECASE | re.UNICODE
    )


_DEFAULT = _pattern(_COMMON)
_BY_LANGUAGE = {lang: _pattern(f"{extra}|{_COMMON}") for lang, extra in _EXTRA.items()}


def strip_leading_fillers(text: str, language: Optional[str] = None) -> str:
    """Remove "Uh", "Äh", "Hm" and the like from the start of ``text``.

    Some models (Parakeet) write the hesitation before a command, and a single
    "Uh," in front is enough for Home Assistant's sentence matching to fail.
    The first remaining letter is capitalized. A transcript that is nothing but
    filler is returned unchanged.
    """
    lang = base_language(language or "")
    stripped = _BY_LANGUAGE.get(lang, _DEFAULT).sub("", text, count=1)
    if (not stripped) or (stripped == text):
        return text

    return stripped[0].upper() + stripped[1:]
