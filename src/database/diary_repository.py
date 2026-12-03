
from datetime import date, datetime
from typing import Optional
import sqlite3

from src.database.db_context import Database
from src.models.learning_models import DiaryEntry, CEFRLevel


class DiaryRepository:
    """Handles diary entry persistence."""

    @staticmethod
    def create(
        entry: DiaryEntry,
        *,
        connection: sqlite3.Connection | None = None,
    ) -> int:
        """Create a new diary entry and return its ID."""

        with Database.use_connection(connection) as connection:

            cursor = connection.execute(
                """
                INSERT INTO diary_entries
                (
                    diary_date,
                    persian_text,
                    english_translation,
                    estimated_level,
                    translation_model
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    entry.diary_date.isoformat(),
                    entry.persian_text,
                    entry.english_translation,
                    (
                        entry.estimated_level.value
                        if entry.estimated_level else None
                    ),
                    entry.translation_model
                )
            )

            connection.execute(
                """
                UPDATE user_profile
                SET
                    total_diaries = total_diaries + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
                """
            )

            return cursor.lastrowid

    @staticmethod
    def get_by_id(diary_id: int) -> Optional[DiaryEntry]:
        """Get a diary entry by its ID."""

        with Database.get_connection() as connection:

            row = connection.execute(
                """
                SELECT *
                FROM diary_entries
                WHERE id = ?
                """,
                (diary_id,)
            ).fetchone()

        if row is None:
            return None

        return DiaryEntry(
            id=row["id"],
            diary_date=date.fromisoformat(row["diary_date"]),
            persian_text=row["persian_text"],
            english_translation=row["english_translation"],
            estimated_level=(
                CEFRLevel(row["estimated_level"])
                if row["estimated_level"] else None
            ),
            translation_model=row["translation_model"],
            created_at=(
                datetime.fromisoformat(row["created_at"])
                if row["created_at"] else None
            ),
            updated_at=(
                datetime.fromisoformat(row["updated_at"])
                if row["updated_at"] else None
            )
        )

    @staticmethod
    def get_all(
        limit: int = 50,
        offset: int = 0
    ) -> list[DiaryEntry]:
        """Get diary entries ordered by date."""

        with Database.get_connection() as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM diary_entries
                ORDER BY diary_date DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset)
            ).fetchall()

        entries = []

        for row in rows:

            entries.append(
                DiaryRepository.get_by_id(row["id"])
            )

        return entries

    @staticmethod
    def update_translation(
        diary_id: int,
        translation: str,
        model_name: str,
        estimated_level: Optional[CEFRLevel] = None
    ) -> bool:
        """Save the English translation of a diary."""

        with Database.get_connection() as connection:

            cursor = connection.execute(
                """
                UPDATE diary_entries
                SET
                    english_translation = ?,
                    translation_model = ?,
                    estimated_level = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    translation,
                    model_name,
                    (
                        estimated_level.value
                        if estimated_level else None
                    ),
                    diary_id
                )
            )

            return cursor.rowcount > 0

    @staticmethod
    def delete(diary_id: int) -> bool:
        """Delete a diary entry."""

        with Database.get_connection() as connection:

            cursor = connection.execute(
                """
                DELETE FROM diary_entries
                WHERE id = ?
                """,
                (diary_id,)
            )

            if cursor.rowcount == 0:
                return False
            connection.execute("""
                UPDATE user_profile
                SET total_diaries = (SELECT COUNT(*) FROM diary_entries),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
            """)
            return True

    @staticmethod
    def count() -> int:
        """Return the total number of diary entries."""

        with Database.get_connection() as connection:

            row = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM diary_entries
                """
            ).fetchone()

            return row["total"]

    @staticmethod
    def _history_filter(search: str, month: str | None):
        clauses, params = [], []
        if search.strip():
            clauses.append("(instr(lower(d.persian_text), lower(?)) > 0 OR instr(lower(coalesce(d.english_translation, '')), lower(?)) > 0)")
            params.extend([search.strip(), search.strip()])
        if month:
            clauses.append("substr(d.diary_date, 1, 7) = ?")
            params.append(month)
        return (" WHERE " + " AND ".join(clauses) if clauses else ""), params

    @staticmethod
    def history_count(search: str = "", month: str | None = None) -> int:
        where, params = DiaryRepository._history_filter(search, month)
        with Database.get_connection() as connection:
            return connection.execute("SELECT COUNT(*) FROM diary_entries d" + where, params).fetchone()[0]

    @staticmethod
    def history_page(search: str = "", month: str | None = None, *, newest: bool = True, limit: int = 10, offset: int = 0) -> list[dict]:
        where, params = DiaryRepository._history_filter(search, month)
        order = "DESC" if newest else "ASC"
        with Database.get_connection() as connection:
            rows = connection.execute(f"""
                SELECT d.id, d.diary_date, d.persian_text, d.english_translation,
                       d.estimated_level,
                       (SELECT COUNT(*) FROM vocabulary_items v WHERE v.diary_entry_id = d.id) AS expression_count
                FROM diary_entries d {where}
                ORDER BY d.diary_date {order}, d.id {order}
                LIMIT ? OFFSET ?
            """, [*params, limit, offset]).fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def history_months() -> list[str]:
        with Database.get_connection() as connection:
            return [row[0] for row in connection.execute("SELECT DISTINCT substr(diary_date, 1, 7) AS month FROM diary_entries ORDER BY month DESC")]

    @staticmethod
    def history_stats() -> dict:
        with Database.get_connection() as connection:
            return dict(connection.execute("""
                SELECT COUNT(*) AS diaries, COUNT(DISTINCT diary_date) AS days,
                       (SELECT COUNT(*) FROM vocabulary_items) AS expressions
                FROM diary_entries
            """).fetchone())
