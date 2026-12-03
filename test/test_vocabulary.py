import time

from src.services.vocabulary_service import (
    VocabularyService,
)

from src.core.logging_config import (
    configure_logging,
)

configure_logging()

english_text = """
I woke up late this morning.
I was busy working on my new project until late last night.
In the afternoon, I met up with a friend
and we talked about future plans.
""".strip()


print("=" * 60)
print("ENGLISH TEXT")
print("=" * 60)

print(english_text)


start_time = time.perf_counter()


result = VocabularyService.analyze(
    english_text=english_text,
    diary_entry_id=1,
    model_name="gemma4:e2b",
)


elapsed_time = time.perf_counter() - start_time


def print_items(title, items):

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)

    if not items:
        print("No expressions found.")
        return

    for index, item in enumerate(items, start=1):

        print()
        print(f"Item: {index}")
        print(f"Expression: {item.expression}")
        print(f"Category: {item.category.value}")
        print(f"Meaning: {item.meaning_fa}")
        print(f"Explanation: {item.explanation_fa}")
        print(f"CEFR Level: {item.cefr_level.value}")
        print(f"Source: {item.source_sentence}")
        print(f"Example: {item.example_en}")
        print(f"Example Translation: {item.example_fa}")
        print(f"In Translation: {item.is_in_translation}")
        print("-" * 60)


print_items(
    "COLLOCATIONS",
    result.collocations,
)


print_items(
    "IDIOMS",
    result.idioms,
)


print_items(
    "PHRASAL VERBS",
    result.phrasal_verbs,
)


print()
print("=" * 60)
print("ANALYSIS SUMMARY")
print("=" * 60)

print(f"Collocations: {len(result.collocations)}")
print(f"Idioms: {len(result.idioms)}")
print(f"Phrasal Verbs: {len(result.phrasal_verbs)}")
print(f"Total Expressions: {result.total_count}")
print(f"Elapsed Time: {elapsed_time:.2f} seconds")

print()
print("Vocabulary analysis completed successfully!")