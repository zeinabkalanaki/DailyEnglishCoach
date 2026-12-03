from __future__ import annotations

import time

from typing import Final

from ollama import ResponseError

from httpx import (
    TimeoutException,
    NetworkError,
)

from pydantic import ValidationError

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
    AIEvidenceValidationError,
    TextDifficultyAssessmentServiceError,
)

from src.utilities.evidence_validator import (
    EvidenceValidator,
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
    TextDifficultyAssessment,
)

from src.prompts.text_difficulty_prompt import (
    TextDifficultyAssessmentPromptBuilder,
)

from src.schemas.text_difficulty_schema import (
    TextDifficultyAssessmentSchema,
)


# ==========================================
# SERVICE CONFIGURATION
# ==========================================

ASSESSMENT_TEMPERATURE: Final[float] = 0.1


DEFAULT_RETRY_POLICY: Final[RetryPolicy] = RetryPolicy(
    max_attempts=2,
    initial_delay=1.0,
    backoff_factor=2.0,
    max_delay=10.0,
)


logger = get_logger(
    "TextDifficultyAssessmentService"
)


# ==========================================
# TEXT DIFFICULTY ASSESSMENT SERVICE
# ==========================================

class TextDifficultyAssessmentService:
    """
    Estimates the linguistic difficulty of
    English text using CEFR-based assessment.

    This service assesses the text itself,
    not the English proficiency of its author.
    """

    @staticmethod
    def assess(
        english_text: str,
        temperature: float = ASSESSMENT_TEMPERATURE,
        model_name: str = MODEL_NAME,
        *,
        retry_policy: RetryPolicy | None = None,
    ) -> TextDifficultyAssessment:

        # ======================================
        # STEP 1: INPUT VALIDATION
        # ======================================

        if not isinstance(english_text, str):

            raise TypeError(
                "English text must be a string."
            )

        if not english_text.strip():

            raise ValueError(
                "English text cannot be empty."
            )

        if (
            retry_policy is not None
            and not isinstance(
                retry_policy,
                RetryPolicy,
            )
        ):

            raise TypeError(
                "retry_policy must be "
                "a RetryPolicy or None."
            )

        english_text = english_text.strip()

        if retry_policy is None:

            retry_policy = DEFAULT_RETRY_POLICY

        start_time = time.perf_counter()

        # ======================================
        # STEP 2: PROMPT CONSTRUCTION
        # ======================================

        system_prompt = (
            TextDifficultyAssessmentPromptBuilder
            .build()
        )

        # ======================================
        # STEP 3: START LOGGING
        # ======================================

        logger.info(
            "Text difficulty assessment started | "
            "Model: %s | "
            "Input length: %d characters | "
            "System prompt length: %d characters",
            model_name,
            len(english_text),
            len(system_prompt),
        )

        # ======================================
        # STEP 4: EXECUTE WITH RETRY
        # ======================================

        (
            validated_response,
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        ) = RetryExecutor.execute(
            operation=lambda: (
                TextDifficultyAssessmentService
                ._request_assessment(
                    english_text=english_text,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    model_name=model_name,
                )
            ),
            retry_on=(
                AIConnectionError,
                AIEmptyResponseError,
                AIStructuredOutputError,
                AIEvidenceValidationError,
            ),
            policy=retry_policy,
            operation_name="TextDifficultyAssessment",
        )

        # ======================================
        # STEP 5: DOMAIN MODEL MAPPING
        # ======================================

        result = (
            TextDifficultyAssessmentService
            ._map_assessment(
                english_text=english_text,
                assessment=validated_response,
                model_name=model_name,
                elapsed_time=elapsed_time,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
            )
        )

        # ======================================
        # STEP 6: COMPLETION LOGGING
        # ======================================

        total_elapsed_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Text difficulty assessment completed | "
            "Model: %s | "
            "Estimated level: %s | "
            "Confidence: %.2f | "
            "Evidence count: %d | "
            "Total tokens: %d | "
            "Total elapsed: %.2fs",
            result.model_name,
            result.estimated_level.value,
            result.confidence,
            result.evidence_count,
            result.total_tokens,
            total_elapsed_time,
        )

        return result

    # ==========================================
    # REQUEST ASSESSMENT
    # ==========================================

    @staticmethod
    def _request_assessment(
        english_text: str,
        system_prompt: str,
        temperature: float,
        model_name: str,
    ) -> tuple[
        TextDifficultyAssessmentSchema,
        float,
        int,
        int,
    ]:

        # ======================================
        # STEP 1: MESSAGE CONSTRUCTION
        # ======================================

        messages = [
            {
                KEY_NAME_ROLE: ROLE_SYSTEM,
                KEY_NAME_CONTENT: system_prompt,
            },
            {
                KEY_NAME_ROLE: ROLE_USER,
                KEY_NAME_CONTENT: english_text,
            },
        ]

        # ======================================
        # STEP 2: AI MODEL EXECUTION
        # ======================================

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
                    TextDifficultyAssessmentSchema
                    .model_json_schema()
                ),
            )

        except (
            ConnectionError,
            TimeoutError,
            TimeoutException,
            NetworkError,
        ) as exception:

            raise AIConnectionError(
                "Unable to communicate with Ollama."
            ) from exception

        except ResponseError as exception:

            logger.error(
                "Ollama response error | Status: %s",
                exception.status_code,
            )

            raise TextDifficultyAssessmentServiceError(
                "Ollama could not process "
                "the text difficulty assessment request."
            ) from exception

        # ======================================
        # STEP 3: RESPONSE LOGGING
        # ======================================

        logger.info(
            "AI assessment response received | "
            "Model: %s | "
            "Elapsed: %.2fs | "
            "Prompt tokens: %d | "
            "Completion tokens: %d",
            model_name,
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        )

        # ======================================
        # STEP 4: EMPTY RESPONSE VALIDATION
        # ======================================

        if (
            not assistant_answer
            or not assistant_answer.strip()
        ):

            raise AIEmptyResponseError(
                "The AI model returned an empty "
                "text difficulty assessment."
            )

        # ======================================
        # STEP 5: STRUCTURED OUTPUT VALIDATION
        # ======================================

        try:

            validated_response = (
                TextDifficultyAssessmentSchema
                .model_validate_json(
                    assistant_answer
                )
            )

        except ValidationError as exception:

            logger.warning(
                "Assessment structured output "
                "validation failed | "
                "Validation errors: %d",
                exception.error_count(),
            )

            raise AIStructuredOutputError(
                "The AI model returned an invalid "
                "text difficulty assessment structure."
            ) from exception

        # ======================================
        # STEP 6: EVIDENCE VALIDATION
        # ======================================

        invalid_evidence = (
            EvidenceValidator.get_invalid_evidence(
                english_text=english_text,
                evidence_items=validated_response.evidence,
            )
        )

        if invalid_evidence:

            logger.warning(
                "Assessment evidence validation failed | "
                "Invalid evidence count: %d | "
                "Total evidence count: %d",
                len(invalid_evidence),
                len(validated_response.evidence),
            )

            raise AIEvidenceValidationError(
                "The AI model returned evidence "
                "that does not exist in the original text."
            )

        logger.debug(
            "Assessment evidence validation succeeded | "
            "Evidence count: %d",
            len(validated_response.evidence),
        )

        # ======================================
        # STEP 7: RETURN VALIDATED RESPONSE
        # ======================================

        return (
            validated_response,
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        )

    # ==========================================
    # DOMAIN MODEL MAPPING
    # ==========================================

    @staticmethod
    def _map_assessment(
        english_text: str,
        assessment: TextDifficultyAssessmentSchema,
        model_name: str,
        elapsed_time: float,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> TextDifficultyAssessment:

        return TextDifficultyAssessment(
            english_text=english_text,

            estimated_level=CEFRLevel(
                assessment.estimated_level
            ),

            confidence=assessment.confidence,

            vocabulary_level=CEFRLevel(
                assessment.vocabulary_level
            ),

            grammar_level=CEFRLevel(
                assessment.grammar_level
            ),

            sentence_level=CEFRLevel(
                assessment.sentence_level
            ),

            expression_level=CEFRLevel(
                assessment.expression_level
            ),

            coherence_level=CEFRLevel(
                assessment.coherence_level
            ),

            reasoning_fa=assessment.reasoning_fa,

            evidence=list(
                assessment.evidence
            ),

            model_name=model_name,

            elapsed_time=elapsed_time,

            prompt_tokens=prompt_tokens,

            completion_tokens=completion_tokens,
        )