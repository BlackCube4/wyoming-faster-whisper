"""Write "ß" where a model wrote "ss" in German.

Some models (the German fine-tunes of Parakeet in particular) write every "ß"
as "ss": "Schliesse", "weisses Licht". Swiss German spells it that way, but
Home Assistant does not treat the two as the same, so a sentence written with
"ß" never matches. This puts "ß" back where a German dictionary (or the prompt)
knows only the "ß" spelling. A word that is right with "ss" ("dass", "Masse")
is left alone, and so is one that could be either ("Masse" and "Maße").
"""

import itertools
import logging
import re
from pathlib import Path
from typing import List, Optional, Set, Union

_LOGGER = logging.getLogger(__name__)

# Hunspell dictionaries, as Debian's hunspell-de-de and most distributions
# install them. de_CH is left out on purpose: it has no "ß".
DICTIONARY_DIRS = ("/usr/share/hunspell", "/usr/share/myspell/dicts")
DICTIONARY_NAMES = ("de_DE", "de_AT", "de_DE_frami", "de_AT_frami")

# Countries that write German without "ß".
_NO_ESZETT_REGIONS = {"ch", "li"}

_WORD = re.compile(r"\w+")

# Words with more "ss" than this are left alone rather than trying every mix.
_MAX_SS = 3


def writes_eszett(language: Optional[str]) -> bool:
    """Report whether ``language`` is German that is written with "ß"."""
    parts = (language or "").replace("_", "-").lower().split("-")
    if parts[0] != "de":
        return False

    return not (len(parts) > 1 and parts[1] in _NO_ESZETT_REGIONS)


def find_dictionary() -> Optional[Path]:
    """Return the path (without .dic/.aff) of an installed German dictionary."""
    for directory, name in itertools.product(DICTIONARY_DIRS, DICTIONARY_NAMES):
        path = Path(directory) / name
        if path.with_suffix(".dic").is_file() and path.with_suffix(".aff").is_file():
            return path

    return None


class EszettRestorer:
    """Turns "ss" back into "ß" in German transcripts."""

    def __init__(self, dictionary: Union[str, Path, None] = None) -> None:
        """Load a Hunspell dictionary (``dictionary`` or one found on the system).

        Without one, only the words of the prompt are used.
        """
        self._dictionary = None

        path = Path(dictionary) if dictionary else find_dictionary()
        if path is None:
            _LOGGER.warning(
                "No German Hunspell dictionary found in %s; restoring ß only for "
                "words of the prompt (install hunspell-de-de)",
                ", ".join(DICTIONARY_DIRS),
            )
            return

        try:
            # pylint: disable-next=import-outside-toplevel
            from spylls.hunspell import Dictionary
        except ImportError:
            _LOGGER.warning(
                "Restoring ß with a dictionary needs spylls (pip install spylls); "
                "using only words of the prompt"
            )
            return

        self._dictionary = Dictionary.from_files(str(path))
        _LOGGER.debug("Loaded German dictionary for ß from %s", path)

    def restore(self, text: str, prompt: Optional[str] = None) -> str:
        """Return ``text`` with "ß" where only the "ß" spelling is a word.

        Words of ``prompt`` count as words too, so names from the prompt and
        Home Assistant ("Großes Bad") are restored even if no dictionary knows
        them, and a word the prompt spells with "ss" is kept that way.
        """
        if (not text) or ("ss" not in text.lower()):
            return text

        prompt_words = {w.lower() for w in _WORD.findall(prompt or "")}

        def fix(match: "re.Match[str]") -> str:
            word = match.group(0)
            if ("ss" not in word.lower()) or word.isupper():
                # "SS" would need a capital ß, which nobody expects.
                return word

            if self._is_word(word, prompt_words):
                return word

            candidates = {
                c for c in _eszett_spellings(word) if self._is_word(c, prompt_words)
            }
            if len(candidates) == 1:
                return candidates.pop()

            return word

        return _WORD.sub(fix, text)

    def _is_word(self, word: str, prompt_words: Set[str]) -> bool:
        if word.lower() in prompt_words:
            return True

        return (self._dictionary is not None) and bool(self._dictionary.lookup(word))


def _eszett_spellings(word: str) -> List[str]:
    """Every way of writing some of the "ss" in ``word`` as "ß"."""
    starts = [m.start() for m in re.finditer("ss", word, re.IGNORECASE)]
    if len(starts) > _MAX_SS:
        return []

    spellings = []
    for count in range(1, len(starts) + 1):
        for chosen in itertools.combinations(starts, count):
            chars = list(word)
            # Right to left, so earlier positions stay valid.
            for start in reversed(chosen):
                chars[start : start + 2] = ["ß"]
            spellings.append("".join(chars))

    return spellings
