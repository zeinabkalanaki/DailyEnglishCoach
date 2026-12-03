
from datetime import datetime

from src.database.db_context import Database
from src.models.learning_models import UserProfile, CEFRLevel


class ProfileRepository:
    """Handles user learning profile persistence."""

    @staticmethod
    def get_profile() -> UserProfile:

        with Database.get_connection() as connection:

            row = connection.execute(
                """
                SELECT *
                FROM user_profile
                WHERE id = 1
                """
            ).fetchone()

        return UserProfile(
            id=row["id"],
            current_level=CEFRLevel(row["current_level"]),
            level_confidence=row["level_confidence"],
            total_diaries=row["total_diaries"],
            updated_at=datetime.fromisoformat(row["updated_at"])
        )

    @staticmethod
    def update_level(
        level: CEFRLevel,
        confidence: float
    ) -> None:
        """Update the user's estimated CEFR level."""

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "Confidence must be between 0 and 1."
            )

        with Database.get_connection() as connection:

            connection.execute(
                """
                UPDATE user_profile
                SET
                    current_level = ?,
                    level_confidence = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
                """,
                (
                    level.value,
                    confidence
                )
            )

    @staticmethod
    def increment_diary_count() -> None:

        with Database.get_connection() as connection:

            connection.execute(
                """
                UPDATE user_profile
                SET
                    total_diaries = total_diaries + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
                """
            )
