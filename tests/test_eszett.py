"""Tests for --restore-eszett."""

import pytest

from wyoming_faster_whisper import eszett
from wyoming_faster_whisper.eszett import EszettRestorer, writes_eszett


@pytest.fixture(name="prompt_only")
def fixture_prompt_only(monkeypatch) -> EszettRestorer:
    """A restorer that knows only the words of the prompt."""
    monkeypatch.setattr(eszett, "find_dictionary", lambda: None)
    return EszettRestorer()


@pytest.fixture(name="dictionary", scope="module")
def fixture_dictionary() -> EszettRestorer:
    """A restorer with the system's German dictionary."""
    pytest.importorskip("spylls")
    if eszett.find_dictionary() is None:
        pytest.skip("no German Hunspell dictionary installed")

    return EszettRestorer()


def test_german_with_eszett() -> None:
    assert writes_eszett("de")
    assert writes_eszett("de-DE")
    assert writes_eszett("de_AT")
    assert not writes_eszett("de-CH")
    assert not writes_eszett("en")
    assert not writes_eszett(None)


def test_prompt_words_are_restored(prompt_only) -> None:
    prompt = "Weißes Licht, Schließe alle Rollos, Großes Bad"
    assert prompt_only.restore("Weisses Licht", prompt) == "Weißes Licht"
    assert (
        prompt_only.restore("Schliesse alle Rollos", prompt) == "Schließe alle Rollos"
    )
    assert prompt_only.restore("Licht im grossen Bad", prompt) == "Licht im grossen Bad"
    assert prompt_only.restore("Licht im Grosses Bad", prompt) == "Licht im Großes Bad"


def test_without_dictionary_or_prompt_nothing_changes(prompt_only) -> None:
    assert prompt_only.restore("Weisses Licht") == "Weisses Licht"


def test_a_prompt_word_with_ss_is_kept(prompt_only) -> None:
    # Swiss spelling in the prompt wins.
    assert prompt_only.restore("Weisses Licht", "Weisses Licht") == "Weisses Licht"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Weisses Licht", "Weißes Licht"),
        ("Mach das weisse Licht an", "Mach das weiße Licht an"),
        ("Schliesse alle Rollos", "Schließe alle Rollos"),
        ("Wie ist die Aussentemperatur", "Wie ist die Außentemperatur"),
        ("Fussbodenheizung im Bad an", "Fußbodenheizung im Bad an"),
        ("Wie heisst das", "Wie heißt das"),
        # Right with "ss".
        (
            "Ich weiß, dass das Wasser im Schloss nass ist",
            "Ich weiß, dass das Wasser im Schloss nass ist",
        ),
        # Both are words: no way to tell which was meant.
        ("Die Masse", "Die Masse"),
        # All caps would need a capital ß.
        ("STRASSE", "STRASSE"),
    ],
)
def test_dictionary(dictionary, text: str, expected: str) -> None:
    assert dictionary.restore(text) == expected
