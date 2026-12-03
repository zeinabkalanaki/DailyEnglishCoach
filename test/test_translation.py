
from src.services.translation_service import TranslationService

from src.core.logging_config import (
    configure_logging,
)

configure_logging()

diary_text = """
امروز صبح دیر از خواب بیدار شدم.
دیشب تا دیروقت مشغول کار روی پروژه جدیدم بودم.
بعد از ظهر با یکی از دوستانم ملاقات کردم
و درباره برنامه های آینده صحبت کردیم.
"""


try:

    MODEL_TO_TEST = "gemma4:e2b"
    result = TranslationService.translate(
        diary_text,
        model_name=MODEL_TO_TEST)

    print("=" * 60)
    print("PERSIAN DIARY")
    print("=" * 60)

    print(result.original_text)

    print("\n" + "=" * 60)
    print("ENGLISH TRANSLATION")
    print("=" * 60)

    print(result.translated_text)

    print("\n" + "=" * 60)
    print("MODEL INFORMATION")
    print("=" * 60)

    print(f"Model: {result.model_name}")
    print(f"Elapsed Time: {result.elapsed_time:.2f} seconds")
    print(f"Prompt Tokens: {result.prompt_tokens}")
    print(f"Completion Tokens: {result.completion_tokens}")

except Exception as error:

    print(f"Translation Error: {error}")
