
from __future__ import annotations

import time

from typing import Final

from pydantic import ValidationError

from ollama import ResponseError

from dt_lm import (
    ROLE_SYSTEM,
    ROLE_USER,
    KEY_NAME_ROLE,
    KEY_NAME_CONTENT,
)

from dt_ollama import (
    chat,
    MODEL_NAME,
)

from src.core.exceptions import (
    AIConnectionError,
    AIEmptyResponseError,
    AIStructuredOutputError,
    VocabularyServiceError,
)

from src.core.logging_config import (
    get_logger,
)

from src.core.retry import (
    RetryPolicy,
    RetryExecutor,
)

from src.models.learning_models import (
    CEFRLevel,
    VocabularyCategory,
    VocabularyItem,
    VocabularyAnalysis,
)

from src.prompts.vocabulary_prompt import (
    VOCABULARY_SYSTEM_PROMPT,
)

from src.schemas.vocabulary_schema import (
    VocabularyAnalysisSchema,
    VocabularyItemSchema,
)

from src.utilities.expression_normalizer import (
    ExpressionNormalizer,
)

from src.utilities.vocabulary_validator import (
    VocabularyValidator,
)


VOCABULARY_TEMPERATURE: Final[float] = 0.1


DEFAULT_RETRY_POLICY: Final[RetryPolicy] = RetryPolicy(
    max_attempts=2,
    initial_delay=1.0,
    backoff_factor=2.0,
    max_delay=10.0,
)


logger = get_logger("VocabularyService")


class VocabularyService:

    @staticmethod
    def analyze(
        english_text: str,
        diary_entry_id: int,
        temperature: float = VOCABULARY_TEMPERATURE,
        model_name: str = MODEL_NAME,
        retry_policy: RetryPolicy | None = None,
    ) -> VocabularyAnalysis:

        if not english_text or not english_text.strip():
            raise ValueError(
                "English text cannot be empty."
            )

        if retry_policy is None:
            retry_policy = DEFAULT_RETRY_POLICY

        english_text = english_text.strip()

        start_time = time.perf_counter()

        logger.info(
            "Vocabulary analysis started | "
            "Model: %s | "
            "Input length: %d characters",
            model_name,
            len(english_text),
        )

        validated_response = RetryExecutor.execute(
            operation=lambda: (
                VocabularyService._request_analysis(
                    english_text=english_text,
                    temperature=temperature,
                    model_name=model_name,
                )
            ),
            retry_on=(
                AIEmptyResponseError,
                AIStructuredOutputError,
            ),
            policy=retry_policy,
            operation_name="VocabularyAnalysis",
        )

        result = VocabularyService._map_analysis(
            analysis=validated_response,
            diary_entry_id=diary_entry_id,
            english_text=english_text,
        )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Vocabulary analysis completed | "
            "Collocations: %d | "
            "Idioms: %d | "
            "Phrasal verbs: %d | "
            "Total expressions: %d | "
            "Total elapsed: %.2fs",
            len(result.collocations),
            len(result.idioms),
            len(result.phrasal_verbs),
            result.total_count,
            elapsed_time,
        )

        return result

    @staticmethod
    def _request_analysis(
        english_text: str,
        temperature: float,
        model_name: str,
    ) -> VocabularyAnalysisSchema:

        messages = [
            {
                KEY_NAME_ROLE: ROLE_SYSTEM,
                KEY_NAME_CONTENT:
                    VOCABULARY_SYSTEM_PROMPT,
            },
            {
                KEY_NAME_ROLE: ROLE_USER,
                KEY_NAME_CONTENT: english_text,
            },
        ]

        try:

            (
                assistant_answer,
                elapsed_time,
                prompt_tokens,
                completion_tokens,
            ) = chat(
                messages=messages,
                think=False,
                model_name=model_name,
                temperature=temperature,
                response_format=(
                    VocabularyAnalysisSchema
                    .model_json_schema()
                ),
            )

        except ConnectionError as exception:

            raise AIConnectionError(
                "Unable to connect to Ollama."
            ) from exception

        except ResponseError as exception:

            logger.error(
                "Ollama response error | Status: %s",
                exception.status_code,
            )

            raise VocabularyServiceError(
                "Ollama could not process "
                "the vocabulary request."
            ) from exception

        logger.info(
            "AI response received | "
            "Model: %s | "
            "Elapsed: %.2fs | "
            "Prompt tokens: %d | "
            "Completion tokens: %d",
            model_name,
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        )

        if not assistant_answer or not assistant_answer.strip():

            raise AIEmptyResponseError(
                "The AI model returned an empty "
                "vocabulary analysis."
            )

        try:

            return (
                VocabularyAnalysisSchema
                .model_validate_json(
                    assistant_answer
                )
            )

        except ValidationError as exception:

            logger.warning(
                "Structured output validation failed | "
                "Validation errors: %d",
                exception.error_count(),
            )

            raise AIStructuredOutputError(
                "The AI model returned an invalid "
                "vocabulary analysis structure."
            ) from exception

    @staticmethod
    def _map_analysis(
        analysis: VocabularyAnalysisSchema,
        diary_entry_id: int,
        english_text: str,
    ) -> VocabularyAnalysis:

        seen_expressions: set[str] = set()

        phrasal_verbs = VocabularyService._map_items(
            items=analysis.phrasal_verbs,
            category=VocabularyCategory.PHRASAL_VERB,
            diary_entry_id=diary_entry_id,
            english_text=english_text,
            seen_expressions=seen_expressions,
        )

        idioms = VocabularyService._map_items(
            items=analysis.idioms,
            category=VocabularyCategory.IDIOM,
            diary_entry_id=diary_entry_id,
            english_text=english_text,
            seen_expressions=seen_expressions,
        )

        collocations = VocabularyService._map_items(
            items=analysis.collocations,
            category=VocabularyCategory.COLLOCATION,
            diary_entry_id=diary_entry_id,
            english_text=english_text,
            seen_expressions=seen_expressions,
        )

        return VocabularyAnalysis(
            collocations=collocations,
            idioms=idioms,
            phrasal_verbs=phrasal_verbs,
        )

    @staticmethod
    def _map_items(
        items: list[VocabularyItemSchema],
        category: VocabularyCategory,
        diary_entry_id: int,
        english_text: str,
        seen_expressions: set[str],
    ) -> list[VocabularyItem]:

        vocabulary_items: list[VocabularyItem] = []

        invalid_count = 0

        duplicate_count = 0

        for item in items:

            normalize_verb = (
                category
                == VocabularyCategory.PHRASAL_VERB
            )

            if not VocabularyValidator.is_valid(
                english_text=english_text,
                source_sentence=item.source_sentence,
                expression=item.expression,
                normalize_verb=normalize_verb,
            ):

                invalid_count += 1

                continue

            expression = ExpressionNormalizer.normalize(
                expression=item.expression,
                normalize_verb=normalize_verb,
            )

            duplicate_key = ExpressionNormalizer.clean(
                expression
            )

            original_key = ExpressionNormalizer.clean(
                item.expression
            )

            if (
                duplicate_key in seen_expressions
                or original_key in seen_expressions
            ):

                duplicate_count += 1

                continue

            vocabulary_item = VocabularyItem(
                diary_entry_id=diary_entry_id,
                category=category,
                expression=expression,
                meaning_fa=item.meaning_fa,
                explanation_fa=item.explanation_fa,
                source_sentence=item.source_sentence,
                example_en=item.example_en,
                example_fa=item.example_fa,
                cefr_level=CEFRLevel(item.cefr_level),
                is_in_translation=True,
            )

            vocabulary_items.append(
                vocabulary_item
            )

            seen_expressions.add(
                duplicate_key
            )

            seen_expressions.add(
                original_key
            )

        if invalid_count:

            logger.warning(
                "Invalid expressions rejected | "
                "Category: %s | Count: %d",
                category.value,
                invalid_count,
            )

        if duplicate_count:

            logger.info(
                "Duplicate expressions rejected | "
                "Category: %s | Count: %d",
                category.value,
                duplicate_count,
            )

        logger.debug(
            "Category mapping completed | "
            "Category: %s | "
            "Received: %d | "
            "Accepted: %d | "
            "Invalid: %d | "
            "Duplicates: %d",
            category.value,
            len(items),
            len(vocabulary_items),
            invalid_count,
            duplicate_count,
        )

        return vocabulary_items
