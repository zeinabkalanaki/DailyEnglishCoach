from __future__ import annotations

import json
import unittest

from pydantic import ValidationError

from src.models.learning_models import (
    CEFRLevel,
)

from src.schemas.text_difficulty_schema import (
    TextDifficultyAssessmentSchema,
)


class TextDifficultySchemaTests(
    unittest.TestCase
):

    LEVEL_FIELDS = (
        "estimated_level",
        "vocabulary_level",
        "grammar_level",
        "sentence_level",
        "expression_level",
        "coherence_level",
    )

    def create_valid_data(
        self,
        **overrides,
    ) -> dict:

        data = {
            "estimated_level": "B2",
            "confidence": 0.85,
            "vocabulary_level": "B2",
            "grammar_level": "B1",
            "sentence_level": "B2",
            "expression_level": "B2",
            "coherence_level": "B1",
            "reasoning_fa": (
                "متن شامل ساختارهای وابسته "
                "و عبارات نسبتاً پیشرفته است."
            ),
            "evidence": [
                "Although I was exhausted",
                "carry on working",
                "meet the deadline",
            ],
        }

        data.update(overrides)

        return data

    # ======================================
    # TEST 1: VALID DATA
    # ======================================

    def test_valid_data(self):

        result = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data()
            )
        )

        self.assertEqual(
            result.estimated_level,
            "B2",
        )

        self.assertEqual(
            result.confidence,
            0.85,
        )

        self.assertEqual(
            len(result.evidence),
            3,
        )

    # ======================================
    # TEST 2: VALID JSON
    # ======================================

    def test_valid_json(self):

        raw_json = json.dumps(
            self.create_valid_data(),
            ensure_ascii=False,
        )

        result = (
            TextDifficultyAssessmentSchema
            .model_validate_json(raw_json)
        )

        self.assertEqual(
            result.estimated_level,
            "B2",
        )

    # ======================================
    # TEST 3: ALL CEFR LEVELS
    # ======================================

    def test_all_cefr_levels(self):

        for level in CEFRLevel:

            with self.subTest(level=level):

                data = self.create_valid_data()

                for field_name in self.LEVEL_FIELDS:

                    data[field_name] = level.value

                result = (
                    TextDifficultyAssessmentSchema
                    .model_validate(data)
                )

                for field_name in self.LEVEL_FIELDS:

                    self.assertEqual(
                        getattr(
                            result,
                            field_name,
                        ),
                        level.value,
                    )

    # ======================================
    # TEST 4: INVALID CEFR LEVELS
    # ======================================

    def test_invalid_cefr_levels(self):

        invalid_levels = [
            "B3",
            "D1",
            "b2",
            "",
            None,
            2,
        ]

        for field_name in self.LEVEL_FIELDS:

            for invalid_level in invalid_levels:

                with self.subTest(
                    field=field_name,
                    value=invalid_level,
                ):

                    data = self.create_valid_data()

                    data[field_name] = invalid_level

                    with self.assertRaises(
                        ValidationError
                    ):

                        TextDifficultyAssessmentSchema \
                            .model_validate(data)

    # ======================================
    # TEST 5: CONFIDENCE BOUNDARIES
    # ======================================

    def test_confidence_boundaries(self):

        for confidence in (
            0.0,
            0.5,
            0.85,
            1.0,
        ):

            with self.subTest(
                confidence=confidence
            ):

                result = (
                    TextDifficultyAssessmentSchema
                    .model_validate(
                        self.create_valid_data(
                            confidence=confidence,
                        )
                    )
                )

                self.assertEqual(
                    result.confidence,
                    confidence,
                )

    # ======================================
    # TEST 6: CONFIDENCE OUT OF RANGE
    # ======================================

    def test_confidence_out_of_range(self):

        for confidence in (
            -0.01,
            -1.0,
            1.01,
            2.0,
        ):

            with self.subTest(
                confidence=confidence
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                confidence=confidence,
                            )
                        )

    # ======================================
    # TEST 7: INVALID CONFIDENCE TYPES
    # ======================================

    def test_invalid_confidence_types(self):

        for confidence in (
            "0.85",
            True,
            False,
            None,
            [],
        ):

            with self.subTest(
                confidence=confidence
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                confidence=confidence,
                            )
                        )

    # ======================================
    # TEST 8: NON-FINITE CONFIDENCE
    # ======================================

    def test_non_finite_confidence(self):

        for confidence in (
            float("nan"),
            float("inf"),
            float("-inf"),
        ):

            with self.subTest(
                confidence=confidence
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                confidence=confidence,
                            )
                        )

    # ======================================
    # TEST 9: MISSING REQUIRED FIELDS
    # ======================================

    def test_missing_required_fields(self):

        fields = list(
            self.create_valid_data().keys()
        )

        for field_name in fields:

            with self.subTest(
                field=field_name
            ):

                data = self.create_valid_data()

                del data[field_name]

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(data)

    # ======================================
    # TEST 10: EXTRA FIELDS
    # ======================================

    def test_extra_fields(self):

        data = self.create_valid_data(
            learner_level="C2",
            model_name="unknown",
        )

        with self.assertRaises(
            ValidationError
        ):

            TextDifficultyAssessmentSchema \
                .model_validate(data)

    # ======================================
    # TEST 11: EMPTY REASONING
    # ======================================

    def test_empty_reasoning(self):

        for reasoning in (
            "",
            "   ",
            "\n\t",
        ):

            with self.subTest(
                reasoning=reasoning
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                reasoning_fa=reasoning,
                            )
                        )

    # ======================================
    # TEST 12: REASONING NORMALIZATION
    # ======================================

    def test_reasoning_normalization(self):

        result = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data(
                    reasoning_fa=(
                        "   متن ساده است.   "
                    ),
                )
            )
        )

        self.assertEqual(
            result.reasoning_fa,
            "متن ساده است.",
        )

    # ======================================
    # TEST 13: EMPTY EVIDENCE ARRAY
    # ======================================

    def test_empty_evidence_array(self):

        result = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data(
                    evidence=[],
                )
            )
        )

        self.assertEqual(
            result.evidence,
            [],
        )

    # ======================================
    # TEST 14: MAXIMUM EVIDENCE
    # ======================================

    def test_maximum_evidence(self):

        evidence = [
            "one",
            "two",
            "three",
            "four",
            "five",
        ]

        result = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data(
                    evidence=evidence,
                )
            )
        )

        self.assertEqual(
            len(result.evidence),
            5,
        )

    # ======================================
    # TEST 15: TOO MANY EVIDENCE ITEMS
    # ======================================

    def test_too_many_evidence_items(self):

        evidence = [
            "one",
            "two",
            "three",
            "four",
            "five",
            "six",
        ]

        with self.assertRaises(
            ValidationError
        ):

            TextDifficultyAssessmentSchema \
                .model_validate(
                    self.create_valid_data(
                        evidence=evidence,
                    )
                )

    # ======================================
    # TEST 16: INVALID EVIDENCE ITEMS
    # ======================================

    def test_invalid_evidence_items(self):

        invalid_items = [
            "",
            "   ",
            "\n\t",
            None,
            123,
            True,
            {},
        ]

        for item in invalid_items:

            with self.subTest(item=item):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                evidence=[item],
                            )
                        )

    # ======================================
    # TEST 17: INVALID EVIDENCE CONTAINER
    # ======================================

    def test_invalid_evidence_container(self):

        for evidence in (
            "meet the deadline",
            None,
            {},
            ("one", "two"),
        ):

            with self.subTest(
                evidence=evidence
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                evidence=evidence,
                            )
                        )

    # ======================================
    # TEST 18: DUPLICATE EVIDENCE
    # ======================================

    def test_duplicate_evidence(self):

        test_cases = [
            [
                "meet the deadline",
                "meet the deadline",
            ],
            [
                "meet the deadline",
                "Meet the deadline",
            ],
            [
                "meet the deadline",
                "meet  the  deadline",
            ],
            [
                "meet the deadline",
                " meet the deadline ",
            ],
        ]

        for evidence in test_cases:

            with self.subTest(
                evidence=evidence
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                evidence=evidence,
                            )
                        )

    # ======================================
    # TEST 19: ORIGINAL EVIDENCE PRESERVATION
    # ======================================

    def test_original_evidence_preservation(self):

        evidence = [
            "Although I was exhausted",
            "I  woke up",
            "meet the deadline",
        ]

        result = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data(
                    evidence=evidence,
                )
            )
        )

        self.assertEqual(
            result.evidence,
            evidence,
        )

    # ======================================
    # TEST 20: MALFORMED JSON
    # ======================================

    def test_malformed_json(self):

        invalid_json_values = [
            "",
            "{",
            '{"estimated_level": "B2"',
            "This is not JSON.",
            "```json\n{}\n```",
        ]

        for raw_json in invalid_json_values:

            with self.subTest(
                raw_json=raw_json
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate_json(
                            raw_json
                        )

    # ======================================
    # TEST 21: JSON SCHEMA GENERATION
    # ======================================

    def test_json_schema_generation(self):

        schema = (
            TextDifficultyAssessmentSchema
            .model_json_schema()
        )

        properties = schema["properties"]

        expected_fields = set(
            self.create_valid_data().keys()
        )

        self.assertEqual(
            set(properties.keys()),
            expected_fields,
        )

        self.assertEqual(
            set(schema["required"]),
            expected_fields,
        )

        self.assertFalse(
            schema["additionalProperties"]
        )

        self.assertEqual(
            properties["confidence"]["minimum"],
            0.0,
        )

        self.assertEqual(
            properties["confidence"]["maximum"],
            1.0,
        )

        self.assertEqual(
            properties["evidence"]["maxItems"],
            5,
        )

        self.assertEqual(
            properties["evidence"]["items"]["minLength"],
            1,
        )

        for field_name in self.LEVEL_FIELDS:

            self.assertEqual(
                set(properties[field_name]["enum"]),
                {
                    level.value
                    for level in CEFRLevel
                },
            )

    # ======================================
    # TEST 22: JSON ROUND TRIP
    # ======================================

    def test_json_round_trip(self):

        original = (
            TextDifficultyAssessmentSchema
            .model_validate(
                self.create_valid_data()
            )
        )

        raw_json = original.model_dump_json()

        restored = (
            TextDifficultyAssessmentSchema
            .model_validate_json(raw_json)
        )

        self.assertEqual(
            original.model_dump(),
            restored.model_dump(),
        )

    # ======================================
    # TEST 23: INVALID REASONING TYPE
    # ======================================

    def test_invalid_reasoning_type(self):

        for reasoning in (
            None,
            123,
            True,
            [],
        ):

            with self.subTest(
                reasoning=reasoning
            ):

                with self.assertRaises(
                    ValidationError
                ):

                    TextDifficultyAssessmentSchema \
                        .model_validate(
                            self.create_valid_data(
                                reasoning_fa=reasoning,
                            )
                        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2,
    )