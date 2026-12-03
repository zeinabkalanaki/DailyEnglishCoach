
from dataclasses import FrozenInstanceError

from src.models.learning_models import (
    CEFRLevel,
)

from src.constants.cefr_descriptors import (
    get_cefr_descriptor,
)

from src.prompts.adaptive_translation_prompt import (
    BASE_TRANSLATION_RULES,
    AdaptiveTranslationPrompt,
    AdaptiveTranslationPromptBuilder,
)


def print_title(title: str) -> None:

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ==========================================
# TEST 1: COMFORTABLE MODE
# ==========================================

print_title("TEST 1: COMFORTABLE MODE")


for level in CEFRLevel:

    result = AdaptiveTranslationPromptBuilder.build(
        current_level=level,
        challenge=False,
    )

    assert isinstance(
        result,
        AdaptiveTranslationPrompt,
    )

    assert result.current_level == level

    assert result.target_level == level

    assert result.challenge is False

    print(
        f"[PASS] {level.value} -> "
        f"{result.target_level.value}"
    )


# ==========================================
# TEST 2: CHALLENGE MODE
# ==========================================

print_title("TEST 2: CHALLENGE MODE")


expected_levels = {

    CEFRLevel.A1: CEFRLevel.A2,

    CEFRLevel.A2: CEFRLevel.B1,

    CEFRLevel.B1: CEFRLevel.B2,

    CEFRLevel.B2: CEFRLevel.C1,

    CEFRLevel.C1: CEFRLevel.C2,

    CEFRLevel.C2: CEFRLevel.C2,
}


for current_level, expected_level in (
    expected_levels.items()
):

    result = AdaptiveTranslationPromptBuilder.build(
        current_level=current_level,
        challenge=True,
    )

    assert result.current_level == current_level

    assert result.target_level == expected_level

    assert result.challenge is True

    print(
        f"[PASS] {current_level.value} -> "
        f"{result.target_level.value}"
    )


# ==========================================
# TEST 3: BASE RULES PRESERVATION
# ==========================================

print_title("TEST 3: BASE RULES PRESERVATION")


for level in CEFRLevel:

    result = AdaptiveTranslationPromptBuilder.build(
        current_level=level,
        challenge=False,
    )

    assert (
        BASE_TRANSLATION_RULES
        in result.system_prompt
    )

    print(
        f"[PASS] Base rules preserved for "
        f"{level.value}"
    )


# ==========================================
# TEST 4: TARGET DESCRIPTOR INJECTION
# ==========================================

print_title("TEST 4: TARGET DESCRIPTOR INJECTION")


for level in CEFRLevel:

    for challenge in (False, True):

        result = (
            AdaptiveTranslationPromptBuilder.build(
                current_level=level,
                challenge=challenge,
            )
        )

        descriptor = get_cefr_descriptor(
            result.target_level
        )

        assert (
            descriptor.to_prompt()
            in result.system_prompt
        )

        assert (
            descriptor.example
            not in result.system_prompt
        )

        assert (
            f"Target CEFR level: "
            f"{result.target_level.value}"
            in result.system_prompt
        )

        print(
            f"[PASS] "
            f"Current: {level.value} | "
            f"Target: {result.target_level.value} | "
            f"Challenge: {challenge}"
        )


# ==========================================
# TEST 5: DIFFERENT LEVELS
# ==========================================

print_title("TEST 5: DIFFERENT LEVELS")


prompts = set()


for level in CEFRLevel:

    result = AdaptiveTranslationPromptBuilder.build(
        current_level=level,
        challenge=False,
    )

    prompts.add(
        result.system_prompt
    )


assert len(prompts) == 6

print(
    "[PASS] Six distinct level-specific "
    "prompts generated."
)


# ==========================================
# TEST 6: INVALID LEVEL
# ==========================================

print_title("TEST 6: INVALID LEVEL")


invalid_levels = [

    "B1",

    "B3",

    None,

    123,
]


for invalid_level in invalid_levels:

    try:

        AdaptiveTranslationPromptBuilder.build(
            current_level=invalid_level
        )

    except TypeError:

        print(
            f"[PASS] Invalid level rejected: "
            f"{invalid_level!r}"
        )

    else:

        raise AssertionError(
            "Expected TypeError."
        )


# ==========================================
# TEST 7: INVALID CHALLENGE
# ==========================================

print_title("TEST 7: INVALID CHALLENGE")


invalid_challenges = [

    "True",

    "False",

    None,

    1,

    0,
]


for invalid_challenge in invalid_challenges:

    try:

        AdaptiveTranslationPromptBuilder.build(
            current_level=CEFRLevel.B1,
            challenge=invalid_challenge,
        )

    except TypeError:

        print(
            f"[PASS] Invalid challenge rejected: "
            f"{invalid_challenge!r}"
        )

    else:

        raise AssertionError(
            "Expected TypeError."
        )


# ==========================================
# TEST 8: IMMUTABLE RESULT
# ==========================================

print_title("TEST 8: IMMUTABLE RESULT")


result = AdaptiveTranslationPromptBuilder.build(
    current_level=CEFRLevel.B1,
    challenge=True,
)


try:

    result.target_level = CEFRLevel.C2

except FrozenInstanceError:

    print(
        "[PASS] Prompt result modification rejected."
    )

else:

    raise AssertionError(
        "Prompt result should be immutable."
    )


# ==========================================
# TEST 9: DETERMINISTIC GENERATION
# ==========================================

print_title("TEST 9: DETERMINISTIC GENERATION")


first_result = AdaptiveTranslationPromptBuilder.build(
    current_level=CEFRLevel.B1,
    challenge=True,
)


second_result = AdaptiveTranslationPromptBuilder.build(
    current_level=CEFRLevel.B1,
    challenge=True,
)


assert first_result == second_result

assert (
    first_result.system_prompt
    == second_result.system_prompt
)

print(
    "[PASS] Identical input generates "
    "identical output."
)


# ==========================================
# TEST 10: SAMPLE GENERATED PROMPT
# ==========================================

print_title("TEST 10: SAMPLE GENERATED PROMPT")


result = AdaptiveTranslationPromptBuilder.build(
    current_level=CEFRLevel.B1,
    challenge=True,
)


print(
    f"Current Level: "
    f"{result.current_level.value}"
)

print(
    f"Target Level: "
    f"{result.target_level.value}"
)

print(
    f"Challenge: "
    f"{result.challenge}"
)

print(
    f"Prompt Length: "
    f"{len(result.system_prompt)} characters"
)

print()
print(result.system_prompt)


assert result.target_level == CEFRLevel.B2

assert result.system_prompt.strip()

print()
print("[PASS] Sample prompt generated.")


# ==========================================
# TEST SUMMARY
# ==========================================

print_title("TEST SUMMARY")


print("Total Test Groups: 10")

print(
    "All adaptive translation prompt tests "
    "completed successfully!"
)
