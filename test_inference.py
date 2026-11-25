
import pytest

from inference_engine import (
    load_knowledge_base,
    get_student_value,
    evaluate_condition,
    run_inference
)


@pytest.fixture
def knowledge_base():
    return load_knowledge_base()


@pytest.fixture
def profile():
    return {
        "responses": [],
        "evidence": {
            "programming": {
                "total_strength": 9,
                "count": 3,
                "max_strength": 3,
                "observations": []
            }
        },
        "diagnostics": {}
    }


def test_known_property_returns_average(profile):

    assert get_student_value(
        profile,
        "programming"
    ) == 3


def test_unknown_property_returns_none(profile):

    assert get_student_value(
        profile,
        "mathematics"
    ) is None


def test_greater_than_or_equal_condition(profile):

    condition = {
        "property": "programming",
        "operator": ">=",
        "value": 2
    }

    assert evaluate_condition(condition, profile)


def test_unknown_property_does_not_satisfy_condition(profile):

    condition = {
        "property": "mathematics",
        "operator": ">=",
        "value": 2
    }

    assert not evaluate_condition(condition, profile)


@pytest.mark.parametrize(
    "operator,value,expected",
    [
        (">=", 3, True),
        (">=", 4, False),
        ("<=", 3, True),
        ("<=", 2, False),
        ("==", 3, True),
        ("==", 2, False),
        (">", 2, True),
        (">", 3, False),
        ("<", 4, True),
        ("<", 3, False)
    ]
)
def test_comparison_operators(
    profile,
    operator,
    value,
    expected
):

    condition = {
        "property": "programming",
        "operator": operator,
        "value": value
    }

    assert evaluate_condition(
        condition,
        profile
    ) is expected


def test_inference_returns_expected_structure(
    profile,
    knowledge_base
):

    result = run_inference(
        profile,
        knowledge_base
    )

    assert isinstance(result["matched_rules"], list)

    assert isinstance(
        result["recommended_specializations"],
        list
    )


def test_inference_with_empty_evidence(knowledge_base):

    empty_profile = {
        "responses": [],
        "evidence": {},
        "diagnostics": {}
    }

    result = run_inference(
        empty_profile,
        knowledge_base
    )

    assert result["matched_rules"] == []
    assert result["recommended_specializations"] == []
