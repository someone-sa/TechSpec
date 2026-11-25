
import pytest

from explanation import generate_explanation
from scoring import calculate_hybrid_score, calculate_specialization_score
from inference_engine import load_knowledge_base


@pytest.fixture
def knowledge_base():
    return load_knowledge_base()


@pytest.fixture
def adaptive_profile():
    return {
        "responses": [],
        "evidence": {
            "programming": {
                "total_strength": 6,
                "count": 2,
                "max_strength": 3,
                "observations": [
                    {"question_id": "G01", "strength": 3},
                    {"question_id": "S01", "strength": 3}
                ]
            },
            "application_development": {
                "total_strength": 2,
                "count": 1,
                "max_strength": 2,
                "observations": [
                    {"question_id": "G03", "strength": 2}
                ]
            }
        },
        "diagnostics": {
            "experience": [
                {"question_id": "V01", "value": "beginner"}
            ],
            "fatigue": [
                {"question_id": "V06", "value": "high"}
            ]
        }
    }


@pytest.fixture
def legacy_profile():
    return {
        "programming": {
            "interest": 4,
            "dislike": 0
        },
        "application_development": {
            "interest": 3,
            "dislike": 0
        }
    }


@pytest.fixture
def adaptive_result(adaptive_profile, knowledge_base):

    score = calculate_specialization_score(
        adaptive_profile,
        "SE",
        knowledge_base
    )

    return generate_explanation(
        adaptive_profile,
        "SE",
        knowledge_base,
        [],
        score
    )


def test_adaptive_explanation_score(
    adaptive_result,
    adaptive_profile,
    knowledge_base
):

    expected_score = calculate_specialization_score(
        adaptive_profile,
        "SE",
        knowledge_base
    )

    assert adaptive_result["score"] == expected_score


def test_adaptive_explanation_factors(adaptive_result):

    assert adaptive_result["coverage"] > 0
    assert len(adaptive_result["positive_factors"]) == 2
    assert adaptive_result["negative_factors"] == []


def test_adaptive_explanation_identifies_profile_type(
    adaptive_result
):

    assert adaptive_result["is_adaptive_profile"] is True


def test_diagnostic_notes_are_generated(adaptive_result):

    assert "experience" in adaptive_result["diagnostic_notes"]


def test_unknown_properties_are_not_evidence(adaptive_result):

    assert all(
        factor["property_key"] != "mathematics"
        for factor in adaptive_result["positive_factors"]
    )


def test_legacy_profile_compatibility(
    legacy_profile,
    knowledge_base
):

    result = generate_explanation(
        legacy_profile,
        "SE",
        knowledge_base,
        [],
        90
    )

    assert result["is_adaptive_profile"] is False
    assert len(result["positive_factors"]) == 2


def test_explanation_uses_hybrid_score_and_only_its_specialization_rules(
    adaptive_profile,
    knowledge_base
):
    matched_rules = [
        {"id": "R13", "specialization": "WD"},
        {"id": "R19", "specialization": "NW"}
    ]
    hybrid_score = calculate_hybrid_score(
        adaptive_profile,
        "WD",
        knowledge_base
    )

    result = generate_explanation(
        adaptive_profile,
        "WD",
        knowledge_base,
        matched_rules,
        hybrid_score
    )

    assert result["score"] == hybrid_score
    assert [
        rule["id"]
        for rule in result["matched_rules"]
    ] == ["R13"]
