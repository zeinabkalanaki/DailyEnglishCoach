from datetime import date
from src.database.db_context import Database

class StatisticsRepository:
    @staticmethod
    def snapshot():
        with Database.get_connection() as connection:
            activity = connection.execute("SELECT date(created_at, 'localtime') AS day, COUNT(*) AS n FROM diary_entries WHERE english_translation IS NOT NULL AND trim(english_translation) <> '' GROUP BY day").fetchall()
            categories = connection.execute("SELECT category, COUNT(*) AS n FROM vocabulary_items GROUP BY category").fetchall()
            diaries = connection.execute("SELECT COUNT(*) FROM diary_entries").fetchone()[0]
        return diaries, {date.fromisoformat(r['day']): r['n'] for r in activity if r['day']}, {r['category']: r['n'] for r in categories}
