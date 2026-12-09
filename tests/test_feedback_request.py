"""Tests for GenerateFeedbackRequest cross-field length validation."""

import pytest

from src.models.quiz import QuizQuestion
from src.routes.feedback import GenerateFeedbackRequest


def _sample_question() -> QuizQuestion:
    return QuizQuestion(
        prompt="What is Stellar?",
        options=["A network", "A database"],
        correct_index=0,
        explanation="Stellar is a payment network.",
    )


def test_feedback_request_matching_lengths_valid():
    """Accepts request when questions, user_answers, and correct_answers have equal length."""
    req = GenerateFeedbackRequest(
        quiz_id="q1",
        questions=[_sample_question(), _sample_question()],
        user_answers=[0, 1],
        correct_answers=[0, 0],
    )
    assert len(req.questions) == 2


def test_feedback_request_mismatched_user_answers_raises():
    """Rejects request when user_answers length differs from questions length."""
    with pytest.raises(ValueError, match="Mismatched lengths"):
        GenerateFeedbackRequest(
            quiz_id="q1",
            questions=[_sample_question(), _sample_question()],
            user_answers=[0],
            correct_answers=[0, 0],
        )


def test_feedback_request_mismatched_correct_answers_raises():
    """Rejects request when correct_answers length differs from questions length."""
    with pytest.raises(ValueError, match="Mismatched lengths"):
        GenerateFeedbackRequest(
            quiz_id="q1",
            questions=[_sample_question()],
            user_answers=[0],
            correct_answers=[0, 1],
        )
