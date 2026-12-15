from __future__ import annotations

import re
import unicodedata


_ASCII_WORD_RE = re.compile(r"^[A-Z]+$")


def _is_allowed_clue_char(ch: str) -> bool:
    """Return True if character is allowed in clue text.

    Allowed:
    - Letters (including Vietnamese diacritics), numbers
    - Whitespace
    - A small set of common punctuation used in Vietnamese clues
    """
    if not ch:
        return False

    if ch.isspace():
        return True

    cat = unicodedata.category(ch)
    if cat.startswith("L") or cat.startswith("N"):
        return True

    # Common punctuation used in clues.
    if ch in ".,:;?!()[]{}\"'/-+%&=°“”‘’«»":
        return True
    if ch in "–—…":
        return True

    return False


def _is_allowed_display_answer_char(ch: str) -> bool:
    """Return True if character is allowed in answer_display.

    answer_display is meant for showing Vietnamese words/phrases.
    Allowed: letters + whitespace.
    """
    if not ch:
        return False
    if ch.isspace():
        return True
    cat = unicodedata.category(ch)
    return cat.startswith("L")


def has_disallowed_chars_in_clue(text: str) -> bool:
    """Return True if clue contains disallowed/special characters."""
    raw = text or ""
    return any(not _is_allowed_clue_char(ch) for ch in raw)


def has_disallowed_chars_in_display_answer(text: str) -> bool:
    """Return True if answer_display contains disallowed/special characters."""
    raw = text or ""
    return any(not _is_allowed_display_answer_char(ch) for ch in raw)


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
    replaced = text.replace("Đ", "D").replace("đ", "d")
    decomposed = unicodedata.normalize("NFD", replaced)
    filtered = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", filtered)


def display_to_plain_answer(text: str) -> str:
    """Convert Vietnamese display text into an uppercase A-Z plain answer."""
    stripped = strip_diacritics(text or "").upper()
    return "".join(ch for ch in stripped if "A" <= ch <= "Z")


def is_valid_plain_word(word: str) -> bool:
    """Return True if word is A-Z only (no spaces) after normalization."""
    normalized = normalize_plain_answer(word)
    return bool(_ASCII_WORD_RE.fullmatch(normalized))


_INVALID_FILENAME_CHARS_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def sanitize_filename(name: str, *, fallback: str = "puzzle_set") -> str:
    """Sanitize an arbitrary string into a safe single-component filename."""
    cleaned = _INVALID_FILENAME_CHARS_RE.sub("_", (name or "").strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    cleaned = cleaned.replace("..", "_")
    if not cleaned or cleaned in {".", ".."}:
        return fallback
    return cleaned[:100].rstrip(" .") or fallback
