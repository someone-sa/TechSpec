
from inference_engine import (
    load_knowledge_base,
    get_student_value,
    evaluate_condition,
    run_inference
)


knowledge_base = load_knowledge_base()

profile = {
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

# Known property
assert get_student_value(profile, "programming") == 3

# Unknown property
assert get_student_value(profile, "mathematics") is None

# Known property satisfies the condition
assert evaluate_condition(
    {
        "property": "programming",
        "operator": ">=",
        "value": 2
    },
    profile
)

# Unknown property does not satisfy the condition
assert not evaluate_condition(
    {
        "property": "mathematics",
        "operator": ">=",
        "value": 2
    },
    profile
)

result = run_inference(profile, knowledge_base)

assert isinstance(result["matched_rules"], list)
assert isinstance(
    result["recommended_specializations"],
    list
)

print("Inference Engine: All tests passed!")
print("Matched rules:", len(result["matched_rules"]))
print(
    "Recommended specializations:",
    result["recommended_specializations"]
)
