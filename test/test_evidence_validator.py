from __future__ import annotations

import unittest

from src.utilities.evidence_validator import (
    EvidenceValidator,
)


ENGLISH_TEXT = (
    "I woke up early and went to work. "
    "I started working on my new project."
)


class EvidenceValidatorTests(unittest.TestCase):

    def test_exact_evidence(self):

        self.assertTrue(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "woke up early",
            )
        )

    def test_complete_sentence(self):

        self.assertTrue(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "I woke up early and went to work.",
            )
        )

    def test_complete_text(self):

        self.assertTrue(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                ENGLISH_TEXT,
            )
        )

    def test_hallucinated_evidence(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "meet the deadline",
            )
        )

    def test_case_sensitive_matching(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "Woke up early",
            )
        )

    def test_no_verb_normalization(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "wake up early",
            )
        )

    def test_no_whitespace_normalization(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "woke  up early",
            )
        )

    def test_punctuation_preservation(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "went to work!",
            )
        )

    def test_partial_word_rejected(self):

        for evidence in (
            "art",
            "ork",
            "workingg",
        ):

            with self.subTest(evidence=evidence):

                self.assertFalse(
                    EvidenceValidator.exists(
                        ENGLISH_TEXT,
                        evidence,
                    )
                )

    def test_complete_word_accepted(self):

        self.assertTrue(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "started",
            )
        )

    def test_regex_special_characters(self):

        text = "I write C++ and use .NET."

        for evidence in (
            "C++",
            ".NET",
            "use .NET.",
        ):

            with self.subTest(evidence=evidence):

                self.assertTrue(
                    EvidenceValidator.exists(
                        text,
                        evidence,
                    )
                )

    def test_regex_wildcard_not_interpreted(self):

        self.assertFalse(
            EvidenceValidator.exists(
                ENGLISH_TEXT,
                "woke.*early",
            )
        )

    def test_quoted_evidence(self):

        text = 'She said, "Keep going."'

        self.assertTrue(
            EvidenceValidator.exists(
                text,
                '"Keep going."',
            )
        )

    def test_multiline_evidence(self):

        text = "I woke up.\nI went to work."

        self.assertTrue(
            EvidenceValidator.exists(
                text,
                "I woke up.\nI went",
            )
        )

        self.assertFalse(
            EvidenceValidator.exists(
                text,
                "I woke up. I went",
            )
        )

    def test_empty_evidence(self):

        for evidence in ("", " ", "\n\t"):

            with self.subTest(evidence=evidence):

                self.assertFalse(
                    EvidenceValidator.exists(
                        ENGLISH_TEXT,
                        evidence,
                    )
                )

    def test_empty_source(self):

        self.assertFalse(
            EvidenceValidator.exists(
                "",
                "work",
            )
        )

    def test_invalid_source_type(self):

        with self.assertRaises(TypeError):

            EvidenceValidator.exists(
                None,
                "work",
            )

    def test_invalid_evidence_type(self):

        with self.assertRaises(TypeError):

            EvidenceValidator.exists(
                ENGLISH_TEXT,
                123,
            )

    def test_get_invalid_evidence(self):

        result = (
            EvidenceValidator.get_invalid_evidence(
                ENGLISH_TEXT,
                [
                    "woke up early",
                    "meet the deadline",
                    "went to work",
                    "wake up early",
                ],
            )
        )

        self.assertEqual(
            result,
            [
                "meet the deadline",
                "wake up early",
            ],
        )

    def test_all_evidence_valid(self):

        self.assertTrue(
            EvidenceValidator.validate(
                ENGLISH_TEXT,
                [
                    "woke up early",
                    "went to work",
                    "new project",
                ],
            )
        )

    def test_mixed_evidence_rejected(self):

        self.assertFalse(
            EvidenceValidator.validate(
                ENGLISH_TEXT,
                [
                    "woke up early",
                    "meet the deadline",
                ],
            )
        )

    def test_empty_evidence_list_allowed(self):

        self.assertTrue(
            EvidenceValidator.validate(
                ENGLISH_TEXT,
                [],
            )
        )

    def test_invalid_evidence_container(self):

        with self.assertRaises(TypeError):

            EvidenceValidator.validate(
                ENGLISH_TEXT,
                "woke up early",
            )

    def test_input_list_not_modified(self):

        evidence = [
            "woke up early",
            "meet the deadline",
        ]

        original = evidence.copy()

        EvidenceValidator.get_invalid_evidence(
            ENGLISH_TEXT,
            evidence,
        )

        self.assertEqual(
            evidence,
            original,
        )

    def test_empty_source_for_collection(self):

        with self.assertRaises(ValueError):

            EvidenceValidator.validate(
                "",
                [],
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2,
    )