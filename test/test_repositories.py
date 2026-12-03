import unittest
from datetime import date

from src.database.db_context import Database
from src.database.diary_repository import DiaryRepository
from src.database.vocabulary_repository import VocabularyRepository
from src.database.profile_repository import ProfileRepository
from src.models.learning_models import (
    DiaryEntry, VocabularyItem, VocabularyCategory, CEFRLevel, ReviewLog,
)
from test.database_test_case import IsolatedDatabaseTestCase


class RepositoryTests(IsolatedDatabaseTestCase):
    def test_diary_vocabulary_review_round_trip(self):
        diary = DiaryEntry(
            persian_text="امروز با دوستم ملاقات کردم.",
            diary_date=date(2026, 1, 1),
        )
        diary_id = DiaryRepository.create(diary)
        self.assertGreater(diary_id, 0)
        DiaryRepository.update_translation(
            diary_id=diary_id,
            translation="I met up with my friend.",
            model_name="gemma4:e2b",
            estimated_level=CEFRLevel.B1,
        )
        vocabulary_id = VocabularyRepository.create(VocabularyItem(
            diary_entry_id=diary_id,
            category=VocabularyCategory.PHRASAL_VERB,
            expression="meet up",
            meaning_fa="ملاقات کردن",
            example_en="I met up with my friend yesterday.",
            cefr_level=CEFRLevel.B1,
        ))
        self.assertGreater(vocabulary_id, 0)
        review_id = VocabularyRepository.add_review(ReviewLog(
            vocabulary_id=vocabulary_id, rating=5,
        ))
        self.assertGreater(review_id, 0)

        saved_diary = DiaryRepository.get_by_id(diary_id)
        self.assertIsNotNone(saved_diary)
        self.assertEqual(saved_diary.persian_text, diary.persian_text)
        self.assertEqual(saved_diary.english_translation, "I met up with my friend.")
        saved_vocabulary = VocabularyRepository.get_by_diary(diary_id)
        self.assertEqual(len(saved_vocabulary), 1)
        self.assertEqual(saved_vocabulary[0].expression, "meet up")
        self.assertEqual(saved_vocabulary[0].meaning_fa, "ملاقات کردن")
        with Database.get_connection() as connection:
            review = connection.execute(
                "SELECT vocabulary_id, rating FROM review_logs WHERE id = ?",
                (review_id,),
            ).fetchone()
        self.assertIsNotNone(review)
        self.assertEqual(review["vocabulary_id"], vocabulary_id)
        self.assertEqual(review["rating"], 5)

    def test_initial_profile(self):
        profile = ProfileRepository.get_profile()
        self.assertEqual(profile.current_level, CEFRLevel.A1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
