
from inference_engine import load_knowledge_base
from scoring import calculate_all_scores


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


# Calculate scores
scores = calculate_all_scores(
    student_profile,
    knowledge_base
)


# Display results
print("Specialization Compatibility Scores:")
print("-------------------------------------")

for specialization, score in scores.items():
    name = knowledge_base["specializations"][specialization]["name"]

    print(f"{name}: {score}%")
