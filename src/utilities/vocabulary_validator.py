from __future__ import annotations

import re

from src.utilities.expression_normalizer import (
    ExpressionNormalizer,
    VERB_FORMS,
)


class VocabularyValidator:

    @staticmethod
    def normalize_text(text: str) -> str:

        return ExpressionNormalizer.clean(text)

    @staticmethod
    def contains_phrase(
        text: str,
        phrase: str,
    ) -> bool:

        normalized_text = (
            VocabularyValidator.normalize_text(text)
        )

        normalized_phrase = (
            VocabularyValidator.normalize_text(phrase)
        )

        if not normalized_phrase:
            return False

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_phrase)
            + r"(?!\w)"
        )

        return re.search(
            pattern,
            normalized_text,
        ) is not None

    @staticmethod
    def source_exists(
        english_text: str,
        source_sentence: str,
    ) -> bool:

        return VocabularyValidator.contains_phrase(
            text=english_text,
            phrase=source_sentence,
        )

    @staticmethod
    def expression_exists(
        expression: str,
        source_sentence: str,
        normalize_verb: bool = False,
    ) -> bool:

        expression = ExpressionNormalizer.clean(
            expression
        )

        if not expression:
            return False

        # Exact expression match
        if VocabularyValidator.contains_phrase(
            text=source_sentence,
            phrase=expression,
        ):
            return True

        if not normalize_verb:
            return False

        # Convert the expression to its base form.
        normalized_expression = (
            ExpressionNormalizer.normalize(
                expression=expression,
                normalize_verb=True,
            )
        )

        words = normalized_expression.split()

        base_verb = words[0]

        remaining_words = words[1:]

        # Find known inflected forms of the base verb.
        possible_forms = {
            base_verb,
            *(
                verb_form
                for verb_form, lemma in VERB_FORMS.items()
                if lemma == base_verb
            ),
        }

        for verb_form in possible_forms:

            candidate = " ".join(
                [verb_form, *remaining_words]
            )

            if VocabularyValidator.contains_phrase(
                text=source_sentence,
                phrase=candidate,
            ):
                return True

        return False

    @staticmethod
    def is_valid(
        english_text: str,
        source_sentence: str,
        expression: str,
        normalize_verb: bool = False,
    ) -> bool:

        if not VocabularyValidator.source_exists(
            english_text=english_text,
            source_sentence=source_sentence,
        ):
            return False

        return VocabularyValidator.expression_exists(
            expression=expression,
            source_sentence=source_sentence,
            normalize_verb=normalize_verb,
        )