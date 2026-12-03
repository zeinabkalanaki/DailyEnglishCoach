from __future__ import annotations

import json
import unittest

from unittest.mock import patch

from src.core.logging_config import (
    configure_logging,
)

from src.core.retry import (
    RetryPolicy,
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

from src.services.text_difficulty_service import (
    TextDifficultyAssessmentService,
    ASSESSMENT_TEMPERATURE,
)

from src.core.exceptions import (
    AIEvidenceValidationError,
)

# ==========================================
# TEST CONFIGURATION
# ==========================================

CHAT_PATH = (
    "src.services.text_difficulty_service.chat"
)


ENGLISH_TEXT = (
    "Although I was exhausted, "
    "I decided to carry on working "
    "because I wanted to meet the deadline."
)


MODEL_NAME = "gemma4:e2b"


TEST_RETRY_POLICY = RetryPolicy(
    max_attempts=1,
    initial_delay=0.0,
    backoff_factor=2.0,
    max_delay=0.0,
)


VALID_RESPONSE = {
    "estimated_level": "B2",
    "confidence": 0.85,
    "vocabulary_level": "B2",
    "grammar_level": "B1",
    "sentence_level": "B2",
    "expression_level": "B2",
    "coherence_level": "B1",
    "reasoning_fa": (
        "متن شامل جمله‌های وابسته، "
        "عبارت‌های چندکلمه‌ای و "
        "ساختارهای نسبتاً پیشرفته است."
    ),
    "evidence": [
        "Although I was exhausted",
        "carry on working",
        "meet the deadline",
    ],
}


MOCK_RESPONSE = (
    json.dumps(
        VALID_RESPONSE,
        ensure_ascii=False,
    ),
    1.25,
    1500,
    250,
)


# ==========================================
# TEST CLASS
# ==========================================

class TextDifficultyServiceTests(
    unittest.TestCase
):

    # ======================================
    # TEST 1: SUCCESSFUL ASSESSMENT
    # ======================================

    def test_successful_assessment(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    model_name=MODEL_NAME,
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertIsInstance(
            result,
            TextDifficultyAssessment,
        )

        self.assertEqual(
            result.english_text,
            ENGLISH_TEXT,
        )

        self.assertEqual(
            result.estimated_level,
            CEFRLevel.B2,
        )

        self.assertEqual(
            result.confidence,
            0.85,
        )

        self.assertEqual(
            result.confidence_percentage,
            85.0,
        )

        mock_chat.assert_called_once()

    # ======================================
    # TEST 2: DIMENSION MAPPING
    # ======================================

    def test_dimension_mapping(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ):

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertEqual(
            result.dimension_levels,
            {
                "vocabulary": CEFRLevel.B2,
                "grammar": CEFRLevel.B1,
                "sentence": CEFRLevel.B2,
                "expression": CEFRLevel.B2,
                "coherence": CEFRLevel.B1,
            },
        )

        for level in result.dimension_levels.values():

            self.assertIsInstance(
                level,
                CEFRLevel,
            )

    # ======================================
    # TEST 3: PERFORMANCE METADATA
    # ======================================

    def test_performance_metadata(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ):

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    model_name=MODEL_NAME,
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertEqual(
            result.model_name,
            MODEL_NAME,
        )

        self.assertEqual(
            result.elapsed_time,
            1.25,
        )

        self.assertEqual(
            result.prompt_tokens,
            1500,
        )

        self.assertEqual(
            result.completion_tokens,
            250,
        )

        self.assertEqual(
            result.total_tokens,
            1750,
        )

    # ======================================
    # TEST 4: EVIDENCE AND REASONING
    # ======================================

    def test_evidence_and_reasoning(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ):

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertEqual(
            result.evidence,
            VALID_RESPONSE["evidence"],
        )

        self.assertEqual(
            result.evidence_count,
            3,
        )

        self.assertEqual(
            result.reasoning_fa,
            VALID_RESPONSE["reasoning_fa"],
        )

    # ======================================
    # TEST 5: STRUCTURED OUTPUT CONFIGURATION
    # ======================================

    def test_structured_output_configuration(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            TextDifficultyAssessmentService.assess(
                english_text=ENGLISH_TEXT,
                model_name=MODEL_NAME,
                retry_policy=TEST_RETRY_POLICY,
            )

        arguments = mock_chat.call_args.kwargs

        self.assertEqual(
            arguments["response_format"],
            TextDifficultyAssessmentSchema
            .model_json_schema(),
        )

        self.assertEqual(
            arguments["temperature"],
            ASSESSMENT_TEMPERATURE,
        )

        self.assertEqual(
            arguments["model_name"],
            MODEL_NAME,
        )

        self.assertFalse(
            arguments["think"]
        )

    # ======================================
    # TEST 6: PROMPT AND MESSAGE CONSTRUCTION
    # ======================================

    def test_prompt_and_message_construction(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            TextDifficultyAssessmentService.assess(
                english_text=ENGLISH_TEXT,
                retry_policy=TEST_RETRY_POLICY,
            )

        messages = (
            mock_chat.call_args.kwargs["messages"]
        )

        self.assertEqual(
            len(messages),
            2,
        )

        self.assertEqual(
            messages[0]["role"],
            "system",
        )

        self.assertEqual(
            messages[0]["content"],
            TextDifficultyAssessmentPromptBuilder
            .build(),
        )

        self.assertEqual(
            messages[1]["role"],
            "user",
        )

        self.assertEqual(
            messages[1]["content"],
            ENGLISH_TEXT,
        )

    # ======================================
    # TEST 7: INVALID INPUT TYPES
    # ======================================

    def test_invalid_input_types(self):

        with patch(CHAT_PATH) as mock_chat:

            for invalid_input in (
                None,
                123,
                True,
                [],
                {},
            ):

                with self.subTest(
                    value=invalid_input
                ):

                    with self.assertRaises(
                        TypeError
                    ):

                        TextDifficultyAssessmentService.assess(
                            english_text=invalid_input,
                        )

            mock_chat.assert_not_called()

    # ======================================
    # TEST 8: EMPTY INPUT
    # ======================================

    def test_empty_input(self):

        with patch(CHAT_PATH) as mock_chat:

            for invalid_input in (
                "",
                "   ",
                "\n\t",
            ):

                with self.subTest(
                    value=invalid_input
                ):

                    with self.assertRaises(
                        ValueError
                    ):

                        TextDifficultyAssessmentService.assess(
                            english_text=invalid_input,
                        )

            mock_chat.assert_not_called()

    # ======================================
    # TEST 9: INPUT NORMALIZATION
    # ======================================

    def test_input_normalization(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=(
                        f"   {ENGLISH_TEXT}\n"
                    ),
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertEqual(
            result.english_text,
            ENGLISH_TEXT,
        )

        self.assertEqual(
            mock_chat.call_args.kwargs[
                "messages"
            ][1]["content"],
            ENGLISH_TEXT,
        )

    # ======================================
    # TEST 10: DEFENSIVE EVIDENCE COPY
    # ======================================

    def test_defensive_evidence_copy(self):

        schema = (
            TextDifficultyAssessmentSchema
            .model_validate(VALID_RESPONSE)
        )

        result = (
            TextDifficultyAssessmentService
            ._map_assessment(
                english_text=ENGLISH_TEXT,
                assessment=schema,
                model_name=MODEL_NAME,
                elapsed_time=1.25,
                prompt_tokens=1500,
                completion_tokens=250,
            )
        )

        self.assertIsNot(
            result.evidence,
            schema.evidence,
        )

        result.evidence.append(
            "New test evidence"
        )

        self.assertEqual(
            len(schema.evidence),
            3,
        )

        self.assertEqual(
            len(result.evidence),
            4,
        )

    # ======================================
    # TEST 11: INVALID RETRY POLICY
    # ======================================

    def test_invalid_retry_policy(self):

        with patch(CHAT_PATH) as mock_chat:

            with self.assertRaises(
                TypeError
            ):

                TextDifficultyAssessmentService.assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy="invalid",
                )

            mock_chat.assert_not_called()

    # ======================================
    # TEST 12: CUSTOM MODEL AND TEMPERATURE
    # ======================================

    def test_custom_model_and_temperature(self):

        with patch(
            CHAT_PATH,
            return_value=MOCK_RESPONSE,
        ) as mock_chat:

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    model_name="gemma4:e4b",
                    temperature=0.3,
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        arguments = mock_chat.call_args.kwargs

        self.assertEqual(
            arguments["model_name"],
            "gemma4:e4b",
        )

        self.assertEqual(
            arguments["temperature"],
            0.3,
        )

        self.assertEqual(
            result.model_name,
            "gemma4:e4b",
        )

    # ======================================
    # TEST 13: INVALID EVIDENCE REJECTED
    # ======================================

    def test_invalid_evidence_rejected(self):

        invalid_response = {
            **VALID_RESPONSE,
            "evidence": [
                "carry on working",
                "break the ice",
            ],
        }

        mock_response = (
            json.dumps(invalid_response),
            1.25,
            1500,
            250,
        )

        with patch(
            CHAT_PATH,
            return_value=mock_response,
        ) as mock_chat:

            with self.assertRaises(
                AIEvidenceValidationError
            ):

                TextDifficultyAssessmentService.assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy=TEST_RETRY_POLICY,
                )

            mock_chat.assert_called_once()

    # ======================================
    # TEST 14: RECOVERY AFTER INVALID EVIDENCE
    # ======================================

    def test_invalid_evidence_recovery(self):

        invalid_response = {
            **VALID_RESPONSE,
            "evidence": [
                "break the ice",
            ],
        }

        invalid_mock = (
            json.dumps(invalid_response),
            1.0,
            1500,
            100,
        )

        retry_policy = RetryPolicy(
            max_attempts=2,
            initial_delay=0.0,
            max_delay=0.0,
        )

        with patch(
            CHAT_PATH,
            side_effect=[
                invalid_mock,
                MOCK_RESPONSE,
            ],
        ) as mock_chat:

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy=retry_policy,
                )
            )

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

        self.assertEqual(
            result.evidence,
            VALID_RESPONSE["evidence"],
        )

    # ======================================
    # TEST 15: INVALID EVIDENCE EXHAUSTED
    # ======================================

    def test_invalid_evidence_exhausted(self):

        invalid_response = {
            **VALID_RESPONSE,
            "evidence": [
                "break the ice",
            ],
        }

        invalid_mock = (
            json.dumps(invalid_response),
            1.0,
            1500,
            100,
        )

        retry_policy = RetryPolicy(
            max_attempts=2,
            initial_delay=0.0,
            max_delay=0.0,
        )

        with patch(
            CHAT_PATH,
            return_value=invalid_mock,
        ) as mock_chat:

            with self.assertRaises(
                AIEvidenceValidationError
            ):

                TextDifficultyAssessmentService.assess(
                    english_text=ENGLISH_TEXT,
                    retry_policy=retry_policy,
                )

        self.assertEqual(
            mock_chat.call_count,
            2,
        )

    # ======================================
    # TEST 16: VALID EMPTY EVIDENCE
    # ======================================

    def test_valid_empty_evidence(self):

        response = {
            **VALID_RESPONSE,
            "confidence": 0.2,
            "reasoning_fa": (
                "شواهد زبانی برای ارزیابی "
                "دقیق کافی نیست."
            ),
            "evidence": [],
        }

        mock_response = (
            json.dumps(
                response,
                ensure_ascii=False,
            ),
            1.25,
            1500,
            250,
        )

        with patch(
            CHAT_PATH,
            return_value=mock_response,
        ) as mock_chat:

            result = (
                TextDifficultyAssessmentService
                .assess(
                    english_text="Yes.",
                    retry_policy=TEST_RETRY_POLICY,
                )
            )

        self.assertEqual(
            result.evidence_count,
            0,
        )

        mock_chat.assert_called_once()

    # ======================================
    # TEST 17: INVALID EVIDENCE NOT LOGGED
    # ======================================

    def test_invalid_evidence_not_logged(self):

        private_evidence = (
            "PRIVATE_EVIDENCE_TEST_12345"
        )

        response = {
            **VALID_RESPONSE,
            "evidence": [
                private_evidence,
            ],
        }

        mock_response = (
            json.dumps(response),
            1.25,
            1500,
            250,
        )

        with patch(
            CHAT_PATH,
            return_value=mock_response,
        ):

            with self.assertLogs(
                "DailyEnglishCoach",
                level="WARNING",
            ) as captured_logs:

                with self.assertRaises(
                    AIEvidenceValidationError
                ):

                    TextDifficultyAssessmentService.assess(
                        english_text=ENGLISH_TEXT,
                        retry_policy=TEST_RETRY_POLICY,
                    )

        log_output = "\n".join(
            captured_logs.output
        )

        self.assertNotIn(
            private_evidence,
            log_output,
        )

        self.assertIn(
            "Invalid evidence count: 1",
            log_output,
        )
# ==========================================
# TEST EXECUTION
# ==========================================

if __name__ == "__main__":

    configure_logging()

    unittest.main(
        verbosity=2,
    )