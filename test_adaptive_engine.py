
import pytest

from adaptive_engine import (
    load_questions,
    select_next_question,
    get_questionnaire_status,
    has_sufficient_evidence,
    calculate_path_scores,
    calculate_rule_gain,
    _calculate_information_gain,
    _count_diagnostic_values
)

from evidence_processor import (
    create_student_profile,
    process_answer
)

from inference_engine import (
    load_knowledge_base,
    run_inference
)


@pytest.fixture
def questions_data():
    return load_questions()


@pytest.fixture
def knowledge_base():
    return load_knowledge_base()


@pytest.fixture
def profile():
    return create_student_profile()


def test_first_question_belongs_to_exploration(
    questions_data,
    knowledge_base,
    profile
):
    question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )

    assert question is not None
    assert question["stage"] == "exploration"


def test_engine_does_not_repeat_answered_question(
    questions_data,
    knowledge_base,
    profile
):
    first_question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )

    process_answer(profile, first_question, "A")

    second_question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )

    assert second_question is not None
    assert second_question["id"] != first_question["id"]


def test_questionnaire_status(
    questions_data,
    knowledge_base,
    profile
):
    question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )

    process_answer(profile, question, "A")

    status = get_questionnaire_status(
        profile,
        questions_data
    )

    assert status["answered"] == 1
    assert status["remaining"] == (
        status["maximum"] - 1
    )


def test_diagnostic_values_are_counted_correctly():

    diagnostics = {
        "openness": "high",
        "post_experience": "engagement"
    }

    assert _count_diagnostic_values(diagnostics) == 2


def test_nested_diagnostic_values_are_counted_correctly():

    diagnostics = {
        "group_1": {
            "openness": "high",
            "experience": "low"
        },
        "group_2": {
            "post_experience": "engagement"
        }
    }

    assert _count_diagnostic_values(diagnostics) == 3


def test_diagnostic_counter_ignores_empty_values():

    diagnostics = {
        "openness": "high",
        "experience": None,
        "other": ""
    }

    assert _count_diagnostic_values(diagnostics) == 1


def test_diagnostic_counter_ignores_question_id_metadata():

    diagnostics = {
        "experience": [
            {
                "question_id": "V01",
                "value": "low"
            }
        ]
    }

    assert _count_diagnostic_values(diagnostics) == 1


def test_early_stopping_requires_minimum_answers(
    knowledge_base,
    profile
):
    profile["responses"] = [
        {"question_id": f"Q{i}", "stage": "deepening"}
        for i in range(14)
    ]

    profile["diagnostics"] = {
        "openness": "high",
        "experience": "low"
    }

    assert has_sufficient_evidence(
        profile,
        knowledge_base,
        minimum_questions=15
    ) is False


def test_early_stopping_requires_matched_rule(
    knowledge_base,
    profile
):
    profile["responses"] = [
        {"question_id": f"Q{i}", "stage": "deepening"}
        for i in range(15)
    ]

    profile["diagnostics"] = {
        "openness": "high",
        "experience": "low"
    }

    # No evidence means no knowledge rule should match.
    assert run_inference(
        profile,
        knowledge_base
    )["matched_rules"] == []

    assert has_sufficient_evidence(
        profile,
        knowledge_base,
        minimum_questions=15
    ) is False


def test_early_stopping_does_not_count_one_diagnostic_twice(
    questions_data,
    knowledge_base,
    profile
):
    profile["responses"] = [
        {"question_id": f"Q{i}", "stage": "deepening"}
        for i in range(14)
    ]

    diagnostic_question = next(
        question
        for question in questions_data["questions"]
        if question["id"] == "V07"
    )
    process_answer(profile, diagnostic_question, "A")

    profile["evidence"] = {
        "web_technologies": {
            "total_strength": 3,
            "count": 1
        },
        "programming": {
            "total_strength": 2,
            "count": 1
        },
        "application_development": {
            "total_strength": 2,
            "count": 1
        }
    }

    assert len(profile["responses"]) == 15
    assert len(profile["diagnostics"]["aversion_area"]) == 1
    assert has_sufficient_evidence(
        profile,
        knowledge_base,
        minimum_questions=15,
        minimum_diagnostics=2
    ) is False


def test_selector_continues_after_evidence_is_sufficient(
    questions_data,
    knowledge_base,
    profile
):
    exploration_questions = [
        question for question in questions_data["questions"]
        if question["stage"] == "exploration"
    ][:6]
    deepening_questions = [
        question for question in questions_data["questions"]
        if question["stage"] == "deepening"
    ][:8]
    validation_questions = [
        question for question in questions_data["questions"]
        if question["id"] in {"V01", "V02"}
    ]

    profile["responses"] = [
        {
            "question_id": question["id"],
            "stage": question["stage"],
            "selected_option": question["options"][0]["id"]
        }
        for question in exploration_questions + deepening_questions
    ]

    for question in validation_questions:
        process_answer(profile, question, "A")

    profile["evidence"] = {
        "web_technologies": {
            "total_strength": 3,
            "count": 1
        },
        "programming": {
            "total_strength": 2,
            "count": 1
        },
        "application_development": {
            "total_strength": 2,
            "count": 1
        }
    }

    assert has_sufficient_evidence(
        profile,
        knowledge_base,
        minimum_questions=15,
        minimum_diagnostics=2
    ) is True

    next_question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )

    assert next_question is not None
    assert next_question["id"] not in {
        response["question_id"]
        for response in profile["responses"]
    }


def test_final_review_questions_are_diagnostic_only_and_selected_in_order(
    questions_data,
    knowledge_base,
    profile
):
    answered_questions = []
    for stage, count in (
        ("exploration", 6),
        ("deepening", 8),
        ("validation", 4)
    ):
        stage_questions = [
            question
            for question in questions_data["questions"]
            if question["stage"] == stage
        ]
        answered_questions.extend(stage_questions[:count])

    for question in answered_questions:
        process_answer(
            profile,
            question,
            question["options"][0]["id"]
        )

    assert len(profile["responses"]) == 18

    first_review_question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )
    assert first_review_question["id"] == "F01"

    evidence_before_review = {
        name: (item["total_strength"], item["count"])
        for name, item in profile["evidence"].items()
    }

    process_answer(profile, first_review_question, "I")

    second_review_question = select_next_question(
        questions_data,
        profile,
        knowledge_base
    )
    assert second_review_question["id"] == "F02"

    process_answer(profile, second_review_question, "B")

    evidence_after_review = {
        name: (item["total_strength"], item["count"])
        for name, item in profile["evidence"].items()
    }

    assert evidence_after_review == evidence_before_review
    assert profile["diagnostics"]["alternative_specialization"][0][
        "value"
    ] == "غير محدد"
    assert profile["diagnostics"]["alternative_interest"][0][
        "value"
    ] == "مهتم"
    assert len(profile["responses"]) == 20
    assert select_next_question(
        questions_data,
        profile,
        knowledge_base
    ) is None


def test_path_scores_are_returned(
    knowledge_base,
    profile
):
    scores = calculate_path_scores(
        profile,
        knowledge_base
    )

    expected_paths = {
        "software",
        "data",
        "infrastructure",
        "security",
        "design"
    }

    assert set(scores.keys()) == expected_paths
    assert all(
        isinstance(value, (int, float))
        for value in scores.values()
    )


def test_rule_gain_is_non_negative(
    questions_data,
    knowledge_base,
    profile
):
    question = next(
        question
        for question in questions_data["questions"]
        if question.get("options")
        and any(
            option.get("evidence")
            for option in question["options"]
        )
    )

    gain = calculate_rule_gain(
        question,
        profile,
        knowledge_base
    )

    assert gain >= 0


def test_information_gain_uses_properties_of_each_option(
    questions_data,
    profile
):
    question = next(
        question for question in questions_data["questions"]
        if question["id"] == "G01"
    )

    assert _calculate_information_gain(
        question,
        profile
    ) == 2


def test_maximum_question_limit(
    questions_data,
    knowledge_base,
    profile
):
    maximum = questions_data["settings"]["maximum_questions"]

    profile["responses"] = [
        {
            "question_id": f"Q{i}",
            "stage": "deepening"
        }
        for i in range(maximum)
    ]

    assert select_next_question(
        questions_data,
        profile,
        knowledge_base
    ) is None
