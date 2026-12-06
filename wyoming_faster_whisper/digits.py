"""Write number words in a transcript as digits."""

import logging
from typing import Optional

from .const import base_language

_LOGGER = logging.getLogger(__name__)

# Languages text2num can convert.
_LANGUAGES = {"de", "en", "es", "fr", "it", "nl", "pt"}


def numbers_to_digits(text: str, language: Optional[str]) -> str:
    """Write number words as digits ("auf sechsundzwanzig Grad" -> "auf 26 Grad").

    Whisper writes numbers as digits, Parakeet and others often spell them out,
    which custom sentences and sentence triggers that expect digits do not
    match. Articles ("ein Licht", "a light") and ordinals stay words. Text in a
    language text2num does not cover is returned unchanged.
    """
    lang = base_language(language or "")
    if (not text) or (lang not in _LANGUAGES):
        return text

    try:
        # pylint: disable-next=import-outside-toplevel
        from text_to_num import alpha2digit
    except ImportError:
        _LOGGER.warning(
            "--numbers-to-digits needs text2num (pip install text2num); "
            "leaving numbers as words"
        )
        return text

    return alpha2digit(text, lang)
