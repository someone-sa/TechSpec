
import pytest

from evidence_processor import (
    create_student_profile,
    process_answer,
    get_evidence_summary,
    get_answered_question_ids
)


@pytest.fixture
def question():
    return {
        "id": "G01",
        "stage": "exploration",
        "options": [
            {
                "id": "A",
                "text": "Build a software feature",
                "evidence": [
                    {"property": "programming", "strength": 3},
                    {"property": "application_development", "strength": 2}
                ]
            },
            {
                "id": "B",
                "text": "Analyze information",
                "evidence": [
                    {"property": "data_analysis", "strength": 3}
                ]
            }
        ]
    }


@pytest.fixture
def profile():
    return create_student_profile()


def test_selected_option_evidence_is_recorded(profile, question):

    process_answer(profile, question, "A")

    summary = get_evidence_summary(profile)

    assert summary["programming"]["total_strength"] == 3
    assert summary["application_development"]["total_strength"] == 2


def test_unselected_option_evidence_is_not_recorded(profile, question):

    process_answer(profile, question, "A")

    assert "data_analysis" not in profile["evidence"]


def test_answered_question_is_recorded(profile, question):

    process_answer(profile, question, "A")

    answered_ids = get_answered_question_ids(profile)

    assert "G01" in answered_ids


def test_selected_option_updates_only_its_evidence(profile, question):

    process_answer(profile, question, "B")

    summary = get_evidence_summary(profile)

    assert "data_analysis" in summary
    assert summary["data_analysis"]["total_strength"] == 3

    assert "programming" not in profile["evidence"]
    assert "application_development" not in profile["evidence"]


def test_evidence_count_is_updated(profile, question):

    process_answer(profile, question, "A")

    summary = get_evidence_summary(profile)

    assert summary["programming"]["count"] == 1
    assert summary["application_development"]["count"] == 1


def test_evidence_average_is_correct(profile, question):

    process_answer(profile, question, "A")

    summary = get_evidence_summary(profile)

    assert summary["programming"]["total_strength"] / summary["programming"]["count"] == 3


def test_answered_question_is_not_duplicated(profile, question):

    process_answer(profile, question, "A")

    answered_ids = get_answered_question_ids(profile)

    assert answered_ids.count("G01") == 1
