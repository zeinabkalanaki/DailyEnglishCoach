import sqlite3
import unittest

from src.database.db_context import Database
from test.database_test_case import IsolatedDatabaseTestCase


class DatabaseTests(IsolatedDatabaseTestCase):
    def test_schema(self):
        self.assertTrue(self.database_path.is_file())
        with Database.get_connection() as connection:
            tables = {row["name"] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )}
        self.assertTrue({"user_profile", "diary_entries", "vocabulary_items",
                         "review_logs"}.issubset(tables))

    def test_initial_profile_and_idempotent_initialization(self):
        Database.initialize()
        with Database.get_connection() as connection:
            rows = connection.execute("SELECT * FROM user_profile").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], 1)
        self.assertEqual(rows[0]["current_level"], "A1")
        self.assertEqual(rows[0]["total_diaries"], 0)

    def test_commit(self):
        with Database.get_connection() as connection:
            connection.execute(
                "INSERT INTO diary_entries (diary_date, persian_text) VALUES (?, ?)",
                ("2026-01-01", "test"),
            )
        with Database.get_connection() as connection:
            self.assertEqual(connection.execute(
                "SELECT COUNT(*) FROM diary_entries").fetchone()[0], 1)

    def test_rollback(self):
        with self.assertRaisesRegex(RuntimeError, "rollback test"):
            with Database.get_connection() as connection:
                connection.execute(
                    "INSERT INTO diary_entries (diary_date, persian_text) VALUES (?, ?)",
                    ("2026-01-01", "test"),
                )
                raise RuntimeError("rollback test")
        with Database.get_connection() as connection:
            self.assertEqual(connection.execute(
                "SELECT COUNT(*) FROM diary_entries").fetchone()[0], 0)

    def test_foreign_keys(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with Database.get_connection() as connection:
                self.assertEqual(connection.execute(
                    "PRAGMA foreign_keys").fetchone()[0], 1)
                connection.execute(
                    """INSERT INTO vocabulary_items
                    (diary_entry_id, category, expression, meaning_fa, example_en)
                    VALUES (999, 'idiom', 'test', 'test', 'test')"""
                )

    def test_cascade_delete(self):
        with Database.get_connection() as connection:
            diary_id = connection.execute(
                "INSERT INTO diary_entries (diary_date, persian_text) VALUES (?, ?)",
                ("2026-01-01", "test"),
            ).lastrowid
            vocabulary_id = connection.execute(
                """INSERT INTO vocabulary_items
                (diary_entry_id, category, expression, meaning_fa, example_en)
                VALUES (?, 'idiom', 'test', 'test', 'test')""", (diary_id,)
            ).lastrowid
            connection.execute(
                "INSERT INTO review_logs (vocabulary_id, rating) VALUES (?, 5)",
                (vocabulary_id,),
            )
            connection.execute("DELETE FROM diary_entries WHERE id = ?", (diary_id,))
        with Database.get_connection() as connection:
            for table in ("diary_entries", "vocabulary_items", "review_logs"):
                self.assertEqual(connection.execute(
                    f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
