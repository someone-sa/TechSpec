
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
