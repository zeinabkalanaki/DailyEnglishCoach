from __future__ import annotations

import time

from typing import Final

from ollama import ResponseError

from httpx import (
    TimeoutException,
    NetworkError,
)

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
    TranslationServiceError,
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
    TranslationResult,
)

from src.prompts.translation_prompt import (
    TRANSLATION_SYSTEM_PROMPT,
)

from src.prompts.adaptive_translation_prompt import (
    AdaptiveTranslationPromptBuilder,
)


TRANSLATION_TEMPERATURE: Final[float] = 0.2


DEFAULT_RETRY_POLICY: Final[RetryPolicy] = RetryPolicy(
    max_attempts=2,
    initial_delay=1.0,
    backoff_factor=2.0,
    max_delay=10.0,
)


logger = get_logger("TranslationService")


class TranslationService:
    """
    Translates Persian diary entries into natural
    English with optional CEFR adaptation,
    logging, and retry support.
    """

    @staticmethod
    def translate(
        persian_text: str,
        temperature: float = TRANSLATION_TEMPERATURE,
        model_name: str = MODEL_NAME,
        *,
        current_level: CEFRLevel | None = None,
        challenge: bool = True,
        retry_policy: RetryPolicy | None = None,
    ) -> TranslationResult:

        # ======================================
        # STEP 1: INPUT VALIDATION
        # ======================================

        if not isinstance(persian_text, str):

            raise TypeError(
                "Persian diary text must be a string."
            )

        if not persian_text.strip():

            raise ValueError(
                "Persian diary text cannot be empty."
            )

        if (
            current_level is not None
            and not isinstance(current_level, CEFRLevel)
        ):

            raise TypeError(
                "current_level must be a CEFRLevel or None."
            )

        if not isinstance(challenge, bool):

            raise TypeError(
                "challenge must be a boolean."
            )

        if (
            retry_policy is not None
            and not isinstance(retry_policy, RetryPolicy)
        ):

            raise TypeError(
                "retry_policy must be a RetryPolicy or None."
            )

        persian_text = persian_text.strip()

        if retry_policy is None:

            retry_policy = DEFAULT_RETRY_POLICY

        start_time = time.perf_counter()

        # ======================================
        # STEP 2: PROMPT SELECTION
        # ======================================

        system_prompt = TRANSLATION_SYSTEM_PROMPT

        target_level: CEFRLevel | None = None

        effective_challenge: bool | None = None

        if current_level is not None:

            adaptive_prompt = (
                AdaptiveTranslationPromptBuilder.build(
                    current_level=current_level,
                    challenge=challenge,
                )
            )

            system_prompt = (
                adaptive_prompt.system_prompt
            )

            target_level = (
                adaptive_prompt.target_level
            )

            effective_challenge = (
                adaptive_prompt.challenge
            )

        # ======================================
        # STEP 3: LOGGING
        # ======================================

        logger.info(
            "Translation started | "
            "Model: %s | "
            "Input length: %d characters | "
            "Current level: %s | "
            "Target level: %s | "
            "Challenge: %s",
            model_name,
            len(persian_text),
            current_level.value
            if current_level is not None
            else "Legacy",
            target_level.value
            if target_level is not None
            else "None",
            effective_challenge,
        )

        # ======================================
        # STEP 4: EXECUTE WITH RETRY
        # ======================================

        (
            translated_text,
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        ) = RetryExecutor.execute(
            operation=lambda: (
                TranslationService._request_translation(
                    persian_text=persian_text,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    model_name=model_name,
                )
            ),
            retry_on=(
                AIConnectionError,
                AIEmptyResponseError,
            ),
            policy=retry_policy,
            operation_name="Translation",
        )

        # ======================================
        # STEP 5: RESULT CONSTRUCTION
        # ======================================

        result = TranslationResult(
            original_text=persian_text,
            translated_text=translated_text,
            model_name=model_name,
            elapsed_time=elapsed_time,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            current_level=current_level,
            target_level=target_level,
            challenge=effective_challenge,
        )

        # ======================================
        # STEP 6: COMPLETION LOGGING
        # ======================================

        total_elapsed_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Translation completed | "
            "Model: %s | "
            "Output length: %d characters | "
            "Target level: %s | "
            "Total elapsed: %.2fs",
            model_name,
            len(result.translated_text),
            target_level.value
            if target_level is not None
            else "None",
            total_elapsed_time,
        )

        return result

    @staticmethod
    def _request_translation(
        persian_text: str,
        system_prompt: str,
        temperature: float,
        model_name: str,
    ) -> tuple[str, float, int, int]:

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
                KEY_NAME_CONTENT: persian_text,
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
                temperature=temperature,
                model_name=model_name,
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

            raise TranslationServiceError(
                "Ollama could not process "
                "the translation request."
            ) from exception

        # ======================================
        # STEP 3: RESPONSE LOGGING
        # ======================================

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

        # ======================================
        # STEP 4: RESPONSE VALIDATION
        # ======================================

        if (
            not assistant_answer
            or not assistant_answer.strip()
        ):

            raise AIEmptyResponseError(
                "The AI model returned "
                "an empty translation."
            )

        return (
            assistant_answer.strip(),
            elapsed_time,
            prompt_tokens,
            completion_tokens,
        )