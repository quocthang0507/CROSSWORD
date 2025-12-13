from __future__ import annotations

import re
import unicodedata


_ASCII_WORD_RE = re.compile(r"^[A-Z]+$")


def normalize_plain_answer(text: str) -> str:
    """Normalize a plain (no-diacritics) answer for comparison."""
    return "".join((text or "").strip().upper().split())


def normalize_display_answer(text: str) -> str:
    """Normalize a display answer (may contain diacritics) for length checks."""
    # NFC helps keep Vietnamese letters as single code points when possible.
    return unicodedata.normalize("NFC", (text or "").strip().upper())


def normalize_display_pretty(text: str) -> str:
    """Normalize a display answer for UI: Vietnamese uppercase + single spaces."""
    normalized = normalize_display_answer(text)
    # Collapse any whitespace to single spaces.
    return " ".join(normalized.split())


def display_to_grid_text(text: str) -> str:
    """Convert display answer to a grid-friendly string by removing spaces."""
    pretty = normalize_display_pretty(text)
    return pretty.replace(" ", "")


def strip_diacritics(text: str) -> str:
    """Remove diacritics from a string (best-effort) to compare Vietnamese text."""
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFD", text)
    filtered = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", filtered)


def is_valid_plain_word(word: str) -> bool:
    """Return True if word is A-Z only (no spaces) after normalization."""
    normalized = normalize_plain_answer(word)
    return bool(_ASCII_WORD_RE.fullmatch(normalized))
