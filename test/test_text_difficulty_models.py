from __future__ import annotations

import unittest

from dataclasses import asdict

from src.models.learning_models import (
    CEFRLevel,
    TextDifficultyAssessment,
)


ENGLISH_TEXT = (
    "Although I was exhausted, "
    "I decided to carry on working "
    "because I wanted to meet the deadline."
)


class TextDifficultyModelTests(
    unittest.TestCase
):

    def create_assessment(
        self,
        **overrides,
    ) -> TextDifficultyAssessment:

        data = {
            "english_text": ENGLISH_TEXT,
            "estimated_level": CEFRLevel.B2,
            "confidence": 0.85,
            "vocabulary_level": CEFRLevel.B2,
            "grammar_level": CEFRLevel.B1,
            "sentence_level": CEFRLevel.B2,
            "expression_level": CEFRLevel.B2,
            "coherence_level": CEFRLevel.B1,
            "reasoning_fa": (
                "متن شامل ساختارهای وابسته "
                "و عبارات نسبتاً پیشرفته است."
            ),
            "model_name": "gemma4:e2b",
            "elapsed_time": 12.5,
        }

        data.update(overrides)

        return TextDifficultyAssessment(
            **data
        )

    # ======================================
    # TEST 1: MODEL CREATION
    # ======================================

    def test_model_creation(self):

        assessment = self.create_assessment()

        self.assertEqual(
            assessment.english_text,
            ENGLISH_TEXT,
        )

        self.assertEqual(
            assessment.estimated_level,
            CEFRLevel.B2,
        )

        self.assertEqual(
            assessment.confidence,
            0.85,
        )

        self.assertEqual(
            assessment.model_name,
            "gemma4:e2b",
        )

    # ======================================
    # TEST 2: DEFAULT VALUES
    # ======================================

    def test_default_values(self):

        assessment = self.create_assessment()

        self.assertEqual(
            assessment.evidence,
            [],
        )

        self.assertEqual(
            assessment.prompt_tokens,
            0,
        )

        self.assertEqual(
            assessment.completion_tokens,
            0,
        )

        self.assertEqual(
            assessment.total_tokens,
            0,
        )

        self.assertEqual(
            assessment.evidence_count,
            0,
        )

    # ======================================
    # TEST 3: TOTAL TOKENS
    # ======================================

    def test_total_tokens(self):

        assessment = self.create_assessment(
            prompt_tokens=850,
            completion_tokens=180,
        )

        self.assertEqual(
            assessment.total_tokens,
            1030,
        )

    # ======================================
    # TEST 4: CONFIDENCE PERCENTAGE
    # ======================================

    def test_confidence_percentage(self):

        test_cases = [
            (0.0, 0.0),
            (0.5, 50.0),
            (0.85, 85.0),
            (0.87654, 87.65),
            (1.0, 100.0),
        ]

        for confidence, expected in test_cases:

            with self.subTest(
                confidence=confidence
            ):

                assessment = (
                    self.create_assessment(
                        confidence=confidence,
                    )
                )

                self.assertAlmostEqual(
                    assessment.confidence_percentage,
                    expected,
                )

    # ======================================
    # TEST 5: EVIDENCE COUNT
    # ======================================

    def test_evidence_count(self):

        assessment = self.create_assessment(
            evidence=[
                "Although I was exhausted",
                "carry on working",
                "meet the deadline",
            ],
        )

        self.assertEqual(
            assessment.evidence_count,
            3,
        )

    # ======================================
    # TEST 6: INDEPENDENT EVIDENCE LISTS
    # ======================================

    def test_independent_evidence_lists(self):

        first = self.create_assessment()

        second = self.create_assessment()

        first.evidence.append(
            "carry on working"
        )

        self.assertEqual(
            first.evidence_count,
            1,
        )

        self.assertEqual(
            second.evidence_count,
            0,
        )

        self.assertIsNot(
            first.evidence,
            second.evidence,
        )

    # ======================================
    # TEST 7: DIMENSION LEVELS
    # ======================================

    def test_dimension_levels(self):

        assessment = self.create_assessment()

        expected = {
            "vocabulary": CEFRLevel.B2,
            "grammar": CEFRLevel.B1,
            "sentence": CEFRLevel.B2,
            "expression": CEFRLevel.B2,
            "coherence": CEFRLevel.B1,
        }

        self.assertEqual(
            assessment.dimension_levels,
            expected,
        )

        self.assertEqual(
            len(assessment.dimension_levels),
            5,
        )

    # ======================================
    # TEST 8: ALL CEFR LEVELS
    # ======================================

    def test_all_cefr_levels(self):

        for level in CEFRLevel:

            with self.subTest(level=level):

                assessment = (
                    self.create_assessment(
                        estimated_level=level,
                        vocabulary_level=level,
                        grammar_level=level,
                        sentence_level=level,
                        expression_level=level,
                        coherence_level=level,
                    )
                )

                self.assertEqual(
                    assessment.estimated_level,
                    level,
                )

                for dimension_level in (
                    assessment.dimension_levels.values()
                ):

                    self.assertEqual(
                        dimension_level,
                        level,
                    )

    # ======================================
    # TEST 9: DATACLASS SERIALIZATION
    # ======================================

    def test_dataclass_serialization(self):

        assessment = self.create_assessment(
            evidence=[
                "meet the deadline"
            ],
            prompt_tokens=850,
            completion_tokens=180,
        )

        data = asdict(assessment)

        self.assertIsInstance(
            data,
            dict,
        )

        self.assertEqual(
            data["estimated_level"],
            CEFRLevel.B2,
        )

        self.assertEqual(
            data["confidence"],
            0.85,
        )

        self.assertEqual(
            data["evidence"],
            ["meet the deadline"],
        )

        self.assertNotIn(
            "total_tokens",
            data,
        )

        self.assertNotIn(
            "confidence_percentage",
            data,
        )

        self.assertNotIn(
            "dimension_levels",
            data,
        )

    # ======================================
    # TEST 10: COMPUTED PROPERTY UPDATE
    # ======================================

    def test_computed_property_update(self):

        assessment = self.create_assessment(
            prompt_tokens=100,
            completion_tokens=50,
        )

        self.assertEqual(
            assessment.total_tokens,
            150,
        )

        assessment.completion_tokens = 80

        self.assertEqual(
            assessment.total_tokens,
            180,
        )

        assessment.confidence = 0.95

        self.assertEqual(
            assessment.confidence_percentage,
            95.0,
        )

    # ======================================
    # TEST 11: SLOTS BEHAVIOR
    # ======================================

    def test_slots_behavior(self):

        assessment = self.create_assessment()

        self.assertFalse(
            hasattr(
                assessment,
                "__dict__",
            )
        )

        with self.assertRaises(
            AttributeError
        ):

            assessment.unknown_property = True

    # ======================================
    # TEST 12: DIMENSION MAPPING ISOLATION
    # ======================================

    def test_dimension_mapping_isolation(self):

        assessment = self.create_assessment()

        dimensions = assessment.dimension_levels

        dimensions["grammar"] = CEFRLevel.C2

        self.assertEqual(
            assessment.grammar_level,
            CEFRLevel.B1,
        )

        self.assertEqual(
            assessment.dimension_levels["grammar"],
            CEFRLevel.B1,
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2,
    )