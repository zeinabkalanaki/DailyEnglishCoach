
from datetime import date

from src.models.learning_models import (
    DiaryEntry,
    VocabularyItem,
    VocabularyCategory,
    CEFRLevel,
    VocabularyAnalysis,
)


diary = DiaryEntry(
    persian_text="امروز با دوستم ملاقات کردم.",
    diary_date=date.today(),
    english_translation="I met up with my friend.",
    estimated_level=CEFRLevel.B1,
)


vocabulary = VocabularyItem(
    diary_entry_id=1,
    category=VocabularyCategory.PHRASAL_VERB,
    expression="meet up",
    meaning_fa="ملاقات کردن",
    example_en="I met up with my friend yesterday.",
    cefr_level=CEFRLevel.B1,
)


analysis = VocabularyAnalysis(
    phrasal_verbs=[vocabulary]
)


print("Diary:", diary)

print("Vocabulary:", vocabulary)

print("Total expressions:", analysis.total_count)
