from __future__ import annotations

import time

from dataclasses import dataclass

from typing import (
    Callable,
    TypeVar,
)

from src.core.logging_config import (
    get_logger,
)


T = TypeVar("T")


logger = get_logger("RetryExecutor")


@dataclass(frozen=True, slots=True)
class RetryPolicy:

    max_attempts: int = 2

    initial_delay: float = 1.0

    backoff_factor: float = 2.0

    max_delay: float = 10.0

    def __post_init__(self) -> None:

        if self.max_attempts < 1:
            raise ValueError(
                "max_attempts must be at least 1."
            )

        if self.initial_delay < 0:
            raise ValueError(
                "initial_delay cannot be negative."
            )

        if self.backoff_factor < 1:
            raise ValueError(
                "backoff_factor must be at least 1."
            )

        if self.max_delay < 0:
            raise ValueError(
                "max_delay cannot be negative."
            )

    def get_delay(
        self,
        failed_attempt: int,
    ) -> float:

        if failed_attempt < 1:
            raise ValueError(
                "failed_attempt must be at least 1."
            )

        delay = (
            self.initial_delay
            * self.backoff_factor
            ** (failed_attempt - 1)
        )

        return min(
            delay,
            self.max_delay,
        )


class RetryExecutor:

    @staticmethod
    def execute(
        operation: Callable[[], T],
        retry_on: tuple[type[Exception], ...],
        policy: RetryPolicy | None = None,
        operation_name: str = "AI operation",
        sleep_func: Callable[[float], None] = time.sleep,
    ) -> T:

        if policy is None:
            policy = RetryPolicy()

        for attempt in range(
            1,
            policy.max_attempts + 1,
        ):

            logger.info(
                "%s | Attempt %d/%d",
                operation_name,
                attempt,
                policy.max_attempts,
            )

            start_time = time.perf_counter()

            try:

                result = operation()

            except retry_on as exception:

                elapsed_time = (
                    time.perf_counter()
                    - start_time
                )

                if attempt >= policy.max_attempts:

                    logger.error(
                        "%s | Attempts exhausted | "
                        "Error type: %s | "
                        "Elapsed: %.2fs",
                        operation_name,
                        type(exception).__name__,
                        elapsed_time,
                    )

                    raise

                delay = policy.get_delay(
                    failed_attempt=attempt
                )

                logger.warning(
                    "%s | Attempt %d failed | "
                    "Error type: %s | "
                    "Elapsed: %.2fs | "
                    "Retrying in %.2fs",
                    operation_name,
                    attempt,
                    type(exception).__name__,
                    elapsed_time,
                    delay,
                )

                sleep_func(delay)

            except Exception as exception:

                logger.error(
                    "%s | Non-retryable error | "
                    "Error type: %s",
                    operation_name,
                    type(exception).__name__,
                )

                raise

            else:

                elapsed_time = (
                    time.perf_counter()
                    - start_time
                )

                logger.info(
                    "%s | Attempt %d succeeded | "
                    "Elapsed: %.2fs",
                    operation_name,
                    attempt,
                    elapsed_time,
                )

                return result

        raise RuntimeError(
            "Retry execution ended unexpectedly."
        )