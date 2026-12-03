
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Final, Mapping

from src.models.learning_models import (
    CEFRLevel,
)


@dataclass(frozen=True, slots=True)
class CEFRDescriptor:

    level: CEFRLevel

    title: str

    description: str

    vocabulary: str

    grammar: str

    sentence_structure: str

    collocations: str

    idioms: str

    phrasal_verbs: str

    writing_style: str

    example: str

    def to_prompt(self) -> str:

        return "\n".join(
            [
                f"Target CEFR level: {self.level.value}",
                f"Level title: {self.title}",
                f"Description: {self.description}",
                f"Vocabulary: {self.vocabulary}",
                f"Grammar: {self.grammar}",
                f"Sentence structure: "
                f"{self.sentence_structure}",
                f"Collocations: {self.collocations}",
                f"Idioms: {self.idioms}",
                f"Phrasal verbs: {self.phrasal_verbs}",
                f"Writing style: {self.writing_style}",
            ]
        )


CEFR_DESCRIPTORS: Final[
    Mapping[CEFRLevel, CEFRDescriptor]
] = MappingProxyType({

    # ======================================
    # A1 - BEGINNER
    # ======================================

    CEFRLevel.A1: CEFRDescriptor(

        level=CEFRLevel.A1,

        title="Beginner",

        description=(
            "Use basic English for familiar "
            "everyday situations."
        ),

        vocabulary=(
            "Use common, concrete, high-frequency "
            "words and familiar everyday vocabulary."
        ),

        grammar=(
            "Prefer basic verb forms, simple present "
            "and simple past where appropriate, "
            "basic pronouns, and simple connectors."
        ),

        sentence_structure=(
            "Prefer short, clear sentences with "
            "simple grammatical structures."
        ),

        collocations=(
            "Use basic natural combinations such as "
            "have breakfast, go home, and go to work."
        ),

        idioms=(
            "Generally avoid figurative idioms."
        ),

        phrasal_verbs=(
            "Use simple and familiar phrasal verbs "
            "when natural, such as get up and sit down."
        ),

        writing_style=(
            "Simple, direct, clear, and natural."
        ),

        example=(
            "I got up early. I went to work."
        ),
    ),

    # ======================================
    # A2 - ELEMENTARY
    # ======================================

    CEFRLevel.A2: CEFRDescriptor(

        level=CEFRLevel.A2,

        title="Elementary",

        description=(
            "Use accessible English for routine "
            "activities and everyday experiences."
        ),

        vocabulary=(
            "Use familiar vocabulary related to "
            "daily life, work, family, and hobbies."
        ),

        grammar=(
            "Use common present, past, and future "
            "forms, basic modal verbs, comparatives, "
            "and simple conjunctions."
        ),

        sentence_structure=(
            "Use simple and compound sentences "
            "with clear connections."
        ),

        collocations=(
            "Use common combinations such as "
            "take a break and spend time."
        ),

        idioms=(
            "Use only very familiar and easily "
            "understood idioms when appropriate."
        ),

        phrasal_verbs=(
            "Use common everyday phrasal verbs "
            "such as wake up, turn off, and look for."
        ),

        writing_style=(
            "Clear, accessible, and conversational."
        ),

        example=(
            "I woke up early and got ready for work."
        ),
    ),

    # ======================================
    # B1 - INTERMEDIATE
    # ======================================

    CEFRLevel.B1: CEFRDescriptor(

        level=CEFRLevel.B1,

        title="Intermediate",

        description=(
            "Use connected English to describe "
            "experiences, plans, feelings, and opinions."
        ),

        vocabulary=(
            "Use varied everyday vocabulary and "
            "common abstract expressions."
        ),

        grammar=(
            "Use a wider range of tenses, present "
            "perfect, common conditionals, relative "
            "clauses, and modal verbs when appropriate."
        ),

        sentence_structure=(
            "Use connected sentences with common "
            "subordinate clauses and linking words."
        ),

        collocations=(
            "Use natural combinations such as "
            "make progress, make a decision, "
            "and take responsibility."
        ),

        idioms=(
            "Use familiar idioms when they naturally "
            "express the original meaning."
        ),

        phrasal_verbs=(
            "Use common phrasal verbs such as "
            "carry on, find out, and give up."
        ),

        writing_style=(
            "Natural, coherent, and conversational "
            "with moderate linguistic variety."
        ),

        example=(
            "Although I was tired, I decided "
            "to carry on working."
        ),
    ),

    # ======================================
    # B2 - UPPER INTERMEDIATE
    # ======================================

    CEFRLevel.B2: CEFRDescriptor(

        level=CEFRLevel.B2,

        title="Upper Intermediate",

        description=(
            "Use clear and detailed English with "
            "greater flexibility and precision."
        ),

        vocabulary=(
            "Use varied vocabulary, precise word "
            "choices, and common abstract expressions."
        ),

        grammar=(
            "Use a broad range of tenses, passive "
            "structures, conditionals, relative clauses, "
            "and modal expressions as appropriate."
        ),

        sentence_structure=(
            "Use varied compound and complex sentences "
            "with natural transitions."
        ),

        collocations=(
            "Use combinations such as meet a deadline, "
            "overcome obstacles, and make an effort."
        ),

        idioms=(
            "Use common figurative expressions "
            "naturally without forcing them."
        ),

        phrasal_verbs=(
            "Use varied phrasal verbs such as "
            "come up with, put off, and work out."
        ),

        writing_style=(
            "Fluent, coherent, detailed, and natural."
        ),

        example=(
            "Despite feeling exhausted, I managed "
            "to meet the deadline."
        ),
    ),

    # ======================================
    # C1 - ADVANCED
    # ======================================

    CEFRLevel.C1: CEFRDescriptor(

        level=CEFRLevel.C1,

        title="Advanced",

        description=(
            "Use flexible, precise, and sophisticated "
            "English appropriate to the context."
        ),

        vocabulary=(
            "Use a broad lexical range, precise "
            "synonyms, and nuanced expressions."
        ),

        grammar=(
            "Use advanced grammatical structures, "
            "including inversion, cleft sentences, "
            "and complex modality when natural."
        ),

        sentence_structure=(
            "Use varied and flexible sentence "
            "structures with strong cohesion."
        ),

        collocations=(
            "Use precise combinations such as "
            "pose a challenge and draw a conclusion."
        ),

        idioms=(
            "Use contextually appropriate idiomatic "
            "language with sensitivity to register."
        ),

        phrasal_verbs=(
            "Use a broad range of natural phrasal "
            "verbs, including less basic expressions."
        ),

        writing_style=(
            "Fluent, nuanced, coherent, and precise "
            "without unnecessary formality."
        ),

        example=(
            "Despite mounting pressure, I remained "
            "determined to see the project through."
        ),
    ),

    # ======================================
    # C2 - PROFICIENT
    # ======================================

    CEFRLevel.C2: CEFRDescriptor(

        level=CEFRLevel.C2,

        title="Proficient",

        description=(
            "Use highly flexible, precise, and "
            "context-sensitive English."
        ),

        vocabulary=(
            "Use a wide lexical repertoire with "
            "accurate shades of meaning and register."
        ),

        grammar=(
            "Use grammatical structures flexibly "
            "and accurately according to meaning "
            "and communicative purpose."
        ),

        sentence_structure=(
            "Use sophisticated structures where useful, "
            "while preserving clarity and naturalness."
        ),

        collocations=(
            "Use precise and contextually appropriate "
            "lexical combinations."
        ),

        idioms=(
            "Use nuanced idiomatic expressions only "
            "when they fit the intended meaning."
        ),

        phrasal_verbs=(
            "Use a wide range of phrasal verbs "
            "with accurate meaning and register."
        ),

        writing_style=(
            "Natural, expressive, precise, and "
            "appropriate to the original tone."
        ),

        example=(
            "Rather than succumb to fatigue, "
            "I persevered until the task was complete."
        ),
    ),

})


def get_cefr_descriptor(
    level: CEFRLevel,
) -> CEFRDescriptor:

    if not isinstance(level, CEFRLevel):

        raise TypeError(
            "level must be a CEFRLevel."
        )

    return CEFR_DESCRIPTORS[level]
