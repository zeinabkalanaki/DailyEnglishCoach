from __future__ import annotations

import json
import unittest

from unittest.mock import patch

from httpx import (
    ReadTimeout,
    ConnectError,
)

from ollama import ResponseError

from src.core.exceptions import (
    AIConnectionError,
    AIEmptyResponseError,
    AIStructuredOutputError,
    TextDifficultyAssessmentServiceError,
)

from src.core.logging_config import (
    configure_logging,
)

from src.core.retry import RetryPolicy

from src.models.learning_models import CEFRLevel

from src.services.text_difficulty_service import (
    TextDifficultyAssessmentService,
)

from test_text_difficulty_service import (
    ENGLISH_TEXT,
    VALID_RESPONSE,
    MOCK_RESPONSE,
    CHAT_PATH,
)


# ==========================================
# TEST CONFIGURATION
# ==========================================

RETRY_POLICY = RetryPolicy(
    max_attempts=2,
    initial_delay=0.0,
    backoff_factor=2.0,
    max_delay=0.0,
)

NO_RETRY_POLICY = RetryPolicy(
    max_attempts=1,
    initial_delay=0.0,
    max_delay=0.0,
)

EMPTY_RESPONSE = (
    "",
    1.0,
    1500,
    0,
)

INVALID_JSON_RESPONSE = (
    "{ invalid json",
    1.0,
    1500,
    10,
)


# ==========================================
# RELIABILITY TESTS
# ==========================================

class TextDifficultyReliabilityTests(
    unittest.TestCase
):

    # ======================================
    # HELPER METHOD
    # ======================================

    def assess(
        self,
        english_text: str = ENGLISH_TEXT,
        retry_policy: RetryPolicy = RETRY_POLICY,
    ):

        return TextDifficultyAssessmentService.assess(
            english_text=english_text,
            retry_policy=retry_policy,
        )

    # ======================================
    # TEST 1: CONNECTION ERROR RECOVERY
    # ======================================

    def test_connection_error_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                ConnectionError(
                    "Ollama is unavailable."
                ),
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 2: CONNECTION ERROR EXHAUSTED
    # ======================================

    def test_connection_error_exhausted(self):

        original_error = ConnectionError(
            "Ollama is unavailable."
        )

        with patch(
            CHAT_PATH,
            side_effect=original_error,
        ) as mock_chat:

            with self.assertRaises(
                AIConnectionError
            ) as context:

                self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertIs(
            context.exception.__cause__,
            original_error,
        )

    # ======================================
    # TEST 3: TIMEOUT RECOVERY
    # ======================================

    def test_timeout_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                ReadTimeout(
                    "Request timed out."
                ),
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 4: NETWORK ERROR RECOVERY
    # ======================================

    def test_network_error_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                ConnectError(
                    "Network connection failed."
                ),
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 5: EMPTY RESPONSE RECOVERY
    # ======================================

    def test_empty_response_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                EMPTY_RESPONSE,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 6: EMPTY RESPONSE EXHAUSTED
    # ======================================

    def test_empty_response_exhausted(self):

        with patch(
            CHAT_PATH,
            return_value=EMPTY_RESPONSE,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

    # ======================================
    # TEST 7: NONE RESPONSE
    # ======================================

    def test_none_response(self):

        response = (
            None,
            1.0,
            1500,
            0,
        )

        with patch(
            CHAT_PATH,
            return_value=response,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                self.assess(
                    retry_policy=NO_RETRY_POLICY,
                )

        mock_chat.assert_called_once()

    # ======================================
    # TEST 8: WHITESPACE RESPONSE
    # ======================================

    def test_whitespace_response(self):

        response = (
            " \n\t ",
            1.0,
            1500,
            0,
        )

        with patch(
            CHAT_PATH,
            return_value=response,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                self.assess(
                    retry_policy=NO_RETRY_POLICY,
                )

        mock_chat.assert_called_once()

    # ======================================
    # TEST 9: INVALID JSON RECOVERY
    # ======================================

    def test_invalid_json_recovery(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                INVALID_JSON_RESPONSE,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 10: INVALID JSON EXHAUSTED
    # ======================================

    def test_invalid_json_exhausted(self):

        with patch(
            CHAT_PATH,
            return_value=INVALID_JSON_RESPONSE,
        ) as mock_chat:

            with self.assertRaises(
                AIStructuredOutputError
            ):

                self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

    # ======================================
    # TEST 11: INVALID SCHEMA RECOVERY
    # ======================================

    def test_invalid_schema_recovery(self):

        invalid_response = {
            **VALID_RESPONSE,
            "estimated_level": "B3",
        }

        invalid_mock = (
            json.dumps(invalid_response),
            1.0,
            1500,
            100,
        )

        with patch(
            CHAT_PATH,
            side_effect=[
                invalid_mock,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

    # ======================================
    # TEST 12: INVALID SCHEMA EXHAUSTED
    # ======================================

    def test_invalid_schema_exhausted(self):

        invalid_response = {
            **VALID_RESPONSE,
            "confidence": 1.5,
        }

        invalid_mock = (
            json.dumps(invalid_response),
            1.0,
            1500,
            100,
        )

        with patch(
            CHAT_PATH,
            return_value=invalid_mock,
        ) as mock_chat:

            with self.assertRaises(
                AIStructuredOutputError
            ):

                self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

    # ======================================
    # TEST 13: MODEL NOT FOUND
    # ======================================

    def test_model_not_found_no_retry(self):

        original_error = ResponseError(
            "Model not found.",
            status_code=404,
        )

        with patch(
            CHAT_PATH,
            side_effect=original_error,
        ) as mock_chat:

            with self.assertRaises(
                TextDifficultyAssessmentServiceError
            ) as context:

                self.assess()

        mock_chat.assert_called_once()

        self.assertIs(
            context.exception.__cause__,
            original_error,
        )

    # ======================================
    # TEST 14: PROGRAMMING ERROR
    # ======================================

    def test_programming_error_no_retry(self):

        with patch(
            CHAT_PATH,
            side_effect=TypeError(
                "Unexpected programming error."
            ),
        ) as mock_chat:

            with self.assertRaises(TypeError):

                self.assess()

        mock_chat.assert_called_once()

    # ======================================
    # TEST 15: INVALID INPUT
    # ======================================

    def test_invalid_input_no_ai_call(self):

        invalid_inputs = (
            (None, TypeError),
            (123, TypeError),
            ("", ValueError),
            (" \n\t ", ValueError),
        )

        for value, expected_error in invalid_inputs:

            with self.subTest(value=value):

                with patch(
                    CHAT_PATH,
                ) as mock_chat:

                    with self.assertRaises(
                        expected_error
                    ):

                        self.assess(
                            english_text=value,
                        )

                    mock_chat.assert_not_called()

    # ======================================
    # TEST 16: RETRY DISABLED
    # ======================================

    def test_retry_disabled(self):

        with patch(
            CHAT_PATH,
            return_value=EMPTY_RESPONSE,
        ) as mock_chat:

            with self.assertRaises(
                AIEmptyResponseError
            ):

                self.assess(
                    retry_policy=NO_RETRY_POLICY,
                )

        mock_chat.assert_called_once()

    # ======================================
    # TEST 17: METADATA AFTER RETRY
    # ======================================

    def test_metadata_after_retry(self):

        with patch(
            CHAT_PATH,
            side_effect=[
                EMPTY_RESPONSE,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = self.assess()

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.elapsed_time,
            MOCK_RESPONSE[1],
        )

        self.assertEqual(
            result.prompt_tokens,
            MOCK_RESPONSE[2],
        )

        self.assertEqual(
            result.completion_tokens,
            MOCK_RESPONSE[3],
        )

        self.assertEqual(
            result.total_tokens,
            MOCK_RESPONSE[2] + MOCK_RESPONSE[3],
        )

        self.assertEqual(
            result.evidence,
            VALID_RESPONSE["evidence"],
        )

    # ======================================
    # TEST 18: PRIVATE TEXT NOT LOGGED
    # ======================================

    def test_private_text_not_logged(self):

        private_text = (
            "PRIVATE_DIARY_CONTENT_987654321"
        )

        english_text = (
            ENGLISH_TEXT
            + "\n"
            + private_text
        )

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ):

            with self.assertLogs(
                "DailyEnglishCoach",
                level="INFO",
            ) as captured_logs:

                self.assess(
                    english_text=english_text,
                )

        log_output = "\n".join(
            captured_logs.output
        )

        self.assertNotIn(
            private_text,
            log_output,
        )

    # ======================================
    # TEST 19: INVALID AI OUTPUT NOT LOGGED
    # ======================================

    def test_invalid_ai_output_not_logged(self):

        private_output = (
            "PRIVATE_AI_OUTPUT_123456789"
        )

        response = (
            private_output,
            1.0,
            1500,
            100,
        )

        with patch(
            CHAT_PATH,
            return_value=response,
        ):

            with self.assertLogs(
                "DailyEnglishCoach",
                level="WARNING",
            ) as captured_logs:

                with self.assertRaises(
                    AIStructuredOutputError
                ):

                    self.assess(
                        retry_policy=NO_RETRY_POLICY,
                    )

        log_output = "\n".join(
            captured_logs.output
        )

        self.assertNotIn(
            private_output,
            log_output,
        )


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":

    configure_logging()

    unittest.main(
        verbosity=2,
    )