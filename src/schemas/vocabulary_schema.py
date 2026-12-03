from __future__ import annotations

from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class VocabularyItemSchema(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        strict=True,
    )

    expression: str = Field(
        min_length=1,
        description="Expression in its dictionary or base form.",
    )

    meaning_fa: str = Field(
        min_length=1,
        description="Natural Persian meaning.",
    )

    explanation_fa: str = Field(
        min_length=1,
        description="Educational explanation in Persian.",
    )

    source_sentence: str = Field(
        min_length=1,
        description="Complete original sentence from the input.",
    )

    example_en: str = Field(
        min_length=1,
        description="A new English example sentence.",
    )

    example_fa: str = Field(
        min_length=1,
        description="Persian translation of the example.",
    )

    cefr_level: Literal[
        "A1",
        "A2",
        "B1",
        "B2",
        "C1",
        "C2",
    ]

    is_in_translation: Literal[True]


class VocabularyAnalysisSchema(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    collocations: list[VocabularyItemSchema] = Field(
        max_length=5,
    )

    idioms: list[VocabularyItemSchema] = Field(
        max_length=5,
    )

    phrasal_verbs: list[VocabularyItemSchema] = Field(
        max_length=5,
    )