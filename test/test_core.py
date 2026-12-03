import logging

from src.core.exceptions import (
    DailyEnglishCoachError,
    AIServiceError,
    AIConnectionError,
    AIResponseError,
    AIEmptyResponseError,
    AIStructuredOutputError,
    TranslationServiceError,
    VocabularyServiceError,
    DatabaseError,
    AIEvidenceValidationError,
    TextDifficultyAssessmentServiceError,
)

from src.core.logging_config import (
    configure_logging,
    get_logger,
    LOG_FILE,
)


print("=" * 60)
print("TEST 1: LOGGING CONFIGURATION")
print("=" * 60)


configure_logging(
    level=logging.DEBUG
)

logger = get_logger(
    "CoreTest"
)

logger.debug(
    "Debug message."
)

logger.info(
    "Information message."
)

logger.warning(
    "Warning message."
)

logger.error(
    "Error message."
)

assert LOG_FILE.exists()

log_content = LOG_FILE.read_text(
    encoding="utf-8"
)

assert "Debug message." in log_content
assert "Information message." in log_content
assert "Warning message." in log_content
assert "Error message." in log_content

print()

print(
    f"Log file: {LOG_FILE}"
)

print(
    "Logging test completed successfully!"
)


print()
print("=" * 60)
print("TEST 2: EXCEPTION HIERARCHY")
print("=" * 60)


test_cases = [

    (
        AIConnectionError,
        AIServiceError,
    ),

    (
        AIEmptyResponseError,
        AIResponseError,
    ),

    (
        AIStructuredOutputError,
        AIResponseError,
    ),

    (
        TranslationServiceError,
        AIServiceError,
    ),

    (
        VocabularyServiceError,
        AIServiceError,
    ),

    (
        DatabaseError,
        DailyEnglishCoachError,
    ),

]


for child, parent in test_cases:

    assert issubclass(
        child,
        parent,
    )

    print(
        f"[PASS] "
        f"{child.__name__} "
        f"inherits from "
        f"{parent.__name__}"
    )

    assert issubclass(
    AIEvidenceValidationError,
    AIResponseError,
    )

    print(
        "[PASS] AIEvidenceValidationError "
        "inherits from AIResponseError"
    )

    assert issubclass(
        TextDifficultyAssessmentServiceError,
        AIServiceError,
    )

    print(
        "[PASS] TextDifficultyAssessmentServiceError "
        "inherits from AIServiceError"
    )


print()
print("=" * 60)
print("TEST 3: EXCEPTION HANDLING")
print("=" * 60)


try:

    raise AIEmptyResponseError(
        "The AI returned an empty response."
    )

except AIResponseError as exception:

    print(
        f"Caught exception: "
        f"{type(exception).__name__}"
    )

    print(
        f"Message: {exception}"
    )

else:

    raise AssertionError(
        "Expected exception was not caught."
    )


print()
print("=" * 60)
print("TEST 4: DUPLICATE LOG HANDLERS")
print("=" * 60)


first_logger = configure_logging()

handler_count = len(
    first_logger.handlers
)

second_logger = configure_logging()

assert first_logger is second_logger

assert len(
    second_logger.handlers
) == handler_count

print(
    f"Handler count: {handler_count}"
)

print(
    "No duplicate handlers detected."
)


print()
print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)

print(
    "All core tests completed successfully!"
)