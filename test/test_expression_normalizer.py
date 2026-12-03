from src.utilities.expression_normalizer import (
    ExpressionNormalizer,
)


test_cases = [

    ("woke up", True, "wake up"),

    ("met up with", True, "meet up with"),

    ("gave up", True, "give up"),

    ("took a break", True, "take a break"),

    ("made a decision", True, "make a decision"),

    ("went out", True, "go out"),

    ("got along with", True, "get along with"),

    ("found out", True, "find out"),

    ("looked after", True, "look after"),

    ("turned off", True, "turn off"),

    ("woke up late", True, "wake up late"),

    ("future plans", False, "future plans"),

    ("busy working", False, "busy working"),

    ("meeting room", False, "meeting room"),

    ("running shoes", False, "running shoes"),

    ("  WAKE   UP  ", True, "wake up"),

    ("", False, ""),
]


print("=" * 60)
print("EXPRESSION NORMALIZATION TEST")
print("=" * 60)


for expression, normalize_verb, expected in test_cases:

    result = ExpressionNormalizer.normalize(
        expression=expression,
        normalize_verb=normalize_verb,
    )

    assert result == expected, (
        f"Expected: {expected}, "
        f"Actual: {result}"
    )

    print(
        f"[PASS] {expression!r} -> {result!r}"
    )


print()
print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)

print(f"Total Tests: {len(test_cases)}")
print("All normalization tests completed successfully!")