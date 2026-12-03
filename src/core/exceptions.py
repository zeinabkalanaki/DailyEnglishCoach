class DailyEnglishCoachError(Exception):
    """Base exception for DailyEnglishCoach."""


class AIServiceError(DailyEnglishCoachError):
    """Base exception for AI service failures."""


class AIConnectionError(AIServiceError):
    """Raised when the AI server is unavailable."""


class AIResponseError(AIServiceError):
    """Raised when the AI response is invalid."""


class AIEmptyResponseError(AIResponseError):
    """Raised when the AI returns an empty response."""


class AIStructuredOutputError(AIResponseError):
    """Raised when structured output validation fails."""

class AIEvidenceValidationError(AIResponseError):
    """Raised when AI evidence is not grounded in the original source text."""


class TranslationServiceError(AIServiceError):
    """Raised when translation fails."""


class VocabularyServiceError(AIServiceError):
    """Raised when vocabulary analysis fails."""


class DatabaseError(DailyEnglishCoachError):
    """Base exception for database failures."""

class TextDifficultyAssessmentServiceError(AIServiceError):
    """Raised when text difficulty assessment fails."""