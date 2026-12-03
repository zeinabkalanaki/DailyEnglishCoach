import json

from copy import deepcopy

from pydantic import ValidationError

from src.schemas.vocabulary_schema import (
    VocabularyAnalysisSchema,
)


valid_data = {
    "collocations": [
        {
            "expression": "future plans",
            "meaning_fa": "برنامه‌های آینده",
            "explanation_fa": "ترکیبی رایج در زبان انگلیسی",
            "source_sentence": "We talked about future plans.",
            "example_en": "She is excited about her future plans.",
            "example_fa": "او درباره برنامه‌های آینده‌اش هیجان‌زده است.",
            "cefr_level": "A2",
            "is_in_translation": True,
        }
    ],
    "idioms": [],
    "phrasal_verbs": [],
}


print("=" * 60)
print("TEST 1: VALID DATA")
print("=" * 60)

result = VocabularyAnalysisSchema.model_validate(
    valid_data
)

print(result.model_dump_json(indent=4))

print("Valid data accepted successfully!")


def test_invalid_data(title, data):

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)

    try:
        VocabularyAnalysisSchema.model_validate(data)

    except ValidationError as exception:

        print(exception)
        print("Invalid data rejected successfully!")

    else:
        raise AssertionError(
            "Invalid data was unexpectedly accepted."
        )


# Test 2: Invalid CEFR level

invalid_level = deepcopy(valid_data)

invalid_level["collocations"][0]["cefr_level"] = "B3"

test_invalid_data(
    "TEST 2: INVALID CEFR LEVEL",
    invalid_level,
)


# Test 3: Missing required field

missing_field = deepcopy(valid_data)

del missing_field["collocations"][0]["meaning_fa"]

test_invalid_data(
    "TEST 3: MISSING REQUIRED FIELD",
    missing_field,
)


# Test 4: Empty expression

empty_expression = deepcopy(valid_data)

empty_expression["collocations"][0]["expression"] = " "

test_invalid_data(
    "TEST 4: EMPTY EXPRESSION",
    empty_expression,
)


# Test 5: Expression not in translation

invalid_source = deepcopy(valid_data)

invalid_source["collocations"][0]["is_in_translation"] = False

test_invalid_data(
    "TEST 5: INVALID SOURCE FLAG",
    invalid_source,
)


# Test 6: Generate JSON Schema

print()
print("=" * 60)
print("TEST 6: GENERATED JSON SCHEMA")
print("=" * 60)

schema = VocabularyAnalysisSchema.model_json_schema()

print(
    json.dumps(
        schema,
        indent=4,
        ensure_ascii=False,
    )
)

print()
print("All schema tests completed successfully!")