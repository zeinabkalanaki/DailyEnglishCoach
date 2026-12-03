from src.core.exceptions import (
    AIEmptyResponseError,
    AIStructuredOutputError,
)

from src.core.logging_config import (
    configure_logging,
)

from src.core.retry import (
    RetryPolicy,
    RetryExecutor,
)


configure_logging()


def print_title(title: str) -> None:

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ==========================================
# TEST 1: SUCCESS ON FIRST ATTEMPT
# ==========================================

print_title(
    "TEST 1: SUCCESS ON FIRST ATTEMPT"
)


result = RetryExecutor.execute(
    operation=lambda: "Success",
    retry_on=(AIEmptyResponseError,),
    operation_name="FirstAttemptTest",
    sleep_func=lambda seconds: None,
)

assert result == "Success"

print("[PASS] Operation succeeded immediately.")


# ==========================================
# TEST 2: SUCCESS AFTER RETRY
# ==========================================

print_title(
    "TEST 2: SUCCESS AFTER RETRY"
)


attempt_count = 0


def unstable_operation() -> str:

    global attempt_count

    attempt_count += 1

    if attempt_count == 1:

        raise AIEmptyResponseError(
            "Simulated empty response."
        )

    return "Recovered successfully"


result = RetryExecutor.execute(
    operation=unstable_operation,
    retry_on=(AIEmptyResponseError,),
    policy=RetryPolicy(
        max_attempts=2,
    ),
    operation_name="RecoveryTest",
    sleep_func=lambda seconds: None,
)

assert result == "Recovered successfully"

assert attempt_count == 2

print(f"Attempts: {attempt_count}")

print("[PASS] Operation recovered after retry.")


# ==========================================
# TEST 3: MAXIMUM ATTEMPTS EXHAUSTED
# ==========================================

print_title(
    "TEST 3: MAXIMUM ATTEMPTS EXHAUSTED"
)


failure_count = 0


def always_fail() -> str:

    global failure_count

    failure_count += 1

    raise AIStructuredOutputError(
        "Simulated invalid JSON."
    )


try:

    RetryExecutor.execute(
        operation=always_fail,
        retry_on=(AIStructuredOutputError,),
        policy=RetryPolicy(
            max_attempts=3,
        ),
        operation_name="ExhaustedTest",
        sleep_func=lambda seconds: None,
    )

except AIStructuredOutputError:

    assert failure_count == 3

    print(f"Attempts: {failure_count}")

    print("[PASS] Maximum attempts respected.")

else:

    raise AssertionError(
        "Expected exception was not raised."
    )


# ==========================================
# TEST 4: NON-RETRYABLE EXCEPTION
# ==========================================

print_title(
    "TEST 4: NON-RETRYABLE EXCEPTION"
)


non_retryable_count = 0


def invalid_operation() -> str:

    global non_retryable_count

    non_retryable_count += 1

    raise ValueError(
        "Invalid user input."
    )


try:

    RetryExecutor.execute(
        operation=invalid_operation,
        retry_on=(AIEmptyResponseError,),
        policy=RetryPolicy(
            max_attempts=5,
        ),
        operation_name="NonRetryableTest",
        sleep_func=lambda seconds: None,
    )

except ValueError:

    assert non_retryable_count == 1

    print(f"Attempts: {non_retryable_count}")

    print("[PASS] Non-retryable error propagated.")

else:

    raise AssertionError(
        "Expected ValueError was not raised."
    )


# ==========================================
# TEST 5: EXPONENTIAL BACKOFF
# ==========================================

print_title(
    "TEST 5: EXPONENTIAL BACKOFF"
)


recorded_delays: list[float] = []


try:

    RetryExecutor.execute(
        operation=always_fail,
        retry_on=(AIStructuredOutputError,),
        policy=RetryPolicy(
            max_attempts=5,
            initial_delay=1,
            backoff_factor=2,
            max_delay=5,
        ),
        operation_name="BackoffTest",
        sleep_func=recorded_delays.append,
    )

except AIStructuredOutputError:

    assert recorded_delays == [
        1,
        2,
        4,
        5,
    ]

    print(f"Recorded delays: {recorded_delays}")

    print("[PASS] Exponential backoff is correct.")

else:

    raise AssertionError(
        "Expected exception was not raised."
    )


# ==========================================
# TEST 6: INVALID RETRY POLICY
# ==========================================

print_title(
    "TEST 6: INVALID RETRY POLICY"
)


invalid_policies = [

    {"max_attempts": 0},

    {"initial_delay": -1},

    {"backoff_factor": 0.5},

    {"max_delay": -1},

]


for invalid_policy in invalid_policies:

    try:

        RetryPolicy(**invalid_policy)

    except ValueError:

        print(f"[PASS] Rejected: {invalid_policy}")

    else:

        raise AssertionError(
            f"Invalid policy accepted: "
            f"{invalid_policy}"
        )


# ==========================================
# TEST SUMMARY
# ==========================================

print_title("TEST SUMMARY")

print("Total Test Groups: 6")

print("All retry tests completed successfully!")