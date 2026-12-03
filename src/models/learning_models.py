
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum
from typing import Optional


class CEFRLevel(StrEnum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class VocabularyCategory(StrEnum):
    COLLOCATION = "collocation"
    IDIOM = "idiom"
    PHRASAL_VERB = "phrasal_verb"


@dataclass(slots=True)
class UserProfile:

    id: int = 1

    current_level: CEFRLevel = CEFRLevel.A1

    level_confidence: float = 0.0

    total_diaries: int = 0

    updated_at: Optional[datetime] = None


@dataclass(slots=True)
class DiaryEntry:

    persian_text: str

    diary_date: date

    id: Optional[int] = None

    english_translation: Optional[str] = None

    estimated_level: Optional[CEFRLevel] = None

    translation_model: Optional[str] = None

    created_at: Optional[datetime] = None

    updated_at: Optional[datetime] = None


@dataclass(slots=True)
class VocabularyItem:

    diary_entry_id: int

    category: VocabularyCategory

    expression: str

    meaning_fa: str

    example_en: str

    id: Optional[int] = None

    explanation_fa: Optional[str] = None

    source_sentence: Optional[str] = None

    example_fa: Optional[str] = None

    cefr_level: Optional[CEFRLevel] = None

    is_in_translation: bool = True

    created_at: Optional[datetime] = None


@dataclass(slots=True)
class ReviewLog:

    vocabulary_id: int

    rating: int

    id: Optional[int] = None

    review_date: Optional[datetime] = None

    next_review_at: Optional[datetime] = None



@dataclass(slots=True)
class TranslationResult:

    original_text: str

    translated_text: str

    model_name: str

    elapsed_time: float

    prompt_tokens: int = 0

    completion_tokens: int = 0

    # NEW
    current_level: Optional[CEFRLevel] = None

    # NEW
    target_level: Optional[CEFRLevel] = None

    # NEW
    challenge: Optional[bool] = None


@dataclass(slots=True)
class VocabularyAnalysis:

    collocations: list[VocabularyItem] = field(
        default_factory=list
    )

    idioms: list[VocabularyItem] = field(
        default_factory=list
    )

    phrasal_verbs: list[VocabularyItem] = field(
        default_factory=list
    )

    @property
    def total_count(self) -> int:

        return (
            len(self.collocations)
            + len(self.idioms)
            + len(self.phrasal_verbs)
        )


@dataclass(slots=True)
class TextDifficultyAssessment:
    """
    Represents the estimated linguistic difficulty
    of an English text.

    This assessment describes the text itself,
    not the English proficiency of the learner.
    """

    english_text: str

    estimated_level: CEFRLevel

    confidence: float

    vocabulary_level: CEFRLevel

    grammar_level: CEFRLevel

    sentence_level: CEFRLevel

    expression_level: CEFRLevel

    coherence_level: CEFRLevel

    reasoning_fa: str

    model_name: str

    elapsed_time: float

    evidence: list[str] = field(
        default_factory=list
    )

    prompt_tokens: int = 0

    completion_tokens: int = 0

    @property
    def total_tokens(self) -> int:

        return (
            self.prompt_tokens
            + self.completion_tokens
        )

    @property
    def confidence_percentage(self) -> float:

        return round(
            self.confidence * 100,
            2,
        )

    @property
    def evidence_count(self) -> int:

        return len(self.evidence)

    @property
    def dimension_levels(
        self,
    ) -> dict[str, CEFRLevel]:

        return {
            "vocabulary": self.vocabulary_level,
            "grammar": self.grammar_level,
            "sentence": self.sentence_level,
            "expression": self.expression_level,
            "coherence": self.coherence_level,
        }


@dataclass(slots=True)
class DiaryLearningResult:

    diary_entry: DiaryEntry

    translation: TranslationResult

    vocabulary: VocabularyAnalysis

    elapsed_time: float

    @property
    def diary_id(self) -> Optional[int]:

        return self.diary_entry.id

    @property
    def total_vocabulary(self) -> int:

        return self.vocabulary.total_count