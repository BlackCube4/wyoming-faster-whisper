"""Tests for --strip-fillers."""

import pytest

from wyoming_faster_whisper.fillers import strip_leading_fillers


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        ("Uh, weißes Licht.", "de", "Weißes Licht."),
        ("Ähm, äh, schließe alle Rollos", "de", "Schließe alle Rollos"),
        ("Oh mach das Licht an", "de", "Mach das Licht an"),
        ("Hmm. Turn on the kitchen light", "en", "Turn on the kitchen light"),
        ("Um, turn off the fan", "en", "Turn off the fan"),
        ("Erm what time is it", "en-US", "What time is it"),
    ],
)
def test_fillers_are_removed(text: str, language: str, expected: str) -> None:
    assert strip_leading_fillers(text, language) == expected


@pytest.mark.parametrize(
    ("text", "language"),
    [
        # German words, not fillers.
        ("Um sieben Uhr wecken", "de"),
        ("Er soll das Licht anmachen", "de"),
        # Words that only start like a filler.
        ("Ohne Licht", "de"),
        ("Ahorn", "de"),
        ("Humidity in the bedroom", "en"),
        # Nothing but filler: better to pass it on than to send nothing.
        ("Hm.", "en"),
        ("", "en"),
    ],
)
def test_other_text_is_unchanged(text: str, language: str) -> None:
    assert strip_leading_fillers(text, language) == text


def test_um_is_kept_without_a_language() -> None:
    assert strip_leading_fillers("Um sieben Uhr", None) == "Um sieben Uhr"
