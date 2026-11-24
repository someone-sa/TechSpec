

from inference_engine import run_inference, load_knowledge_base


# Load the knowledge base
knowledge_base = load_knowledge_base()


# Example student profile
student_profile = {
    "mathematics": 0,
    "statistics": 0,
    "data_analysis": 0,
    "programming": 2,
    "algorithms": 0,
    "security": 0,
    "networking": 4,
    "ui_ux_design": 0,
    "application_development": 0,
    "infrastructure": 4,
    "technical_investigation": 3,
    "automation": 0,
    "intelligent_models": 0,
    "system_design": 0,
    "web_technologies": 0,
    "mobile_features": 0
}

# Run inference
results = run_inference(student_profile, knowledge_base)


# Display results
print("Matched Rules:")

for rule in results["matched_rules"]:
    print(rule["id"], "-", rule["specialization"])


print("\nRecommended Specializations:")

for specialization in results["recommended_specializations"]:
    print(specialization)
