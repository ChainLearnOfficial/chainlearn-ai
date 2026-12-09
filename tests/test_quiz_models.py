"""Tests for QuizQuestion model validation."""

import pytest

from src.models.quiz import QuizQuestion


def test_quiz_question_valid_correct_index():
    """Accepts correct_index within [0, len(options) - 1]."""
    q = QuizQuestion(
        prompt="What is Stellar?",
        options=["A network", "A database", "A browser"],
        correct_index=2,
        explanation="Stellar is a payment network.",
    )
    assert q.correct_index == 2


def test_quiz_question_correct_index_equal_to_options_length_raises():
    """Rejects correct_index == len(options)."""
    with pytest.raises(ValueError, match="correct_index"):
        QuizQuestion(
            prompt="What is Stellar?",
            options=["A", "B", "C", "D"],
            correct_index=4,
        )


def test_quiz_question_correct_index_exceeding_options_length_raises():
    """Rejects correct_index > len(options)."""
    with pytest.raises(ValueError, match="correct_index"):
        QuizQuestion(
            prompt="What is Stellar?",
            options=["A", "B"],
            correct_index=10,
        )
