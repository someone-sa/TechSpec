
import pytest

from scoring import (
    get_property_value,
    calculate_fit_score,
    calculate_overall_score,
    calculate_specialization_score,
    calculate_specialization_coverage,
    calculate_all_scores,
    calculate_all_hybrid_scores,
    calculate_all_fit_scores,
    calculate_all_coverages
)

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
def empty_profile():
    return {
        "responses": [],
        "evidence": {},
        "diagnostics": {}
    }


@pytest.fixture
def profile():
    return {
        "responses": [],
        "evidence": {
            "programming": {
                "total_strength": 6,
                "count": 2,
                "max_strength": 3,
                "observations": []
            }
        },
        "diagnostics": {}
    }


def test_empty_profile_scores(
    empty_profile,
    knowledge_base
):

    scores = calculate_all_scores(
        empty_profile,
        knowledge_base
    )

    fit_scores = calculate_all_fit_scores(
        empty_profile,
        knowledge_base
    )

    coverages = calculate_all_coverages(
        empty_profile,
        knowledge_base
    )

    assert all(score == 0 for score in scores.values())
    assert all(score == 0 for score in fit_scores.values())
    assert all(coverage == 0 for coverage in coverages.values())


def test_evidence_interpretation(profile):

    value, maximum = get_property_value(
        profile,
        "programming"
    )

    assert value == 3
    assert maximum == 3

    assert get_student_value(
        profile,
        "programming"
    ) == 3


def test_fit_score(profile, knowledge_base):

    fit_score = calculate_fit_score(
        profile,
        "SE",
        knowledge_base
    )

    assert fit_score == 100


def test_specialization_coverage(
    profile,
    knowledge_base
):

    coverage = calculate_specialization_coverage(
        profile,
        "SE",
        knowledge_base
    )

    assert 0 < coverage < 100


def test_overall_score_and_backward_compatibility(
    profile,
    knowledge_base
):

    fit_score = calculate_fit_score(
        profile,
        "SE",
        knowledge_base
    )

    coverage = calculate_specialization_coverage(
        profile,
        "SE",
        knowledge_base
    )

    overall_score = calculate_overall_score(
        profile,
        "SE",
        knowledge_base
    )

    expected_score = round(
        fit_score * coverage / 100,
        2
    )

    assert overall_score == expected_score
    assert overall_score < fit_score

    assert calculate_specialization_score(
        profile,
        "SE",
        knowledge_base
    ) == overall_score


def test_unknown_properties_remain_unknown(
    empty_profile
):

    assert get_student_value(
        empty_profile,
        "mathematics"
    ) is None

    condition = {
        "property": "mathematics",
        "operator": ">=",
        "value": 2
    }

    assert evaluate_condition(
        condition,
        empty_profile
    ) is False


def test_inference_with_empty_evidence(
    empty_profile,
    knowledge_base
):

    result = run_inference(
        empty_profile,
        knowledge_base
    )

    assert result["matched_rules"] == []
    assert result["recommended_specializations"] == []


def test_ranking_consistency(
    profile,
    knowledge_base
):

    all_scores = calculate_all_scores(
        profile,
        knowledge_base
    )

    assert list(all_scores.values()) == sorted(
        all_scores.values(),
        reverse=True
    )


def test_hybrid_ranking_is_independent_of_matched_rules(
    knowledge_base
):
    profile = {
        "responses": [],
        "evidence": {},
        "diagnostics": {}
    }

    values = {
        property_info["key"]: 1
        for property_info in knowledge_base["properties"].values()
    }
    values.update({
        "web_technologies": 3,
        "infrastructure": 2,
        "system_design": 3,
        "automation": 1,
        "technical_investigation": 2,
        "security": 2,
        "networking": 3,
        "programming": 2,
        "application_development": 2
    })

    for property_name, strength in values.items():
        profile["evidence"][property_name] = {
            "total_strength": strength,
            "count": 1,
            "max_strength": 3,
            "observations": []
        }

    inference = run_inference(profile, knowledge_base)
    hybrid_scores = calculate_all_hybrid_scores(
        profile,
        knowledge_base
    )

    assert [
        rule["id"]
        for rule in inference["matched_rules"]
    ] == ["R13"]
    assert inference["recommended_specializations"] == ["WD"]
    assert next(iter(hybrid_scores)) == "NW"


def test_score_boundaries(
    profile,
    knowledge_base
):

    all_scores = calculate_all_scores(
        profile,
        knowledge_base
    )

    fit_scores = calculate_all_fit_scores(
        profile,
        knowledge_base
    )

    coverages = calculate_all_coverages(
        profile,
        knowledge_base
    )

    for score in all_scores.values():
        assert 0 <= score <= 100

    for score in fit_scores.values():
        assert 0 <= score <= 100

    for coverage in coverages.values():
        assert 0 <= coverage <= 100
