
from unittest.mock import patch

from ollama import ResponseError

from src.core.exceptions import (
    AIConnectionError,
    AIEmptyResponseError,
    AIStructuredOutputError,
    VocabularyServiceError,
)

from src.core.logging_config import (
    configure_logging,
)

from src.core.retry import (
    RetryPolicy,
)

from src.schemas.vocabulary_schema import (
    VocabularyAnalysisSchema,
    VocabularyItemSchema,
)

from src.services.vocabulary_service import (
    VocabularyService,
)


configure_logging()


CHAT_PATH = (
    "src.services.vocabulary_service.chat"
)


TEST_POLICY = RetryPolicy(
    max_attempts=2,
    initial_delay=0,
    max_delay=0,
)


ENGLISH_TEXT = (
    "I woke up late this morning."
)


valid_item = VocabularyItemSchema(
    expression="woke up",
    meaning_fa="بیدار شدن",
    explanation_fa="بیدار شدن از خواب",
    source_sentence=ENGLISH_TEXT,
    example_en="I wake up early every day.",
    example_fa="من هر روز زود بیدار می‌شوم.",
    cefr_level="A2",
    is_in_translation=True,
)


valid_analysis = VocabularyAnalysisSchema(
    collocations=[],
    idioms=[],
    phrasal_verbs=[valid_item],
)


VALID_RESPONSE = (
    valid_analysis.model_dump_json(),
    0.1,
    100,
    50,
)


EMPTY_RESPONSE = (
    "",
    0.1,
    100,
    0,
)


INVALID_RESPONSE = (
    "{ invalid json }",
    0.1,
    100,
    10,
)


def print_title(title: str) -> None:

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


def analyze():

    return VocabularyService.analyze(
        english_text=ENGLISH_TEXT,
        diary_entry_id=1,
        retry_policy=TEST_POLICY,
    )


# ==========================================
# TEST 1: SUCCESS ON FIRST ATTEMPT
# ==========================================

print_title(
    "TEST 1: SUCCESS ON FIRST ATTEMPT"
)


with patch(
    CHAT_PATH,
    return_value=VALID_RESPONSE,
) as mock_chat:

    result = analyze()

    assert mock_chat.call_count == 1

    assert result.total_count == 1

    assert (
        result.phrasal_verbs[0].expression
        == "wake up"
    )

    print("[PASS] Valid response accepted.")


# ==========================================
# TEST 2: RECOVERY FROM EMPTY RESPONSE
# ==========================================

print_title(
    "TEST 2: RECOVERY FROM EMPTY RESPONSE"
)


with patch(
    CHAT_PATH,
    side_effect=[
        EMPTY_RESPONSE,
        VALID_RESPONSE,
    ],
) as mock_chat:

    result = analyze()

    assert mock_chat.call_count == 2

    assert result.total_count == 1

    print("[PASS] Empty response recovered.")


# ==========================================
# TEST 3: RECOVERY FROM INVALID JSON
# ==========================================

print_title(
    "TEST 3: RECOVERY FROM INVALID JSON"
)


with patch(
    CHAT_PATH,
    side_effect=[
        INVALID_RESPONSE,
        VALID_RESPONSE,
    ],
) as mock_chat:

    result = analyze()

    assert mock_chat.call_count == 2

    assert result.total_count == 1

    print("[PASS] Invalid JSON recovered.")


# ==========================================
# TEST 4: EMPTY RESPONSES EXHAUSTED
# ==========================================

print_title(
    "TEST 4: EMPTY RESPONSES EXHAUSTED"
)


with patch(
    CHAT_PATH,
    return_value=EMPTY_RESPONSE,
) as mock_chat:

    try:

        analyze()

    except AIEmptyResponseError:

        assert mock_chat.call_count == 2

        print("[PASS] Retry limit respected.")

    else:

        raise AssertionError(
            "Expected AIEmptyResponseError."
        )


# ==========================================
# TEST 5: INVALID JSON EXHAUSTED
# ==========================================

print_title(
    "TEST 5: INVALID JSON EXHAUSTED"
)


with patch(
    CHAT_PATH,
    return_value=INVALID_RESPONSE,
) as mock_chat:

    try:

        analyze()

    except AIStructuredOutputError:

        assert mock_chat.call_count == 2

        print("[PASS] Invalid JSON limit respected.")

    else:

        raise AssertionError(
            "Expected AIStructuredOutputError."
        )


# ==========================================
# TEST 6: CONNECTION ERROR
# ==========================================

print_title(
    "TEST 6: CONNECTION ERROR"
)


with patch(
    CHAT_PATH,
    side_effect=ConnectionError(
        "Simulated connection failure."
    ),
) as mock_chat:

    try:

        analyze()

    except AIConnectionError:

        assert mock_chat.call_count == 1

        print("[PASS] Connection error not retried.")

    else:

        raise AssertionError(
            "Expected AIConnectionError."
        )


# ==========================================
# TEST 7: OLLAMA RESPONSE ERROR
# ==========================================

print_title(
    "TEST 7: OLLAMA RESPONSE ERROR"
)


with patch(
    CHAT_PATH,
    side_effect=ResponseError(
        error="Model not found.",
        status_code=404,
    ),
) as mock_chat:

    try:

        analyze()

    except VocabularyServiceError:

        assert mock_chat.call_count == 1

        print("[PASS] Ollama error not retried.")

    else:

        raise AssertionError(
            "Expected VocabularyServiceError."
        )


# ==========================================
# TEST 8: INVALID USER INPUT
# ==========================================

print_title(
    "TEST 8: INVALID USER INPUT"
)


with patch(
    CHAT_PATH,
) as mock_chat:

    try:

        VocabularyService.analyze(
            english_text=" ",
            diary_entry_id=1,
            retry_policy=TEST_POLICY,
        )

    except ValueError:

        mock_chat.assert_not_called()

        print("[PASS] Invalid input rejected.")

    else:

        raise AssertionError(
            "Expected ValueError."
        )


# ==========================================
# TEST 9: VALID EMPTY ANALYSIS
# ==========================================

print_title(
    "TEST 9: VALID EMPTY ANALYSIS"
)


empty_analysis = VocabularyAnalysisSchema(
    collocations=[],
    idioms=[],
    phrasal_verbs=[],
)


with patch(
    CHAT_PATH,
    return_value=(
        empty_analysis.model_dump_json(),
        0.1,
        100,
        20,
    ),
) as mock_chat:

    result = analyze()

    assert mock_chat.call_count == 1

    assert result.total_count == 0

    print("[PASS] Valid empty analysis accepted.")


# ==========================================
# TEST SUMMARY
# ==========================================

print_title("TEST SUMMARY")

print("Total Test Groups: 9")

print(
    "All vocabulary retry integration "
    "tests completed successfully!"
)
