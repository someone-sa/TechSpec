
from scoring import (
    get_property_value,
    calculate_fit_score,
    calculate_overall_score,
    calculate_specialization_score,
    calculate_specialization_coverage,
    calculate_all_scores,
    calculate_all_fit_scores,
    calculate_all_coverages
)

from inference_engine import (
    load_knowledge_base,
    get_student_value,
    evaluate_condition,
    run_inference
)


knowledge_base = load_knowledge_base()


# ==========================================
# Test 1: Empty profile
# ==========================================

empty_profile = {
    "responses": [],
    "evidence": {},
    "diagnostics": {}
}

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


# ==========================================
# Test 2: Evidence interpretation
# ==========================================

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


# ==========================================
# Test 3: Fit Score
# ==========================================

fit_score = calculate_fit_score(
    profile,
    "SE",
    knowledge_base
)

assert fit_score == 100

print("Software Engineering Fit Score:", fit_score)


# ==========================================
# Test 4: Coverage
# ==========================================

coverage = calculate_specialization_coverage(
    profile,
    "SE",
    knowledge_base
)

assert 0 < coverage < 100

print("Software Engineering Coverage:", coverage)


# ==========================================
# Test 5: Overall Score
# ==========================================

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

# Backward compatibility
assert calculate_specialization_score(
    profile,
    "SE",
    knowledge_base
) == overall_score

print("Software Engineering Overall Score:", overall_score)


# ==========================================
# Test 6: Unknown properties remain unknown
# ==========================================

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


# ==========================================
# Test 7: Inference with empty evidence
# ==========================================

inference_result = run_inference(
    empty_profile,
    knowledge_base
)

assert inference_result["matched_rules"] == []
assert inference_result["recommended_specializations"] == []


# ==========================================
# Test 8: Ranking consistency
# ==========================================

all_scores = calculate_all_scores(
    profile,
    knowledge_base
)

assert list(all_scores.values()) == sorted(
    all_scores.values(),
    reverse=True
)


# ==========================================
# Test 9: Score boundaries
# ==========================================

for score in all_scores.values():
    assert 0 <= score <= 100

for score in fit_scores.values():
    assert 0 <= score <= 100

for item in coverages.values():
    assert 0 <= item <= 100


print("\nScoring and Inference: All tests passed!")
