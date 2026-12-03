
import time

from typing import Final

from src.models.learning_models import (
    CEFRLevel,
)

from src.services.translation_service import (
    TranslationService,
)


MODEL_TO_TEST: Final[str] = "gemma4:e2b"


PERSIAN_TEXT = """
امروز صبح خیلی خسته بودم، چون دیشب تا دیروقت
روی پروژه جدیدم کار کردم.

با وجود خستگی، تصمیم گرفتم به کارم ادامه بدهم
و تسلیم نشوم.

بعدازظهر با یکی از دوستانم ملاقات کردم
و درباره برنامه‌های آینده صحبت کردیم.
""".strip()


LEVELS_TO_TEST = (
    CEFRLevel.A1,
    CEFRLevel.B1,
    CEFRLevel.C1,
)


print("=" * 60)
print("ADAPTIVE TRANSLATION TEST")
print("=" * 60)

print(PERSIAN_TEXT)


results = []

total_start_time = time.perf_counter()


for level in LEVELS_TO_TEST:

    print()
    print("=" * 60)
    print(f"TRANSLATION LEVEL: {level.value}")
    print("=" * 60)

    result = TranslationService.translate(
        persian_text=PERSIAN_TEXT,
        model_name=MODEL_TO_TEST,
        current_level=level,
        challenge=False,
    )

    assert result.current_level == level

    assert result.target_level == level

    assert result.translated_text.strip()

    results.append(result)

    print(result.translated_text)

    print()
    print("-" * 60)

    print(
        f"Current Level: "
        f"{result.current_level.value}"
    )

    print(
        f"Target Level: "
        f"{result.target_level.value}"
    )

    print(
        f"Challenge: {result.challenge}"
    )

    print(
        f"Model: {result.model_name}"
    )

    print(
        f"Elapsed Time: "
        f"{result.elapsed_time:.2f} seconds"
    )

    print(
        f"Prompt Tokens: "
        f"{result.prompt_tokens}"
    )

    print(
        f"Completion Tokens: "
        f"{result.completion_tokens}"
    )


total_elapsed_time = (
    time.perf_counter() - total_start_time
)


print()
print("=" * 60)
print("PERFORMANCE COMPARISON")
print("=" * 60)


print(
    f"{'Level':<10}"
    f"{'Time (s)':<15}"
    f"{'Prompt':<15}"
    f"{'Completion':<15}"
)


for result in results:

    print(
        f"{result.target_level.value:<10}"
        f"{result.elapsed_time:<15.2f}"
        f"{result.prompt_tokens:<15}"
        f"{result.completion_tokens:<15}"
    )


print("-" * 60)

print(
    f"Total Elapsed Time: "
    f"{total_elapsed_time:.2f} seconds"
)

print()
print(
    "Adaptive translation test completed successfully!"
)
