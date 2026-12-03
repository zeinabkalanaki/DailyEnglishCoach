from __future__ import annotations

from src.database.profile_repository import (
    ProfileRepository,
)

from src.models.learning_models import (
    CEFRLevel,
    UserProfile,
)

from src.utilities.cefr_utility import (
    CEFRUtility,
)


class ProfileService:

    @staticmethod
    def get_profile() -> UserProfile:

        return ProfileRepository.get_profile()

    @staticmethod
    def set_current_level(
        level: CEFRLevel,
    ) -> UserProfile:

        if not isinstance(level, CEFRLevel):

            raise TypeError(
                "Level must be a CEFRLevel."
            )

        ProfileRepository.update_level(
            level=level,
            confidence=0.0,
        )

        return ProfileRepository.get_profile()

    @staticmethod
    def get_target_level(
        current_level: CEFRLevel,
        challenge: bool = True,
    ) -> CEFRLevel:

        return CEFRUtility.get_target_level(
            current_level=current_level,
            challenge=challenge,
        )