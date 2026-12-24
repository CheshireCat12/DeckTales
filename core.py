"""
Logic shared by the Anki add-on and the daily job in daily/.

The daily job runs without desktop Anki, so this module must not import aqt.
"""

import html
import re


def remove_furigana(text: str) -> str:
    """
    Remove furigana readings in parentheses, e.g., '酷い(ひどい)' → '酷い'.

    Only parentheses holding kana are removed, half- or full-width, so that
    ordinary text in parentheses stays in the story.
    """
    return re.sub(r"[(（][぀-ヿー・\s]+[)）]", "", text)


def clean_pitch(word: str) -> str:
    """Remove the pitch accent symbols."""
    cleaned_word = re.sub(r"[ꜛꜜ]", "", word)

    return cleaned_word


def strip_field_html(value: str) -> str:
    """
    Return a field's text without HTML tags, entities or sound tags.

    anki.utils.strip_html is not used because it needs the desktop app's language
    setup, which the daily job doesn't have.
    """
    text = re.sub(r"<!--.*?-->", "", value, flags=re.DOTALL)
    text = re.sub(r"<(style|script)\b.*?</\1\s*>", "", text, flags=re.DOTALL | re.IGNORECASE)
    # Line breaks and block tags separate words, so they become spaces
    text = re.sub(r"<br\s*/?>|</?(div|p|li)\b[^>]*>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[sound:[^\]]*\]", "", text)
    return html.unescape(text)


def clean_field(value: str) -> str:
    """
    Return a note field's text without HTML or pitch accent symbols.

    Anki fields often hold formatting such as '<b>' or '&nbsp;', which must not
    reach the prompt or be rendered as HTML in the word list.
    """
    text = clean_pitch(strip_field_html(value)).replace("\xa0", " ")
    return " ".join(text.split())


def deck_search(deck_name: str) -> str:
    """
    Return an Anki search matching the deck and its subdecks.

    Quotes and backslashes are escaped so that any deck name forms a valid search,
    and '*' and '_' so that they match themselves rather than acting as wildcards.
    """
    escaped_name = re.sub(r'([\\"*_])', r"\\\1", deck_name)
    return f'"deck:{escaped_name}"'


def collect_due_words(col, deck_name: str, field_names: list[str]) -> list[tuple[str, ...]]:
    """
    Retrieve the notes with due cards in a deck and return the cleaned content of the given fields.

    Each note appears once, even if several of its cards are due. Notes that lack
    the first field, or where it is empty, are left out.

    Args:
        col: The open Anki collection.
        deck_name: Name of the deck (including subdecks automatically via Anki's search syntax).
        field_names: List of field names (e.g., ["Front", "Back"]) whose content should be returned.

    Returns:
        A list of tuples, where each tuple contains the cleaned values of the requested fields
        for a single note, in the same order as `field_names`.

    Example:
        >>> collect_due_words(col, "Japanese::Vocabulary", ["Expression", "Reading"])
        [("勉強", "べんきょう"), ("食べる", "たべる")]
    """
    # Notes with at least one due card in the deck (including subdecks)
    note_ids = col.find_notes(f"{deck_search(deck_name)} is:due")

    due_words = []
    for note_id in note_ids:
        note = col.get_note(note_id)

        # A field missing from this note's type gives an empty value
        field_values = [
            clean_field(note[field_name]) if field_name in note else ""
            for field_name in field_names
        ]
        if field_values and field_values[0]:
            due_words.append(tuple(field_values))

    return due_words


def format_word_for_prompt(word_fields: tuple[str, ...]) -> str:
    """Format one word as a plain-text line for the prompt, its non-empty fields joined by ' – '."""
    return " – ".join(value for value in word_fields if value)


def parse_sections(text: str) -> dict:
    """
    Parse the ##SECTION## delimited format requested from the AI (see prompt.py).

    Returns a dict with the raw text of each section (empty if missing), plus
    "SELECTED_WORDS_PARSED": the selected words as (word, reading) tuples.
    """

    sections = {
        "SELECTED_WORDS": "",
        "THEME": "",
        "STORY": "",
        "SELECTED_WORDS_PARSED": [],
    }

    # Extract each section using regex: a section ends at the next "##" or at the end of the text
    for section_name in sections.keys():
        pattern = rf"##{section_name}##\s*(.*?)(?=##|$)"
        match = re.search(pattern, text, re.DOTALL)
        if match:
            sections[section_name] = match.group(1).strip()

    # Parse selected words into list of tuples
    words = []
    for line in sections["SELECTED_WORDS"].split("\n"):
        line = line.strip()
        if line:
            # Match pattern: 景色(けしき)
            word_match = re.match(r"^(.+?)\((.+?)\)$", line)
            if word_match:
                words.append((word_match.group(1), word_match.group(2)))

    sections["SELECTED_WORDS_PARSED"] = words

    return sections
