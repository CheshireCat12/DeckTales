"""Builds the prompt that asks the AI for a story from a batch of vocabulary."""

# The add-on imports this module as part of its package; the daily job imports it on its own
try:
    from .core import format_word_for_prompt
    from .languages import Language
except ImportError:
    from core import format_word_for_prompt
    from languages import Language


class PromptGenerator:
    """Generates story prompts using the same settings for every batch."""

    def __init__(
        self,
        language: Language,
        vocab_level: str,
        story_length_factor: int,
        selection_ratio: float,
    ) -> None:
        """
        Args:
            language: Language of the story, which supplies the prompt template.
            vocab_level: Level used for the story, one of the language's levels, like "N4".
            story_length_factor: Requested story length, in words per vocabulary card.
            selection_ratio: Fraction (0..1) of the words the AI should use in the story.
        """
        self.language = language
        self.vocab_level = vocab_level
        self.story_length_factor = story_length_factor
        self.selection_ratio = selection_ratio

    def generate(self, words: list) -> str:
        """Return the full prompt for a batch of words, as tuples of field values."""

        # Always ask for at least one word, even for small batches or low ratios
        target_word_count = max(int(len(words) * self.selection_ratio), 1)

        # One word per line, its fields separated by dashes
        vocabulary_list = "\n".join(format_word_for_prompt(word) for word in words)

        return self.language.prompt_template.format(
            level=self.vocab_level,
            level_guide=self.language.level_guides.get(self.vocab_level, ""),
            word_count=len(words),
            target_word_count=target_word_count,
            story_length=len(words) * self.story_length_factor,
            vocabulary=vocabulary_list,
        )
