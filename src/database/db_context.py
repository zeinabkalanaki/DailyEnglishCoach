
import sqlite3

from pathlib import Path
from typing import Final, Iterator
from contextlib import contextmanager


PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]

DATABASE_DIRECTORY: Final[Path] = PROJECT_ROOT / "data"

DATABASE_PATH: Final[Path] = (
    DATABASE_DIRECTORY / "daily_english_coach.db"
)


SCHEMA: Final[str] = """
CREATE TABLE IF NOT EXISTS user_profile
(
    id INTEGER PRIMARY KEY CHECK (id = 1),

    current_level TEXT NOT NULL DEFAULT 'A1'
        CHECK (
            current_level IN (
                'A1', 'A2', 'B1', 'B2', 'C1', 'C2'
            )
        ),

    level_confidence REAL NOT NULL DEFAULT 0.0,

    total_diaries INTEGER NOT NULL DEFAULT 0,

    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS diary_entries
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    diary_date TEXT NOT NULL,

    persian_text TEXT NOT NULL,

    english_translation TEXT,

    estimated_level TEXT,

    translation_model TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS vocabulary_items
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    diary_entry_id INTEGER NOT NULL,

    category TEXT NOT NULL
        CHECK (
            category IN (
                'collocation',
                'idiom',
                'phrasal_verb'
            )
        ),

    expression TEXT NOT NULL,

    meaning_fa TEXT NOT NULL,

    explanation_fa TEXT,

    source_sentence TEXT,

    example_en TEXT NOT NULL,

    example_fa TEXT,

    cefr_level TEXT,

    is_in_translation INTEGER NOT NULL DEFAULT 1
        CHECK (is_in_translation IN (0, 1)),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (diary_entry_id)
        REFERENCES diary_entries(id)
        ON DELETE CASCADE,

    UNIQUE (diary_entry_id, category, expression)
);


CREATE TABLE IF NOT EXISTS review_logs
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    vocabulary_id INTEGER NOT NULL,

    rating INTEGER NOT NULL
        CHECK (rating BETWEEN 1 AND 5),

    review_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    next_review_at TEXT,

    FOREIGN KEY (vocabulary_id)
        REFERENCES vocabulary_items(id)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_diary_date
ON diary_entries(diary_date);


CREATE INDEX IF NOT EXISTS idx_vocabulary_diary
ON vocabulary_items(diary_entry_id);


CREATE INDEX IF NOT EXISTS idx_vocabulary_category
ON vocabulary_items(category);


CREATE INDEX IF NOT EXISTS idx_review_vocabulary
ON review_logs(vocabulary_id);
"""


class Database:

    @staticmethod
    @contextmanager
    def get_connection() -> Iterator[sqlite3.Connection]:

        DATABASE_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        connection = sqlite3.connect(
            DATABASE_PATH,
            timeout=30
        )

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def initialize() -> None:

        with Database.get_connection() as connection:

            connection.executescript(SCHEMA)

            connection.execute(
                """
                INSERT OR IGNORE INTO user_profile (id)
                VALUES (1)
                """
            )

    @staticmethod
    @contextmanager
    def use_connection(
        connection: sqlite3.Connection | None = None,
    ) -> Iterator[sqlite3.Connection]:

        if connection is not None:

            yield connection

        else:

            with Database.get_connection() as new_connection:

                yield new_connection
