
from explanation import generate_explanation
from scoring import calculate_specialization_score
from inference_engine import load_knowledge_base


knowledge_base = load_knowledge_base()

# Test 1: Adaptive evidence profile
profile = {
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

score = calculate_specialization_score(
    profile,
    "SE",
    knowledge_base
)

result = generate_explanation(
    profile,
    "SE",
    knowledge_base,
    [],
    score
)

assert result["score"] == score
assert result["coverage"] > 0
assert len(result["positive_factors"]) == 2
assert result["negative_factors"] == []
assert result["is_adaptive_profile"] is True
assert "experience" in result["diagnostic_notes"]

print("Adaptive explanation:", result)


# Test 2: Unknown properties must not appear as evidence.
assert all(
    factor["property_key"] != "mathematics"
    for factor in result["positive_factors"]
)


# Test 3: Legacy profile compatibility
legacy_profile = {
    "programming": {
        "interest": 4,
        "dislike": 0
    },
    "application_development": {
        "interest": 3,
        "dislike": 0
    }
}

legacy_result = generate_explanation(
    legacy_profile,
    "SE",
    knowledge_base,
    [],
    90
)

assert legacy_result["is_adaptive_profile"] is False
assert len(legacy_result["positive_factors"]) == 2

print("Legacy explanation: Passed!")
print("Explanation: All tests passed!")
