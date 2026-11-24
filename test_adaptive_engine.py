
from adaptive_engine import (
    load_questions,
    select_next_question,
    get_questionnaire_status
)

from evidence_processor import (
    create_student_profile,
    process_answer
)

from inference_engine import load_knowledge_base


questions_data = load_questions()
knowledge_base = load_knowledge_base()

profile = create_student_profile()

# The first question should belong to exploration.
first_question = select_next_question(
    questions_data,
    profile,
    knowledge_base
)

assert first_question is not None
assert first_question["stage"] == "exploration"

print("First question:", first_question["id"])

# Simulate answering the first question.
process_answer(profile, first_question, "A")

# The engine should not repeat the answered question.
second_question = select_next_question(
    questions_data,
    profile,
    knowledge_base
)

assert second_question is not None
assert second_question["id"] != first_question["id"]

print("Second question:", second_question["id"])

status = get_questionnaire_status(
    profile,
    questions_data
)

print("Answered:", status["answered"])
print("Stage counts:", status["stage_counts"])

print("Adaptive Engine: Basic tests passed!")
