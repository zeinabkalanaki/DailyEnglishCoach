from __future__ import annotations

import re


class EvidenceValidator:
    """
    Validates whether assessment evidence
    exists exactly in the original English text.

    Unlike vocabulary validation, evidence
    must preserve its original linguistic form.
    """

    @staticmethod
    def exists(
        english_text: str,
        evidence: str,
    ) -> bool:

        if not isinstance(english_text, str):

            raise TypeError(
                "English text must be a string."
            )

        if not isinstance(evidence, str):

            raise TypeError(
                "Evidence must be a string."
            )

        if not english_text.strip():

            return False

        if not evidence.strip():

            return False

        # Preserve the exact evidence text.
        pattern = re.escape(evidence)

        # Prevent partial word matching.
        if re.match(r"\w", evidence[0]):

            pattern = r"(?<!\w)" + pattern

        if re.match(r"\w", evidence[-1]):

            pattern += r"(?!\w)"

        return re.search(
            pattern,
            english_text,
        ) is not None

    @staticmethod
    def get_invalid_evidence(
        english_text: str,
        evidence_items: list[str],
    ) -> list[str]:

        if not isinstance(english_text, str):

            raise TypeError(
                "English text must be a string."
            )

        if not english_text.strip():

            raise ValueError(
                "English text cannot be empty."
            )

        if not isinstance(evidence_items, list):

            raise TypeError(
                "Evidence items must be a list."
            )

        return [
            evidence
            for evidence in evidence_items
            if not EvidenceValidator.exists(
                english_text=english_text,
                evidence=evidence,
            )
        ]

    @staticmethod
    def validate(
        english_text: str,
        evidence_items: list[str],
    ) -> bool:

        invalid_evidence = (
            EvidenceValidator.get_invalid_evidence(
                english_text=english_text,
                evidence_items=evidence_items,
            )
        )

        return not invalid_evidence