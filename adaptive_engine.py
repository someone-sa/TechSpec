
import json
from pathlib import Path


# Specializations belonging to each adaptive path.
PATH_SPECIALIZATIONS = {
    "software": ["SE", "WD", "MD"],
    "data": ["DS", "AI"],
    "infrastructure": ["NW", "CL"],
    "security": ["CY"],
    "design": ["WD", "MD", "SE"]
}


def load_questions(file_path="questions.json"):
    with Path(file_path).open("r", encoding="utf-8") as file:
        return json.load(file)


def get_property_weights(knowledge_base):
    """
    Map property names to their specialization weights.
    """
    result = {}

    for property_key, info in knowledge_base["properties"].items():
        result[info["key"]] = knowledge_base["weights"][property_key]

    return result


def calculate_path_scores(student_profile, knowledge_base):
    """
    Estimate which adaptive paths have the strongest evidence.
    This is not the final specialization score.
    """
    property_weights = get_property_weights(knowledge_base)
    path_scores = {}

    for path, specialization_codes in PATH_SPECIALIZATIONS.items():
        score = 0

        for property_name, evidence in student_profile["evidence"].items():

            weights = property_weights.get(property_name, {})

            path_weight = max(
                (weights.get(code, 0) for code in specialization_codes),
                default=0
            )

            score += evidence["total_strength"] * path_weight

        path_scores[path] = score

    return dict(
        sorted(
            path_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )


def get_answered_ids(student_profile):
    return {
        response["question_id"]
        for response in student_profile["responses"]
    }


def get_stage_count(student_profile, stage):
    return sum(
        1 for response in student_profile["responses"]
        if response["stage"] == stage
    )


def get_question_properties(question):
    """
    Get all properties that may be measured by a question.
    """
    properties = set(
        question.get("selection", {}).get("target_properties", [])
    )

    for option in question["options"]:
        for item in option.get("evidence", []):
            properties.add(item["property"])

    return properties


def calculate_question_value(
    question,
    student_profile,
    knowledge_base,
    path_scores
):
    """
    Estimate how useful a question is.

    The score considers:
    - Question priority.
    - Whether it explores promising paths.
    - Whether it measures properties with little evidence.
    """

    selection = question.get("selection", {})
    priority = selection.get("priority", 1)

    eligible_paths = selection.get("eligible_paths", [])

    if not eligible_paths:
        eligible_paths = list(PATH_SPECIALIZATIONS)

    properties = get_question_properties(question)

    evidence = student_profile["evidence"]
    property_weights = get_property_weights(knowledge_base)

    # Prefer questions related to promising paths.
    path_relevance = sum(
        path_scores.get(path, 0)
        for path in eligible_paths
    )

    # Prefer properties that have not been explored enough.
    information_gain = 0

    for property_name in properties:
        count = evidence.get(property_name, {}).get("count", 0)

        information_gain += 1 / (count + 1)

    return (
        priority * 10
        + path_relevance * 0.01
        + information_gain * 3
    )


def has_sufficient_evidence(student_profile):
    """
    Early stopping condition.

    The student must answer at least 15 questions,
    demonstrate evidence across several properties,
    and answer at least two diagnostic questions.
    """

    total_answers = len(student_profile["responses"])

    if total_answers < 15:
        return False

    distinct_properties = len(student_profile["evidence"])

    diagnostic_answers = sum(
        len(values)
        for values in student_profile["diagnostics"].values()
    )

    return (
        distinct_properties >= 8
        and diagnostic_answers >= 2
    )


def select_next_question(
    questions_data,
    student_profile,
    knowledge_base
):
    """
    Select the next adaptive question.

    Returns a question dictionary, or None if the questionnaire
    should stop or no suitable questions remain.
    """

    settings = questions_data["settings"]

    minimum = settings["minimum_questions"]
    maximum = settings["maximum_questions"]

    total_answers = len(student_profile["responses"])

    if total_answers >= maximum:
        return None

    if has_sufficient_evidence(student_profile):
        return None

    answered_ids = get_answered_ids(student_profile)

    available_questions = [
        question
        for question in questions_data["questions"]
        if question["id"] not in answered_ids
    ]

    if not available_questions:
        return None

    # Stage progression.
    exploration_count = get_stage_count(
        student_profile, "exploration"
    )

    deepening_count = get_stage_count(
        student_profile, "deepening"
    )

    if exploration_count < questions_data["stages"]["exploration"]["target_count"]:
        target_stage = "exploration"

    elif deepening_count < questions_data["stages"]["deepening"]["target_count"]:
        target_stage = "deepening"

    else:
        target_stage = "validation"

    stage_questions = [
        question
        for question in available_questions
        if question["stage"] == target_stage
    ]

    # If a stage has no remaining questions, try the next stage.
    if not stage_questions:
        stage_order = [
            "exploration",
            "deepening",
            "validation"
        ]

        current_index = stage_order.index(target_stage)

        for next_stage in stage_order[current_index + 1:]:
            stage_questions = [
                question
                for question in available_questions
                if question["stage"] == next_stage
            ]

            if stage_questions:
                break

    if not stage_questions:
        return None

    path_scores = calculate_path_scores(
        student_profile,
        knowledge_base
    )

    ranked_questions = sorted(
        stage_questions,
        key=lambda question: (
            calculate_question_value(
                question,
                student_profile,
                knowledge_base,
                path_scores
            ),
            question["id"]
        ),
        reverse=True
    )

    return ranked_questions[0]


def get_questionnaire_status(student_profile, questions_data):
    """
    Return current questionnaire progress.
    """

    total = len(student_profile["responses"])

    return {
        "answered": total,
        "minimum": questions_data["settings"]["minimum_questions"],
        "target": questions_data["settings"]["target_questions"],
        "maximum": questions_data["settings"]["maximum_questions"],
        "remaining": max(
            0,
            questions_data["settings"]["maximum_questions"] - total
        ),
        "stage_counts": {
            stage: get_stage_count(student_profile, stage)
            for stage in questions_data["stages"]
        },
        "path_scores": None
    }
