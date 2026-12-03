from __future__ import annotations

import argparse
import time

from dataclasses import dataclass
from statistics import mean

from dt_ollama import MODEL_NAME

from src.core.exceptions import AIServiceError

from src.core.logging_config import (
    configure_logging,
)

from src.models.learning_models import (
    CEFRLevel,
    TextDifficultyAssessment,
)

from src.services.text_difficulty_service import (
    TextDifficultyAssessmentService,
)

from evaluations.cefr_dataset import (
    CEFREvaluationSample,
    CEFR_EVALUATION_DATASET,
)


# ==========================================
# CEFR ORDER
# ==========================================

CEFR_LEVELS = tuple(CEFRLevel)


# ==========================================
# EVALUATION RESULT
# ==========================================

@dataclass(slots=True)
class EvaluationResult:

    sample: CEFREvaluationSample

    assessment: TextDifficultyAssessment | None

    wall_time: float

    error: str | None = None

    @property
    def succeeded(self) -> bool:

        return self.assessment is not None

    @property
    def level_distance(self) -> int | None:

        if self.assessment is None:
            return None

        if self.sample.expected_level is None:
            return None

        expected_index = CEFR_LEVELS.index(
            self.sample.expected_level
        )

        predicted_index = CEFR_LEVELS.index(
            self.assessment.estimated_level
        )

        return abs(
            expected_index - predicted_index
        )


# ==========================================
# EVALUATE ONE SAMPLE
# ==========================================

def evaluate_sample(
    sample: CEFREvaluationSample,
    model_name: str,
) -> EvaluationResult:

    start_time = time.perf_counter()

    try:

        assessment = (
            TextDifficultyAssessmentService.assess(
                english_text=sample.english_text,
                model_name=model_name,
                temperature=0.1,
            )
        )

    except AIServiceError as exception:

        return EvaluationResult(
            sample=sample,
            assessment=None,
            wall_time=(
                time.perf_counter() - start_time
            ),
            error=type(exception).__name__,
        )

    return EvaluationResult(
        sample=sample,
        assessment=assessment,
        wall_time=(
            time.perf_counter() - start_time
        ),
    )


# ==========================================
# PRINT INDIVIDUAL RESULT
# ==========================================

def print_result(
    result: EvaluationResult,
) -> None:

    sample = result.sample

    print("\n" + "=" * 65)

    print(
        f"{sample.sample_id}: {sample.title}"
    )

    print("=" * 65)

    print("\nEnglish Text:")
    print(sample.english_text)

    expected = (
        sample.expected_level.value
        if sample.expected_level is not None
        else "Unscored"
    )

    print(f"\nReference Level: {expected}")

    if not result.succeeded:

        print("Status: FAILED")
        print(f"Error: {result.error}")
        print(f"Wall Time: {result.wall_time:.2f}s")

        return

    assessment = result.assessment

    assert assessment is not None

    print(
        f"Predicted Level: "
        f"{assessment.estimated_level.value}"
    )

    print(
        f"Confidence: "
        f"{assessment.confidence_percentage:.2f}%"
    )

    print(
        f"Level Distance: "
        f"{result.level_distance}"
    )

    print("\nDimension Levels:")

    for dimension, level in (
        assessment.dimension_levels.items()
    ):

        print(
            f"  {dimension}: {level.value}"
        )

    print("\nReasoning (Persian):")
    print(assessment.reasoning_fa)

    print("\nEvidence:")

    if not assessment.evidence:

        print("  No evidence returned.")

    for index, evidence in enumerate(
        assessment.evidence,
        start=1,
    ):

        print(f"  {index}. {evidence}")

    print("\nPerformance:")

    print(
        f"  Model: {assessment.model_name}"
    )

    print(
        f"  Successful AI Call: "
        f"{assessment.elapsed_time:.2f}s"
    )

    print(
        f"  Total Wall Time: "
        f"{result.wall_time:.2f}s"
    )

    print(
        f"  Prompt Tokens: "
        f"{assessment.prompt_tokens}"
    )

    print(
        f"  Completion Tokens: "
        f"{assessment.completion_tokens}"
    )

    print(
        f"  Total Tokens: "
        f"{assessment.total_tokens}"
    )


# ==========================================
# PRINT EVALUATION SUMMARY
# ==========================================

def print_summary(
    results: list[EvaluationResult],
) -> None:

    successful = [
        result
        for result in results
        if result.succeeded
    ]

    scored = [
        result
        for result in results
        if result.sample.expected_level is not None
    ]

    distances = [
        result.level_distance
        for result in scored
        if result.level_distance is not None
    ]

    exact_matches = sum(
        distance == 0
        for distance in distances
    )

    adjacent_matches = sum(
        distance <= 1
        for distance in distances
    )

    print("\n" + "=" * 65)
    print("CEFR EVALUATION SUMMARY")
    print("=" * 65)

    print(f"Total Samples: {len(results)}")

    print(
        f"Successful Assessments: "
        f"{len(successful)}"
    )

    print(
        f"Failed Assessments: "
        f"{len(results) - len(successful)}"
    )

    print(
        f"Scored Samples: {len(scored)}"
    )

    print(
        f"Successful Scored Samples: "
        f"{len(distances)}"
    )

    if scored:

        print(
            f"Exact Match Accuracy: "
            f"{exact_matches / len(scored):.2%}"
        )

        print(
            f"Adjacent Level Accuracy: "
            f"{adjacent_matches / len(scored):.2%}"
        )

    else:

        print("Accuracy: N/A")

    if distances:

        print(
            f"Mean Absolute Level Distance: "
            f"{mean(distances):.2f}"
        )

    else:

        print("Mean Absolute Level Distance: N/A")

    if successful:

        assessments = [
            result.assessment
            for result in successful
            if result.assessment is not None
        ]

        print(
            f"Mean Confidence: "
            f"{mean(a.confidence for a in assessments):.2%}"
        )

        print(
            f"Mean Successful Wall Time: "
            f"{mean(r.wall_time for r in successful):.2f}s"
        )

        print(
            f"Successful Response Tokens: "
            f"{sum(a.total_tokens for a in assessments)}"
        )

    print(
        f"Total Wall Time: "
        f"{sum(r.wall_time for r in results):.2f}s"
    )

    print("\nSample Results:")

    for result in results:

        expected = (
            result.sample.expected_level.value
            if result.sample.expected_level is not None
            else "N/A"
        )

        predicted = (
            result.assessment.estimated_level.value
            if result.assessment is not None
            else "FAILED"
        )

        print(
            f"  {result.sample.sample_id:<10} "
            f"Expected: {expected:<5} "
            f"Predicted: {predicted:<8} "
            f"Distance: {result.level_distance}"
        )


# ==========================================
# ENTRY POINT
# ==========================================

def main() -> None:

    parser = argparse.ArgumentParser(
        description="Evaluate CEFR assessment quality."
    )

    parser.add_argument(
        "--model",
        default=MODEL_NAME,
        help="Ollama model name.",
    )

    parser.add_argument(
        "--sample",
        choices=[
            sample.sample_id
            for sample in CEFR_EVALUATION_DATASET
        ],
        help="Evaluate one sample only.",
    )

    args = parser.parse_args()

    configure_logging()

    samples = [
        sample
        for sample in CEFR_EVALUATION_DATASET
        if args.sample is None
        or sample.sample_id == args.sample
    ]

    results: list[EvaluationResult] = []

    print(f"Model: {args.model}")
    print(f"Samples: {len(samples)}")

    for sample in samples:

        result = evaluate_sample(
            sample=sample,
            model_name=args.model,
        )

        results.append(result)

        print_result(result)

    print_summary(results)


if __name__ == "__main__":

    main()