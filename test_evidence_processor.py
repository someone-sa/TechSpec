
from evidence_processor import (
    create_student_profile,
    process_answer,
    get_evidence_summary,
    get_answered_question_ids
)

question = {
    "id": "G01",
    "stage": "exploration",
    "options": [
        {
            "id": "A",
            "text": "Build a software feature",
            "evidence": [
                {"property": "programming", "strength": 3},
                {"property": "application_development", "strength": 2}
            ]
        },
        {
            "id": "B",
            "text": "Analyze information",
            "evidence": [
                {"property": "data_analysis", "strength": 3}
            ]
        }
    ]
}

profile = create_student_profile()

process_answer(profile, question, "A")

summary = get_evidence_summary(profile)

assert summary["programming"]["total_strength"] == 3
assert summary["application_development"]["total_strength"] == 2

assert "data_analysis" not in profile["evidence"]

assert "G01" in get_answered_question_ids(profile)

print("Evidence Processor: All tests passed!")
print(summary)
