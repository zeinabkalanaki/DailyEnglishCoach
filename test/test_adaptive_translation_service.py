
from unittest.mock import patch

from src.models.learning_models import (
    CEFRLevel,
    TranslationResult,
)

from src.services.translation_service import (
    TranslationService,
)

from src.prompts.translation_prompt import (
    TRANSLATION_SYSTEM_PROMPT,
)

from src.prompts.adaptive_translation_prompt import (
    AdaptiveTranslationPromptBuilder,
)

from src.core.exceptions import (
    AIEmptyResponseError,
)

from src.core.retry import (
    RetryPolicy,
)


CHAT_PATH = "src.services.translation_service.chat"

PERSIAN_TEXT = "امروز به سر کار رفتم."

ENGLISH_TEXT = "I went to work today."

MOCK_RESPONSE = (
    ENGLISH_TEXT,
    1.25,
    100,
    20,
)


def print_title(title: str) -> None:

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ==========================================
# TEST 1: LEGACY TRANSLATION
# ==========================================

print_title("TEST 1: LEGACY TRANSLATION")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
) as mock_chat:

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
    )

    assert isinstance(
        result,
        TranslationResult,
    )

    assert result.translated_text == ENGLISH_TEXT

    assert result.current_level is None

    assert result.target_level is None

    assert result.challenge is None

    messages = mock_chat.call_args.kwargs[
        "messages"
    ]

    assert (
        messages[0]["content"]
        == TRANSLATION_SYSTEM_PROMPT
    )

    mock_chat.assert_called_once()

    print("[PASS] Legacy translation preserved.")


# ==========================================
# TEST 2: COMFORTABLE MODE
# ==========================================

print_title("TEST 2: COMFORTABLE MODE")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
) as mock_chat:

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
        current_level=CEFRLevel.B1,
        challenge=False,
    )

    assert result.current_level == CEFRLevel.B1

    assert result.target_level == CEFRLevel.B1

    assert result.challenge is False

    messages = mock_chat.call_args.kwargs[
        "messages"
    ]

    assert (
        "Target CEFR level: B1"
        in messages[0]["content"]
    )

    mock_chat.assert_called_once()

    print("[PASS] B1 -> B1")


# ==========================================
# TEST 3: CHALLENGE MODE
# ==========================================

print_title("TEST 3: CHALLENGE MODE")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
) as mock_chat:

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
        current_level=CEFRLevel.B1,
        challenge=True,
    )

    assert result.current_level == CEFRLevel.B1

    assert result.target_level == CEFRLevel.B2

    assert result.challenge is True

    messages = mock_chat.call_args.kwargs[
        "messages"
    ]

    expected_prompt = (
        AdaptiveTranslationPromptBuilder.build(
            current_level=CEFRLevel.B1,
            challenge=True,
        )
    )

    assert (
        messages[0]["content"]
        == expected_prompt.system_prompt
    )

    mock_chat.assert_called_once()

    print("[PASS] B1 -> B2")


# ==========================================
# TEST 4: ALL CEFR LEVELS
# ==========================================

print_title("TEST 4: ALL CEFR LEVELS")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
):

    for level in CEFRLevel:

        result = TranslationService.translate(
            persian_text=PERSIAN_TEXT,
            current_level=level,
            challenge=False,
        )

        assert result.current_level == level

        assert result.target_level == level

        print(
            f"[PASS] {level.value} -> "
            f"{result.target_level.value}"
        )


# ==========================================
# TEST 5: C2 UPPER BOUNDARY
# ==========================================

print_title("TEST 5: C2 UPPER BOUNDARY")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
):

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
        current_level=CEFRLevel.C2,
        challenge=True,
    )

    assert result.target_level == CEFRLevel.C2

    print("[PASS] C2 -> C2")


# ==========================================
# TEST 6: PERFORMANCE METADATA
# ==========================================

print_title("TEST 6: PERFORMANCE METADATA")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
) as mock_chat:

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
        temperature=0.1,
        model_name="gemma4:e2b",
        current_level=CEFRLevel.A2,
    )

    assert result.elapsed_time == 1.25

    assert result.prompt_tokens == 100

    assert result.completion_tokens == 20

    assert result.model_name == "gemma4:e2b"

    assert result.target_level == CEFRLevel.B1

    kwargs = mock_chat.call_args.kwargs

    assert kwargs["temperature"] == 0.1

    assert kwargs["model_name"] == "gemma4:e2b"

    assert kwargs["think"] is False

    print("[PASS] Performance metadata preserved.")


# ==========================================
# TEST 7: INVALID INPUT
# ==========================================

print_title("TEST 7: INVALID INPUT")


invalid_cases = [
    (
        {"persian_text": ""},
        ValueError,
    ),
    (
        {"persian_text": "   "},
        ValueError,
    ),
    (
        {"persian_text": None},
        TypeError,
    ),
    (
        {"persian_text": 123},
        TypeError,
    ),
    (
        {
            "persian_text": PERSIAN_TEXT,
            "current_level": "B1",
        },
        TypeError,
    ),
    (
        {
            "persian_text": PERSIAN_TEXT,
            "challenge": "True",
        },
        TypeError,
    ),
]


with patch(CHAT_PATH) as mock_chat:

    for arguments, expected_error in invalid_cases:

        try:

            TranslationService.translate(
                **arguments
            )

        except expected_error:

            print(
                f"[PASS] Rejected: {arguments!r}"
            )

        else:

            raise AssertionError(
                f"Expected {expected_error.__name__}"
            )

    mock_chat.assert_not_called()


# ==========================================
# TEST 8: EMPTY AI RESPONSE
# ==========================================

print_title("TEST 8: EMPTY AI RESPONSE")


for empty_response in (None, "", "   "):

    with patch(
        CHAT_PATH,
        return_value=(
            empty_response,
            1.0,
            100,
            0,
        ),
    ) as mock_chat:

        try:

            TranslationService.translate(
                persian_text=PERSIAN_TEXT,
                retry_policy=RetryPolicy(
                    max_attempts=1,
                ),
            )

        except AIEmptyResponseError:

            mock_chat.assert_called_once()

            print(
                f"[PASS] Empty response rejected: "
                f"{empty_response!r}"
            )

        else:

            raise AssertionError(
                "Expected AIEmptyResponseError."
            )

# ==========================================
# TEST 9: TEXT NORMALIZATION
# ==========================================

print_title("TEST 9: TEXT NORMALIZATION")


with patch(
    CHAT_PATH,
    return_value=(
        f"  {ENGLISH_TEXT}  ",
        1.25,
        100,
        20,
    ),
) as mock_chat:

    result = TranslationService.translate(
        persian_text=f"  {PERSIAN_TEXT}  ",
    )

    assert result.original_text == PERSIAN_TEXT

    assert result.translated_text == ENGLISH_TEXT

    messages = mock_chat.call_args.kwargs[
        "messages"
    ]

    assert messages[1]["content"] == PERSIAN_TEXT

    print("[PASS] Input and output normalized.")


# ==========================================
# TEST 10: BACKWARD COMPATIBILITY
# ==========================================

print_title("TEST 10: BACKWARD COMPATIBILITY")


with patch(
    CHAT_PATH,
    return_value=MOCK_RESPONSE,
):

    result = TranslationService.translate(
        PERSIAN_TEXT,
        0.2,
        "gemma4:e2b",
    )

    assert result.translated_text == ENGLISH_TEXT

    assert result.current_level is None

    assert result.target_level is None

    assert result.challenge is None

    print("[PASS] Previous API remains compatible.")


# ==========================================
# TEST SUMMARY
# ==========================================

print_title("TEST SUMMARY")

print("Total Test Groups: 10")

print(
    "All adaptive translation service tests "
    "completed successfully!"
)
