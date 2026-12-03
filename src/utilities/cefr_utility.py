
from __future__ import annotations

from typing import Final

from src.models.learning_models import (
    CEFRLevel,
)


CEFR_LEVELS: Final[tuple[CEFRLevel, ...]] = (
    CEFRLevel.A1,
    CEFRLevel.A2,
    CEFRLevel.B1,
    CEFRLevel.B2,
    CEFRLevel.C1,
    CEFRLevel.C2,
)


class CEFRUtility:

    @staticmethod
    def get_index(
        level: CEFRLevel,
    ) -> int:

        return CEFR_LEVELS.index(level)

    @staticmethod
    def get_next_level(
        level: CEFRLevel,
    ) -> CEFRLevel:

        index = CEFRUtility.get_index(level)

        next_index = min(
            index + 1,
            len(CEFR_LEVELS) - 1,
        )

        return CEFR_LEVELS[next_index]

    @staticmethod
    def get_previous_level(
        level: CEFRLevel,
    ) -> CEFRLevel:

        index = CEFRUtility.get_index(level)

        previous_index = max(
            index - 1,
            0,
        )

        return CEFR_LEVELS[previous_index]

    @staticmethod
    def compare(
        first_level: CEFRLevel,
        second_level: CEFRLevel,
    ) -> int:

        first_index = CEFRUtility.get_index(
            first_level
        )

        second_index = CEFRUtility.get_index(
            second_level
        )

        if first_index < second_index:
            return -1

        if first_index > second_index:
            return 1

        return 0

    @staticmethod
    def get_distance(
        first_level: CEFRLevel,
        second_level: CEFRLevel,
    ) -> int:

        first_index = CEFRUtility.get_index(
            first_level
        )

        second_index = CEFRUtility.get_index(
            second_level
        )

        return abs(
            first_index - second_index
        )

    @staticmethod
    def get_target_level(
        current_level: CEFRLevel,
        challenge: bool = True,
    ) -> CEFRLevel:

        if not challenge:
            return current_level

        return CEFRUtility.get_next_level(
            current_level
        )

    @staticmethod
    def is_within_learning_range(
        expression_level: CEFRLevel,
        current_level: CEFRLevel,
        max_levels_above: int = 1,
    ) -> bool:

        if max_levels_above < 0:
            raise ValueError(
                "max_levels_above cannot be negative."
            )

        expression_index = CEFRUtility.get_index(
            expression_level
        )

        current_index = CEFRUtility.get_index(
            current_level
        )

        return (
            expression_index
            <= current_index + max_levels_above
        )
