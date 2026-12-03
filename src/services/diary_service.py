from __future__ import annotations

import time

from datetime import date
from typing import Callable

from dt_ollama import MODEL_NAME

from src.database.db_context import Database

from src.database.diary_repository import (
    DiaryRepository,
)

from src.database.vocabulary_repository import (
    VocabularyRepository,
)

from src.models.learning_models import (
    DiaryEntry,
    DiaryLearningResult,
)

from src.services.profile_service import (
    ProfileService,
)

from src.services.translation_service import (
    TranslationService,
)

from src.services.vocabulary_service import (
    VocabularyService,
)


class DiaryService:

    @staticmethod
    def process(
        persian_text: str,
        diary_date: date | None = None,
        *,
        challenge: bool = True,
        model_name: str = MODEL_NAME,
        on_progress: Callable[[str], None] | None = None,
    ) -> DiaryLearningResult:

        if not isinstance(persian_text, str):

            raise TypeError(
                "Persian text must be a string."
            )

        persian_text = persian_text.strip()

        if not persian_text:

            raise ValueError(
                "Persian text cannot be empty."
            )

        if diary_date is None:

            diary_date = date.today()

        start_time = time.perf_counter()

        # ======================================
        # STEP 1: GET LEARNER PROFILE
        # ======================================

        profile = ProfileService.get_profile()

        # ======================================
        # STEP 2: TRANSLATION
        # ======================================

        if on_progress:

            on_progress(
                "در حال ترجمه خاطرات به انگلیسی..."
            )

        translation = TranslationService.translate(
            persian_text=persian_text,
            current_level=profile.current_level,
            challenge=challenge,
            model_name=model_name,
        )

        # ======================================
        # STEP 3: VOCABULARY ANALYSIS
        # ======================================

        if on_progress:

            on_progress(
                "در حال استخراج و آموزش عبارات انگلیسی..."
            )

        vocabulary = VocabularyService.analyze(
            english_text=translation.translated_text,
            diary_entry_id=0,
            model_name=model_name,
        )

        # ======================================
        # STEP 4: CREATE DIARY ENTITY
        # ======================================

        entry = DiaryEntry(
            persian_text=persian_text,
            diary_date=diary_date,
            english_translation=(
                translation.translated_text
            ),
            translation_model=translation.model_name,
            estimated_level=None,
        )

        # ======================================
        # STEP 5: SAVE ALL DATA
        # ======================================

        if on_progress:

            on_progress(
                "در حال ذخیره اطلاعات در دیتابیس..."
            )

        with Database.get_connection() as connection:

            diary_id = DiaryRepository.create(
                entry=entry,
                connection=connection,
            )

            entry.id = diary_id

            all_items = [
                *vocabulary.collocations,
                *vocabulary.idioms,
                *vocabulary.phrasal_verbs,
            ]

            for item in all_items:

                item.diary_entry_id = diary_id

                item.id = VocabularyRepository.create(
                    item=item,
                    connection=connection,
                )

        # ======================================
        # STEP 6: RETURN RESULT
        # ======================================

        elapsed_time = (
            time.perf_counter() - start_time
        )

        return DiaryLearningResult(
            diary_entry=entry,
            translation=translation,
            vocabulary=vocabulary,
            elapsed_time=elapsed_time,
        )