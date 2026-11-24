
from scoring import (
    calculate_specialization_score,
    calculate_specialization_coverage,
    calculate_all_scores
)

from inference_engine import (
    load_knowledge_base,
    get_student_value,
    evaluate_condition,
    run_inference
)


knowledge_base = load_knowledge_base()

# Test 1: Empty profile
empty_profile = {
    "responses": [],
    "evidence": {},
    "diagnostics": {}
}

scores = calculate_all_scores(
    empty_profile,
    knowledge_base
)

assert all(score == 0 for score in scores.values())


# Test 2: Evidence is correctly interpreted
profile = {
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

value = get_student_value(profile, "programming")
assert value == 3

# Programming has a positive weight in Software Engineering.
se_score = calculate_specialization_score(
    profile,
    "SE",
    knowledge_base
)

assert se_score == 100

coverage = calculate_specialization_coverage(
    profile,
    "SE",
    knowledge_base
)

assert 0 < coverage < 100


# Test 3: Unknown properties remain unknown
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


# Test 4: Real inference with empty evidence
inference_result = run_inference(
    empty_profile,
    knowledge_base
)

assert inference_result["matched_rules"] == []
assert inference_result["recommended_specializations"] == []


print("Scoring and Inference: All tests passed!")
print("Software Engineering score:", se_score)
print("Software Engineering coverage:", coverage)
