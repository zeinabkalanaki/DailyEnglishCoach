
from src.models.learning_models import (
    CEFRLevel,
)

from src.utilities.cefr_utility import (
    CEFRUtility,
)


test_cases = [

    # Level indexes
    (
        "A1 index",
        CEFRUtility.get_index(CEFRLevel.A1),
        0,
    ),
    (
        "C2 index",
        CEFRUtility.get_index(CEFRLevel.C2),
        5,
    ),

    # Next level
    (
        "Next level of A1",
        CEFRUtility.get_next_level(CEFRLevel.A1),
        CEFRLevel.A2,
    ),
    (
        "Next level of B1",
        CEFRUtility.get_next_level(CEFRLevel.B1),
        CEFRLevel.B2,
    ),
    (
        "C2 upper boundary",
        CEFRUtility.get_next_level(CEFRLevel.C2),
        CEFRLevel.C2,
    ),

    # Previous level
    (
        "Previous level of B2",
        CEFRUtility.get_previous_level(CEFRLevel.B2),
        CEFRLevel.B1,
    ),
    (
        "A1 lower boundary",
        CEFRUtility.get_previous_level(CEFRLevel.A1),
        CEFRLevel.A1,
    ),

    # Level comparison
    (
        "A2 is lower than B1",
        CEFRUtility.compare(
            CEFRLevel.A2,
            CEFRLevel.B1,
        ),
        -1,
    ),
    (
        "C1 is higher than B2",
        CEFRUtility.compare(
            CEFRLevel.C1,
            CEFRLevel.B2,
        ),
        1,
    ),
    (
        "B1 equals B1",
        CEFRUtility.compare(
            CEFRLevel.B1,
            CEFRLevel.B1,
        ),
        0,
    ),

    # Level distance
    (
        "Distance between A1 and C2",
        CEFRUtility.get_distance(
            CEFRLevel.A1,
            CEFRLevel.C2,
        ),
        5,
    ),
    (
        "Distance between B2 and B1",
        CEFRUtility.get_distance(
            CEFRLevel.B2,
            CEFRLevel.B1,
        ),
        1,
    ),

    # Adaptive target
    (
        "B1 challenging target",
        CEFRUtility.get_target_level(
            current_level=CEFRLevel.B1,
            challenge=True,
        ),
        CEFRLevel.B2,
    ),
    (
        "B1 comfortable target",
        CEFRUtility.get_target_level(
            current_level=CEFRLevel.B1,
            challenge=False,
        ),
        CEFRLevel.B1,
    ),
    (
        "C2 challenging target",
        CEFRUtility.get_target_level(
            current_level=CEFRLevel.C2,
            challenge=True,
        ),
        CEFRLevel.C2,
    ),

    # Learning range
    (
        "A2 expression for B1 learner",
        CEFRUtility.is_within_learning_range(
            expression_level=CEFRLevel.A2,
            current_level=CEFRLevel.B1,
        ),
        True,
    ),
    (
        "B2 expression for B1 learner",
        CEFRUtility.is_within_learning_range(
            expression_level=CEFRLevel.B2,
            current_level=CEFRLevel.B1,
        ),
        True,
    ),
    (
        "C1 expression for B1 learner",
        CEFRUtility.is_within_learning_range(
            expression_level=CEFRLevel.C1,
            current_level=CEFRLevel.B1,
        ),
        False,
    ),
    (
        "B2 expression without challenge",
        CEFRUtility.is_within_learning_range(
            expression_level=CEFRLevel.B2,
            current_level=CEFRLevel.B1,
            max_levels_above=0,
        ),
        False,
    ),
]


print("=" * 60)
print("CEFR UTILITY TEST")
print("=" * 60)


for description, actual, expected in test_cases:

    assert actual == expected, (
        f"{description}: "
        f"Expected {expected}, "
        f"Actual {actual}"
    )

    print(
        f"[PASS] {description} -> {actual}"
    )


try:

    CEFRUtility.is_within_learning_range(
        expression_level=CEFRLevel.B1,
        current_level=CEFRLevel.A2,
        max_levels_above=-1,
    )

except ValueError:

    print(
        "[PASS] Negative learning range rejected."
    )

else:

    raise AssertionError(
        "Expected ValueError."
    )


print()
print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)

print(
    f"Total Tests: {len(test_cases) + 1}"
)

print(
    "All CEFR utility tests completed successfully!"
)
