
from inference_engine import load_knowledge_base, run_inference
from scoring import calculate_all_scores
from explanation import generate_explanation


# Load knowledge base
knowledge_base = load_knowledge_base()


# Example student profile
student_profile = {
    "mathematics": {"interest": 3, "dislike": 0},
    "statistics": {"interest": 2, "dislike": 0},
    "data_analysis": {"interest": 3, "dislike": 0},
    "programming": {"interest": 4, "dislike": 0},
    "algorithms": {"interest": 3, "dislike": 0},
    "security": {"interest": 0, "dislike": 0},
    "networking": {"interest": 0, "dislike": 0},
    "ui_ux_design": {"interest": 0, "dislike": 0},
    "application_development": {"interest": 0, "dislike": 0},
    "infrastructure": {"interest": 0, "dislike": 0},
    "technical_investigation": {"interest": 0, "dislike": 0},
    "automation": {"interest": 0, "dislike": 0},
    "intelligent_models": {"interest": 4, "dislike": 0},
    "system_design": {"interest": 0, "dislike": 0},
    "web_technologies": {"interest": 0, "dislike": 0},
    "mobile_features": {"interest": 0, "dislike": 0}
}


# Run inference
inference_results = run_inference(
    student_profile,
    knowledge_base
)


# Calculate scores
scores = calculate_all_scores(
    student_profile,
    knowledge_base
)


# Get the highest-scoring specialization
best_specialization = max(
    scores,
    key=scores.get
)


# Generate explanation
explanation = generate_explanation(
    student_profile,
    best_specialization,
    knowledge_base,
    inference_results["matched_rules"],
    scores[best_specialization]
)


# Display explanation
print("Specialization:", explanation["specialization"]["name"])
print("Score:", explanation["score"], "%")

print("\nMatched Rules:")

for rule in explanation["matched_rules"]:
    print(rule["id"], "-", rule["explanation"])

print("\nPositive Factors:")

for factor in explanation["positive_factors"]:
    print(factor)

print("\nNegative Factors:")

for factor in explanation["negative_factors"]:
    print(factor)
