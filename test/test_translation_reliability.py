from __future__ import annotations

import unittest

from unittest.mock import patch

from ollama import ResponseError

from httpx import ReadTimeout

from src.core.exceptions import (
    AIConnectionError,
    AIEmptyResponseError,
    TranslationServiceError,
)

from src.core.logging_config import (
    configure_logging,
)

from src.core.retry import (
    RetryPolicy,
)

from src.models.learning_models import (
    CEFRLevel,
)

from src.services.translation_service import (
    TranslationService,
)


CHAT_PATH = "src.services.translation_service.chat"

PERSIAN_TEXT = "امروز به سر کار رفتم."

ENGLISH_TEXT = "I went to work today."


MOCK_RESPONSE = (
    ENGLISH_TEXT,
    1.25,
    100,
    20,
)


EMPTY_RESPONSE = (
    None,
    1.0,
    100,
    0,
)


TEST_RETRY_POLICY = RetryPolicy(
    max_attempts=2,
    initial_delay=0,
    backoff_factor=2,
    max_delay=0,
)


class TranslationReliabilityTests(
    unittest.TestCase
):

    # ======================================
    # TEST 1: SUCCESS ON FIRST ATTEMPT
    # ======================================

    def test_first_attempt_success(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            result = TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                retry_policy=TEST_RETRY_POLICY,
            )

            self.assertEqual(
                result.translated_text,
                ENGLISH_TEXT,
            )

            mock_chat.assert_called_once()

    # ======================================
    # TEST 2: RECOVERY FROM EMPTY RESPONSE
    # ======================================

    def test_empty_response_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                EMPTY_RESPONSE,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                retry_policy=TEST_RETRY_POLICY,
            )

            self.assertEqual(
                result.translated_text,
                ENGLISH_TEXT,
            )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

    # ======================================
    # TEST 3: EMPTY RESPONSE EXHAUSTED
    # ======================================

    def test_empty_response_exhausted(self):

        with patch(
            CHAT_PATH,
            return_value=EMPTY_RESPONSE,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

    # ======================================
    # TEST 4: CONNECTION ERROR RECOVERY
    # ======================================

    def test_connection_error_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                ConnectionError(
                    "Simulated connection failure."
                ),
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                retry_policy=TEST_RETRY_POLICY,
            )

            self.assertEqual(
                result.translated_text,
                ENGLISH_TEXT,
            )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

    # ======================================
    # TEST 5: CONNECTION ERROR EXHAUSTED
    # ======================================

    def test_connection_error_exhausted(self):

        with patch(
            CHAT_PATH,
            side_effect=ConnectionError(
                "Ollama unavailable."
            ),
        ) as mock_chat:

            with self.assertRaises(
                AIConnectionError
            ) as context:

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

            self.assertIsInstance(
                context.exception.__cause__,
                ConnectionError,
            )

    # ======================================
    # TEST 6: TIMEOUT RECOVERY
    # ======================================

    def test_timeout_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                ReadTimeout(
                    "Simulated timeout."
                ),
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                retry_policy=TEST_RETRY_POLICY,
            )

            self.assertEqual(
                result.translated_text,
                ENGLISH_TEXT,
            )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

    # ======================================
    # TEST 7: MODEL NOT FOUND
    # ======================================

    def test_model_not_found_no_retry(self):

        with patch(
            CHAT_PATH,
            side_effect=ResponseError(
                "Model not found.",
                status_code=404,
            ),
        ) as mock_chat:

            with self.assertRaises(
                TranslationServiceError
            ):

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )

            mock_chat.assert_called_once()

    # ======================================
    # TEST 8: INVALID INPUT
    # ======================================

    def test_invalid_input_no_retry(self):

        with patch(CHAT_PATH) as mock_chat:

            with self.assertRaises(ValueError):

                TranslationService.translate(
                    persian_text="   ",
                    retry_policy=TEST_RETRY_POLICY,
                )

            mock_chat.assert_not_called()

    # ======================================
    # TEST 9: UNEXPECTED PROGRAMMING ERROR
    # ======================================

    def test_programming_error_no_retry(self):

        with patch(
            CHAT_PATH,
            side_effect=TypeError(
                "Unexpected programming error."
            ),
        ) as mock_chat:

            with self.assertRaises(TypeError):

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )

            mock_chat.assert_called_once()

    # ======================================
    # TEST 10: ADAPTIVE METADATA AFTER RETRY
    # ======================================

    def test_adaptive_metadata_after_retry(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                EMPTY_RESPONSE,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                current_level=CEFRLevel.B1,
                challenge=True,
                retry_policy=TEST_RETRY_POLICY,
            )

            self.assertEqual(
                result.current_level,
                CEFRLevel.B1,
            )

            self.assertEqual(
                result.target_level,
                CEFRLevel.B2,
            )

            self.assertTrue(
                result.challenge
            )

            self.assertEqual(
                result.translated_text,
                ENGLISH_TEXT,
            )

            self.assertEqual(
                mock_chat.call_count,
                2,
            )

            self.assertEqual(
                mock_chat.call_args_list[0],
                mock_chat.call_args_list[1],
            )

    # ======================================
    # TEST 11: RETRY DISABLED
    # ======================================

    def test_retry_disabled(self):

        with patch(
            CHAT_PATH,
            return_value=EMPTY_RESPONSE,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy=RetryPolicy(
                        max_attempts=1,
                    ),
                )

            mock_chat.assert_called_once()

    # ======================================
    # TEST 12: LOG PRIVACY
    # ======================================

    def test_private_text_not_logged(self):

        private_text = (
            "این یک متن خصوصی آزمایشی است."
        )

        private_translation = (
            "This is a private test diary."
        )

        with patch(
            CHAT_PATH,
            return_value=(
                private_translation,
                1.0,
                100,
                20,
            ),
        ):

            with self.assertLogs(
                "DailyEnglishCoach",
                level="INFO",
            ) as captured_logs:

                TranslationService.translate(
                    persian_text=private_text,
                    retry_policy=TEST_RETRY_POLICY,
                )

        log_output = "\n".join(
            captured_logs.output
        )

        self.assertNotIn(
            private_text,
            log_output,
        )

        self.assertNotIn(
            private_translation,
            log_output,
        )

        self.assertIn(
            "Translation completed",
            log_output,
        )

    # ======================================
    # TEST 13: INVALID RETRY POLICY TYPE
    # ======================================

    def test_invalid_retry_policy(self):

        with patch(CHAT_PATH) as mock_chat:

            with self.assertRaises(TypeError):

                TranslationService.translate(
                    persian_text=PERSIAN_TEXT,
                    retry_policy="invalid",
                )

            mock_chat.assert_not_called()


if __name__ == "__main__":

    configure_logging()

    unittest.main(
        verbosity=2,
    )