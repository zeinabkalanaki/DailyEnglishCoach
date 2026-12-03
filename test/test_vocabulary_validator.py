from src.utilities.vocabulary_validator import (
    VocabularyValidator,
)


test_cases = [

    (
        "I woke up late this morning.",
        "I woke up late this morning.",
        "wake up",
        True,
        True,
    ),

    (
        "I met up with a friend.",
        "I met up with a friend.",
        "meet up with",
        True,
        True,
    ),

    (
        "We talked about future plans.",
        "We talked about future plans.",
        "future plans",
        False,
        True,
    ),

    (
        "I gave up smoking.",
        "I gave up smoking.",
        "give up",
        True,
        True,
    ),

    (
        "I bought a carpet.",
        "I bought a carpet.",
        "car",
        False,
        False,
    ),

    (
        "I woke up late.",
        "I woke up late.",
        "give up",
        True,
        False,
    ),

    (
        "I woke up late.",
        "I gave up smoking.",
        "give up",
        True,
        False,
    ),

    (
        "She made a decision.",
        "She made a decision.",
        "make a decision",
        True,
        True,
    ),

    (
        "I was busy working.",
        "I was busy working.",
        "busy working",
        False,
        True,
    ),

    (
        "We discussed future plans.",
        "We discussed future plans.",
        "",
        False,
        False,
    ),

    (
        "I met up with a friend\n"
        "and we talked about future plans.",
        "I met up with a friend "
        "and we talked about future plans.",
        "meet up with",
        True,
        True,
    ),
]


print("=" * 60)
print("VOCABULARY VALIDATION TEST")
print("=" * 60)


for index, test_case in enumerate(
    test_cases,
    start=1,
):

    (
        english_text,
        source_sentence,
        expression,
        normalize_verb,
        expected,
    ) = test_case

    result = VocabularyValidator.is_valid(
        english_text=english_text,
        source_sentence=source_sentence,
        expression=expression,
        normalize_verb=normalize_verb,
    )

    assert result == expected, (
        f"Test {index} failed. "
        f"Expected: {expected}, "
        f"Actual: {result}"
    )

    print(
        f"[PASS] {index}: "
        f"{expression!r} -> {result}"
    )


print()
print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)

print(f"Total Tests: {len(test_cases)}")

print(
    "All vocabulary validation tests "
    "completed successfully!"
)