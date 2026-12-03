from src.schemas.vocabulary_schema import (
    VocabularyAnalysisSchema,
    VocabularyItemSchema,
)

from src.services.vocabulary_service import (
    VocabularyService,
)


english_text = (
    "I woke up late this morning. "
    "I met up with a friend."
)


def create_item(
    expression: str,
    source_sentence: str,
) -> VocabularyItemSchema:

    return VocabularyItemSchema(
        expression=expression,
        meaning_fa="معنی آزمایشی",
        explanation_fa="توضیح آزمایشی",
        source_sentence=source_sentence,
        example_en="This is a test example.",
        example_fa="این یک مثال آزمایشی است.",
        cefr_level="B1",
        is_in_translation=True,
    )


analysis = VocabularyAnalysisSchema(

    collocations=[
        create_item(
            "woke up late",
            "I woke up late this morning.",
        ),
        create_item(
            "met up with",
            "I met up with a friend.",
        ),
    ],

    idioms=[
        create_item(
            "met up with",
            "I met up with a friend.",
        ),
        create_item(
            "break the ice",
            "I met up with a friend.",
        ),
    ],

    phrasal_verbs=[
        create_item(
            "woke up",
            "I woke up late this morning.",
        ),
        create_item(
            "met up with",
            "I met up with a friend.",
        ),
        create_item(
            "wake up",
            "I woke up late this morning.",
        ),
    ],
)


result = VocabularyService._map_analysis(
    analysis=analysis,
    diary_entry_id=1,
    english_text=english_text,
)


assert len(result.collocations) == 1

assert len(result.idioms) == 0

assert len(result.phrasal_verbs) == 2

assert result.total_count == 3


assert [
    item.expression
    for item in result.phrasal_verbs
] == [
    "wake up",
    "meet up with",
]


print("=" * 60)
print("VOCABULARY MAPPING TEST")
print("=" * 60)

for item in result.collocations:
    print(f"Collocation: {item.expression}")

for item in result.idioms:
    print(f"Idiom: {item.expression}")

for item in result.phrasal_verbs:
    print(f"Phrasal Verb: {item.expression}")

print()
print(f"Total Expressions: {result.total_count}")

print(
    "All vocabulary mapping tests "
    "completed successfully!"
)