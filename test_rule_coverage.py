
import pytest

from inference_engine import (
    load_knowledge_base,
    run_inference
)

from evidence_processor import create_student_profile


def create_test_profile(properties):
    """
    Create a synthetic adaptive profile.

    Each property value represents its average evidence strength.
    """

    profile = create_student_profile()

    for property_name, strength in properties.items():
        profile["evidence"][property_name] = {
            "total_strength": strength,
            "count": 1,
            "max_strength": 3,
            "observations": []
        }

    return profile


TEST_CASES = {
    "AI": {
        "intelligent_models": 2.4,
        "programming": 2.4,
        "data_analysis": 1.8
    },

    "DS": {
        "statistics": 2.4,
        "data_analysis": 2.4,
        "mathematics": 1.8
    },

    "CY": {
        "security": 2.4,
        "technical_investigation": 2.4,
        "networking": 1.8
    },

    "SE": {
        "system_design": 2.4,
        "programming": 2.4,
        "application_development": 1.8
    },

    "WD": {
        "web_technologies": 2.4,
        "programming": 1.8,
        "application_development": 1.8
    },

    "MD": {
        "mobile_features": 2.4,
        "application_development": 2.4,
        "programming": 1.8
    },

    "NW": {
        "networking": 2.4,
        "infrastructure": 2.4,
        "technical_investigation": 1.8
    },

    "CL": {
        "infrastructure": 2.4,
        "system_design": 2.4,
        "automation": 1.8
    }
}

RULE_SPECIALIZATIONS = {
    "R1": "AI", "R2": "AI", "R3": "AI",
    "R4": "DS", "R5": "DS", "R6": "DS",
    "R7": "CY", "R8": "CY", "R9": "CY",
    "R10": "SE", "R11": "SE", "R12": "SE",
    "R13": "WD", "R14": "WD", "R15": "WD",
    "R16": "MD", "R17": "MD", "R18": "MD",
    "R19": "NW", "R20": "NW", "R21": "NW",
    "R22": "CL", "R23": "CL", "R24": "CL",
}


@pytest.fixture
def knowledge_base():
    return load_knowledge_base()


@pytest.mark.parametrize(
    "target,properties",
    list(TEST_CASES.items()),
    ids=list(TEST_CASES.keys())
)
def test_specialization_rule_coverage(
    target,
    properties,
    knowledge_base
):

    profile = create_test_profile(properties)

    result = run_inference(
        profile,
        knowledge_base
    )

    recommended = result["recommended_specializations"]

    assert target in recommended, (
        f"Target {target} was not detected. "
        f"Recommendations: {recommended}"
    )

    assert recommended == [target], (
        f"Expected only {target}, "
        f"but got {recommended}"
    )


@pytest.mark.parametrize(
    "rule_id,specialization",
    RULE_SPECIALIZATIONS.items(),
    ids=RULE_SPECIALIZATIONS.keys()
)
def test_each_rule_matches_its_expected_specialization(
    rule_id,
    specialization,
    knowledge_base
):
    rule = next(
        rule
        for rule in knowledge_base["rules"]
        if rule["id"] == rule_id
    )
    profile = create_test_profile({
        condition["property"]: 3
        for condition in rule["conditions"]
    })

    result = run_inference(profile, knowledge_base)
    matched_rule = next(
        matched
        for matched in result["matched_rules"]
        if matched["id"] == rule_id
    )

    assert rule["specialization"] == specialization
    assert matched_rule["specialization"] == specialization
    assert specialization in result["recommended_specializations"]


@pytest.mark.parametrize(
    "rule_id",
    RULE_SPECIALIZATIONS.keys(),
    ids=RULE_SPECIALIZATIONS.keys()
)
def test_each_rule_fails_when_any_condition_is_missing(
    rule_id,
    knowledge_base
):
    rule = next(
        rule
        for rule in knowledge_base["rules"]
        if rule["id"] == rule_id
    )

    for missing_condition in rule["conditions"]:
        profile = create_test_profile({
            condition["property"]: 3
            for condition in rule["conditions"]
            if condition["property"] != missing_condition["property"]
        })

        matched_rule_ids = {
            matched["id"]
            for matched in run_inference(
                profile,
                knowledge_base
            )["matched_rules"]
        }

        assert rule_id not in matched_rule_ids, (
            f"{rule_id} matched without "
            f"{missing_condition['property']}"
        )
