
from dataclasses import FrozenInstanceError

from src.models.learning_models import (
    CEFRLevel,
)

from src.constants.cefr_descriptors import (
    CEFRDescriptor,
    CEFR_DESCRIPTORS,
    get_cefr_descriptor,
)


def print_title(title: str) -> None:

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ==========================================
# TEST 1: LEVEL COVERAGE
# ==========================================

print_title("TEST 1: LEVEL COVERAGE")


assert len(CEFR_DESCRIPTORS) == 6

assert set(CEFR_DESCRIPTORS) == set(CEFRLevel)

for level in CEFRLevel:

    assert level in CEFR_DESCRIPTORS

    print(f"[PASS] Descriptor exists for {level.value}")


# ==========================================
# TEST 2: DESCRIPTOR VALIDATION
# ==========================================

print_title("TEST 2: DESCRIPTOR VALIDATION")


required_fields = (

    "title",

    "description",

    "vocabulary",

    "grammar",

    "sentence_structure",

    "collocations",

    "idioms",

    "phrasal_verbs",

    "writing_style",

    "example",
)


for level in CEFRLevel:

    descriptor = get_cefr_descriptor(level)

    assert isinstance(
        descriptor,
        CEFRDescriptor,
    )

    assert descriptor.level == level

    for field in required_fields:

        value = getattr(
            descriptor,
            field,
        )

        assert isinstance(value, str)

        assert value.strip()

    print(
        f"[PASS] {level.value}: "
        f"{descriptor.title}"
    )


# ==========================================
# TEST 3: PROMPT GENERATION
# ==========================================

print_title("TEST 3: PROMPT GENERATION")


required_sections = (

    "Target CEFR level:",

    "Level title:",

    "Description:",

    "Vocabulary:",

    "Grammar:",

    "Sentence structure:",

    "Collocations:",

    "Idioms:",

    "Phrasal verbs:",

    "Writing style:",
)


for level in CEFRLevel:

    descriptor = get_cefr_descriptor(level)

    prompt = descriptor.to_prompt()

    assert isinstance(prompt, str)

    assert (
        f"Target CEFR level: {level.value}"
        in prompt
    )

    for section in required_sections:

        assert section in prompt

    assert descriptor.example not in prompt

    print(
        f"[PASS] Prompt generated for "
        f"{level.value}"
    )


# ==========================================
# TEST 4: FROZEN DESCRIPTOR
# ==========================================

print_title("TEST 4: FROZEN DESCRIPTOR")


descriptor = get_cefr_descriptor(
    CEFRLevel.B1
)


try:

    descriptor.title = "Modified title"

except FrozenInstanceError:

    print(
        "[PASS] Descriptor modification rejected."
    )

else:

    raise AssertionError(
        "Descriptor should be immutable."
    )


# ==========================================
# TEST 5: READ-ONLY MAPPING
# ==========================================

print_title("TEST 5: READ-ONLY MAPPING")


try:

    CEFR_DESCRIPTORS[CEFRLevel.A1] = descriptor

except TypeError:

    print(
        "[PASS] Mapping modification rejected."
    )

else:

    raise AssertionError(
        "Descriptor mapping should be read-only."
    )


# ==========================================
# TEST 6: INVALID LEVEL
# ==========================================

print_title("TEST 6: INVALID LEVEL")


invalid_levels = [

    "B3",

    "B1",

    None,

    123,
]


for invalid_level in invalid_levels:

    try:

        get_cefr_descriptor(invalid_level)

    except TypeError:

        print(
            f"[PASS] Invalid level rejected: "
            f"{invalid_level!r}"
        )

    else:

        raise AssertionError(
            f"Invalid level accepted: "
            f"{invalid_level!r}"
        )


# ==========================================
# TEST 7: SAMPLE PROMPT
# ==========================================

print_title("TEST 7: SAMPLE B1 PROMPT")


descriptor = get_cefr_descriptor(
    CEFRLevel.B1
)

prompt = descriptor.to_prompt()

print(prompt)

assert prompt == descriptor.to_prompt()

print()
print("[PASS] Prompt generation is deterministic.")


# ==========================================
# TEST SUMMARY
# ==========================================

print_title("TEST SUMMARY")

print("Total Test Groups: 7")

print(
    "All CEFR descriptor tests "
    "completed successfully!"
)
