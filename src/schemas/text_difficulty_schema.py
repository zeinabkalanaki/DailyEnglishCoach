from __future__ import annotations

from typing import (
    Annotated,
    Literal,
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)


# ==========================================
# REUSABLE TYPES
# ==========================================

CEFRLevelValue = Literal[
    "A1",
    "A2",
    "B1",
    "B2",
    "C1",
    "C2",
]


EvidenceText = Annotated[
    str,
    StringConstraints(
        min_length=1,
    ),
]


# ==========================================
# TEXT DIFFICULTY ASSESSMENT SCHEMA
# ==========================================

class TextDifficultyAssessmentSchema(
    BaseModel
):
    """
    Validates structured JSON responses
    returned by the text difficulty
    assessment language model.
    """

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
    )

    estimated_level: CEFRLevelValue = Field(
        description=(
            "Estimated overall linguistic "
            "difficulty of the English text."
        ),
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description=(
            "Subjective model confidence "
            "between 0.0 and 1.0."
        ),
    )

    vocabulary_level: CEFRLevelValue = Field(
        description=(
            "Estimated vocabulary complexity."
        ),
    )

    grammar_level: CEFRLevelValue = Field(
        description=(
            "Estimated grammar complexity."
        ),
    )

    sentence_level: CEFRLevelValue = Field(
        description=(
            "Estimated sentence complexity."
        ),
    )

    expression_level: CEFRLevelValue = Field(
        description=(
            "Estimated complexity of collocations, "
            "idioms, and phrasal verbs."
        ),
    )

    coherence_level: CEFRLevelValue = Field(
        description=(
            "Estimated coherence and "
            "discourse complexity."
        ),
    )

    reasoning_fa: str = Field(
        min_length=1,
        description=(
            "Concise educational explanation "
            "of the assessment in Persian."
        ),
    )

    evidence: list[EvidenceText] = Field(
        max_length=5,
        description=(
            "Up to five unique, exact excerpts "
            "from the original English text."
        ),
    )

    # ======================================
    # REASONING VALIDATION
    # ======================================

    @field_validator("reasoning_fa")
    @classmethod
    def validate_reasoning(
        cls,
        value: str,
    ) -> str:

        value = value.strip()

        if not value:

            raise ValueError(
                "Assessment reasoning "
                "cannot be empty."
            )

        return value

    # ======================================
    # EVIDENCE VALIDATION
    # ======================================

    @field_validator("evidence")
    @classmethod
    def validate_evidence(
        cls,
        values: list[str],
    ) -> list[str]:

        seen: set[str] = set()

        for evidence in values:

            if not evidence.strip():

                raise ValueError(
                    "Evidence cannot contain "
                    "empty or whitespace-only items."
                )

            duplicate_key = " ".join(
                evidence.split()
            ).casefold()

            if duplicate_key in seen:

                raise ValueError(
                    "Duplicate evidence "
                    "is not allowed."
                )

            seen.add(
                duplicate_key
            )

        return values