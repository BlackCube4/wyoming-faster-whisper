"""Tests for --numbers-to-digits."""

import pytest

from wyoming_faster_whisper.digits import numbers_to_digits

pytest.importorskip("text_to_num")


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        (
            "Stelle die Heizung auf sechsundzwanzig Grad ein",
            "de",
            "Stelle die Heizung auf 26 Grad ein",
        ),
        ("Weck mich um sieben Uhr dreißig", "de-DE", "Weck mich um 7 Uhr 30"),
        ("Mach ein Licht an", "de", "Mach ein Licht an"),
        ("Set the volume to fifteen percent", "en", "Set the volume to 15 percent"),
        ("Turn on a light", "en", "Turn on a light"),
    ],
)
def test_numbers_to_digits(text: str, language: str, expected: str) -> None:
    assert numbers_to_digits(text, language) == expected


def test_unknown_or_missing_language_is_unchanged() -> None:
    assert numbers_to_digits("zestien graden", "xx") == "zestien graden"
    assert numbers_to_digits("twenty six", None) == "twenty six"


def test_region_is_ignored() -> None:
    assert numbers_to_digits("fünf Grad", "de_AT") == "5 Grad"
