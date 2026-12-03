
from datetime import datetime
from typing import Optional
import sqlite3

from src.database.db_context import Database

from src.models.learning_models import (
    VocabularyItem,
    VocabularyCategory,
    CEFRLevel,
    ReviewLog
)


class VocabularyRepository:
    """Handles vocabulary and review persistence."""

    @staticmethod
    def create(
        item: VocabularyItem,
        *,
        connection: sqlite3.Connection | None = None,
    ) -> int:
        """Create a vocabulary item."""

        with Database.use_connection(connection) as connection:

            cursor = connection.execute(
                """
                INSERT INTO vocabulary_items
                (
                    diary_entry_id,
                    category,
                    expression,
                    meaning_fa,
                    explanation_fa,
                    source_sentence,
                    example_en,
                    example_fa,
                    cefr_level,
                    is_in_translation
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.diary_entry_id,
                    item.category.value,
                    item.expression,
                    item.meaning_fa,
                    item.explanation_fa,
                    item.source_sentence,
                    item.example_en,
                    item.example_fa,
                    (
                        item.cefr_level.value
                        if item.cefr_level else None
                    ),
                    int(item.is_in_translation)
                )
            )

            return cursor.lastrowid

    @staticmethod
    def _map_row(row) -> VocabularyItem:

        return VocabularyItem(
            id=row["id"],
            diary_entry_id=row["diary_entry_id"],
            category=VocabularyCategory(row["category"]),
            expression=row["expression"],
            meaning_fa=row["meaning_fa"],
            explanation_fa=row["explanation_fa"],
            source_sentence=row["source_sentence"],
            example_en=row["example_en"],
            example_fa=row["example_fa"],
            cefr_level=(
                CEFRLevel(row["cefr_level"])
                if row["cefr_level"] else None
            ),
            is_in_translation=bool(row["is_in_translation"]),
            created_at=(
                datetime.fromisoformat(row["created_at"])
                if row["created_at"] else None
            )
        )

    @staticmethod
    def get_by_id(
        vocabulary_id: int
    ) -> Optional[VocabularyItem]:

        with Database.get_connection() as connection:

            row = connection.execute(
                """
                SELECT *
                FROM vocabulary_items
                WHERE id = ?
                """,
                (vocabulary_id,)
            ).fetchone()

        return (
            VocabularyRepository._map_row(row)
            if row else None
        )

    @staticmethod
    def get_by_diary(
        diary_id: int
    ) -> list[VocabularyItem]:

        with Database.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM vocabulary_items
                WHERE diary_entry_id = ?
                ORDER BY category, expression
                """,
                (diary_id,)
            ).fetchall()

        return [
            VocabularyRepository._map_row(row)
            for row in rows
        ]

    @staticmethod
    def get_all(
        category: Optional[VocabularyCategory] = None
    ) -> list[VocabularyItem]:

        with Database.get_connection() as connection:

            if category is None:

                rows = connection.execute(
                    """
                    SELECT *
                    FROM vocabulary_items
                    ORDER BY created_at DESC, id DESC
                    """
                ).fetchall()

            else:

                rows = connection.execute(
                    """
                    SELECT *
                    FROM vocabulary_items
                    WHERE category = ?
                    ORDER BY created_at DESC, id DESC
                    """,
                    (category.value,)
                ).fetchall()

        return [
            VocabularyRepository._map_row(row)
            for row in rows
        ]

    @staticmethod
    def add_review(review: ReviewLog) -> int:
        """Save a vocabulary review result."""

        with Database.get_connection() as connection:

            cursor = connection.execute(
                """
                INSERT INTO review_logs
                (
                    vocabulary_id,
                    rating,
                    next_review_at
                )
                VALUES (?, ?, ?)
                """,
                (
                    review.vocabulary_id,
                    review.rating,
                    (
                        review.next_review_at.isoformat()
                        if review.next_review_at else None
                    )
                )
            )

            return cursor.lastrowid

    @staticmethod
    def count() -> int:

        with Database.get_connection() as connection:

            row = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM vocabulary_items
                """
            ).fetchone()

            return row["total"]
