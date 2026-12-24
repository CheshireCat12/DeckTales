"""
The languages DeckTales can write stories in, and everything that differs between them.

Shared by the Anki add-on and the daily job in daily/, so this module must not import aqt.
To add a language, define another Language and add it to LANGUAGES.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Language:
    """Settings, wording and prompt parts for one language."""

    name: str
    levels: tuple[str, ...]  # from easiest to hardest; the first is the add-on's default
    level_help: str
    second_field: str  # what the second field holds, like "reading"
    second_field_help: str
    has_furigana: bool
    word_separator: str  # between words in the email's word list
    editor_fonts: str  # CSS font-family value

    default_batch_size: int  # initial value of the add-on's Batch Size slider
    max_batch_size: int

    # Full prompt, with the placeholders filled in by prompt.py
    prompt_template: str
    level_guides: dict[str, str] = field(default_factory=dict)  # grammar to use at each level


JAPANESE_PROMPT = """# SYSTEM PROMPT
You are an experienced Japanese teacher who believes in immersion through reading. You also write short, engaging stories for learners ({level} level). Your stories are grammatically simple, use furigana for all kanji, and avoid gender/occupational stereotypes.

# USER PROMPT
I am an {level} learner using Anki. Today I have these {word_count} vocabulary cards.
**I do NOT expect you to use all of them.** Instead, please:

0. **Choose a theme for an engaging story** then use this theme when you write the story.
1. **Select about {target_word_count} words** from the list that can naturally appear together in one short story (e.g., around a single theme or location).
2. **Write a {story_length} word story** using those selected words.
3. The story must be **easy and engaging to read**, with **{level}‑level grammar** and **short sentences**.
4. Use the writing style of graded books such as tadoku graded books, Satori Reader and the Genki readers.
5. **Furigana format**: For every kanji, write the reading in parentheses **immediately after** the kanji.
✅ Example: 私(わたし)は 昨日(きのう) 友達(ともだち)と 公園(こうえん)へ 行(い)きました。
❌ Wrong: only adding readings for target words, or putting readings only once.

---

### Vocabulary List (select about {target_word_count} from here)
{vocabulary}
---

### Output Format – STRICT REQUIREMENTS

Your entire response must consist **exactly** of the three sections below, in this order, with **no additional text, explanations, greetings, or commentary**.

1. **`##SELECTED_WORDS##`**
- One word per line, **only** the kanji followed immediately by its reading in parentheses.
- Do **not** add numbers, bullet points, dashes, or descriptions.
- Example:
 ```
 景色(けしき)
 細い(ほそい)
 ```

2. **`##THEME##`**
- A single line describing the theme or setting of the story.
- Example: `池のほとりの小さな謎`

3. **`##STORY##`**
- The full story, with furigana for **all** kanji as specified in rule 5.
- The story must be written as plain text, with normal spacing and punctuation.
- Do **not** add extra line breaks inside the story unless they are part of the paragraph structure.

---

### Before writing the story, you will still:
- **Select the words** from the list ({target_word_count} of them) – but you **do not** need to explain your choice. The selection is shown only in the `##SELECTED_WORDS##` section.
- **Write the story** under the `##STORY##` heading.

Now, generate your response following the **Output Format** exactly."""

# Follows Google's prompting guide for Gemini: role and rules first, one kind of delimiter,
# a worked example, then the data, with the task last.
# https://ai.google.dev/gemini-api/docs/prompting-strategies
GERMAN_PROMPT = """<role>
You are an experienced teacher of German as a foreign language and an author of graded readers. You write short stories that learners enjoy reading and that sound natural to native speakers.
</role>

<rules>
- Write the theme and the story entirely in German.
- Match the grammar to level {level}: {level_guide}
- Apart from the vocabulary list, use common words that a {level} learner knows or can guess from the context.
- Use each listed word in the form its sentence needs: conjugate verbs, decline nouns, articles and adjectives, and split separable verbs. Give every noun its correct gender, case and plural.
- Use each listed word where its meaning is clear from the context, so that the reader can work it out without a translation.
- Spread the listed words evenly over the story, with at most three in one sentence. Leave a word out if it would sound forced.
- Portray people without gender or occupational stereotypes.
</rules>

<output_format>
Reply with exactly these three sections, as plain text and with nothing before or after them:

##SELECTED_WORDS##
The listed words used in the story, one per line, in dictionary form, with the article for nouns.

##THEME##
One line in German: the title of the story.

##STORY##
The story, in paragraphs separated by one blank line.
</output_format>

<example>
This example is much shorter than your story and is written at level A2. Follow its format, not its plot, length or level.

<vocabulary>
der Bahnhof – station
die Fahrkarte – ticket
aussteigen – to get off
die Steuererklärung – tax return
verpassen – to miss
</vocabulary>

<answer>
##SELECTED_WORDS##
der Bahnhof
die Fahrkarte
aussteigen
verpassen

##THEME##
Der falsche Zug

##STORY##
Lena steht am Bahnhof und sucht ihre Fahrkarte. Sie ist nicht in der Tasche, und der Zug kommt in zwei Minuten.

„Ist das Ihre?“, fragt ein alter Mann und gibt ihr die Karte. Lena dankt ihm und läuft schnell in den Zug.

Erst in Ulm merkt sie: Das ist der falsche Zug! Sofort steigt sie aus. Den richtigen Zug hat sie verpasst. Aber auf dem Bahnsteig steht auch der alte Mann und lacht.
</answer>
</example>

<vocabulary>
{vocabulary}
</vocabulary>

<task>
The vocabulary above comes from the learner's {word_count} Anki cards due today. An entry may also contain an article, plural ending, verb forms, or a reading or meaning in another language. Use these details only to identify the intended word and sense.

Write one story of about {story_length} words at level {level} that uses about {target_word_count} of the listed words.

Before answering, silently:
1. Group the words by situation, and find one plot that connects the groups. For a long list, move the same characters through several scenes.
2. Plan a main character with a clear goal, a problem, and a satisfying or surprising ending.
3. After drafting, check the grammar, the level, the length, and that every word under ##SELECTED_WORDS## really appears in the story.

Then give only the final answer in the output format.
</task>"""


JAPANESE = Language(
    name="Japanese",
    levels=("N5", "N4", "N3", "N2", "N1"),
    level_help=(
        "Your JLPT level, which sets how difficult the story's grammar should be, "
        "from N5 (easiest) to N1 (hardest)."
    ),
    second_field="reading",
    second_field_help=(
        "The second is an optional reading, which tells the model which word you "
        "mean when it has several readings."
    ),
    has_furigana=True,
    word_separator="、",
    editor_fonts=(
        '"Hiragino Mincho ProN", "Hiragino Kaku Gothic ProN", "Yu Gothic", "Meiryo", '
        '"Noto Sans CJK JP", sans-serif'
    ),
    default_batch_size=20,
    max_batch_size=40,
    prompt_template=JAPANESE_PROMPT,
)

GERMAN = Language(
    name="German",
    levels=("A1", "A2", "B1", "B2", "C1", "C2"),
    level_help=(
        "Your CEFR level, which sets how difficult the story's grammar should be, "
        "from A1 (easiest) to C2 (hardest)."
    ),
    second_field="meaning",
    second_field_help=(
        "The second is an optional meaning, which tells the model which word you "
        "mean when it has several, like 'die Bank' (bench or bank)."
    ),
    has_furigana=False,
    word_separator=", ",
    editor_fonts="sans-serif",
    default_batch_size=40,
    max_batch_size=100,
    prompt_template=GERMAN_PROMPT,
    level_guides={
        "A1": (
            "present tense, modal verbs, nominative and accusative, and main clauses of up to "
            "about 8 words, joined with und, aber, oder or denn."
        ),
        "A2": (
            "present and Perfekt, with war and hatte for the past, dative, and simple "
            "subordinate clauses with weil, dass or wenn. Keep sentences short."
        ),
        "B1": (
            "Präteritum for narration, relative clauses, infinitives with zu, common "
            "Konjunktiv II forms, and connectors such as obwohl, damit and während."
        ),
        "B2": (
            "all common tenses, the passive, genitive, Konjunktiv II in the past, and varied "
            "sentence structures with connectors such as indem, sodass and je … desto."
        ),
        "C1": (
            "complex but readable sentences, Konjunktiv I for reported speech, extended "
            "participle phrases, idioms and nuanced connectors."
        ),
        "C2": (
            "the full range of literary German, including subtle shifts of register, "
            "idioms, irony and wordplay."
        ),
    },
)

# Keys are the names used in the daily job's settings file. The first is the default.
LANGUAGES = {"japanese": JAPANESE, "german": GERMAN}
DEFAULT_LANGUAGE = "japanese"


def get_language(name: str) -> Language:
    """Return the language with this name, ignoring case, or raise ValueError if unknown."""
    language = LANGUAGES.get(str(name).strip().lower())
    if language is None:
        raise ValueError(f"Unknown language {name!r}. Choose one of: {', '.join(LANGUAGES)}")
    return language
