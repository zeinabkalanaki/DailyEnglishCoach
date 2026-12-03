from __future__ import annotations

import re

from typing import Final


VERB_FORMS: Final[dict[str, str]] = {

    # Wake
    "woke": "wake",
    "woken": "wake",
    "wakes": "wake",
    "waking": "wake",

    # Meet
    "met": "meet",
    "meets": "meet",
    "meeting": "meet",

    # Give
    "gave": "give",
    "given": "give",
    "gives": "give",
    "giving": "give",

    # Take
    "took": "take",
    "taken": "take",
    "takes": "take",
    "taking": "take",

    # Make
    "made": "make",
    "makes": "make",
    "making": "make",

    # Go
    "went": "go",
    "gone": "go",
    "goes": "go",
    "going": "go",

    # Get
    "got": "get",
    "gotten": "get",
    "gets": "get",
    "getting": "get",

    # Come
    "came": "come",
    "comes": "come",
    "coming": "come",

    # Find
    "found": "find",
    "finds": "find",
    "finding": "find",

    # Run
    "ran": "run",
    "runs": "run",
    "running": "run",

    # Break
    "broke": "break",
    "broken": "break",
    "breaks": "break",
    "breaking": "break",

    # Bring
    "brought": "bring",
    "brings": "bring",
    "bringing": "bring",

    # Put
    "puts": "put",
    "putting": "put",

    # Look
    "looked": "look",
    "looks": "look",
    "looking": "look",

    # Turn
    "turned": "turn",
    "turns": "turn",
    "turning": "turn",

    # Work
    "worked": "work",
    "works": "work",
    "working": "work",
}


class ExpressionNormalizer:

    @staticmethod
    def clean(expression: str) -> str:

        if not isinstance(expression, str):
            raise TypeError(
                "Expression must be a string."
            )

        expression = expression.strip().casefold()

        expression = re.sub(
            r"\s+",
            " ",
            expression,
        )

        return expression

    @staticmethod
    def normalize(
        expression: str,
        normalize_verb: bool = False,
    ) -> str:

        expression = ExpressionNormalizer.clean(
            expression
        )

        if not expression:
            return ""

        if not normalize_verb:
            return expression

        words = expression.split()

        first_word = words[0]

        words[0] = VERB_FORMS.get(
            first_word,
            first_word,
        )

        return " ".join(words)