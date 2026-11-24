
def create_student_profile():
    """
    Create an empty profile for an adaptive questionnaire.
    """
    return {
        "responses": [],
        "evidence": {},
        "diagnostics": {}
    }


def process_answer(student_profile, question, selected_option_id):
    """
    Process one answer and update the student profile.

    Evidence and diagnostic information are stored separately.
    An unselected option never creates negative evidence.
    """

    question_id = question["id"]

    # Prevent answering the same question twice.
    answered_ids = {
        response["question_id"]
        for response in student_profile["responses"]
    }

    if question_id in answered_ids:
        raise ValueError(
            f"Question {question_id} has already been answered."
        )

    # Find the selected option.
    selected_option = next(
        (
            option for option in question["options"]
            if option["id"] == selected_option_id
        ),
        None
    )

    if selected_option is None:
        raise ValueError(
            f"Invalid option {selected_option_id} "
            f"for question {question_id}."
        )

    # Record the response.
    student_profile["responses"].append({
        "question_id": question_id,
        "stage": question["stage"],
        "selected_option": selected_option_id
    })

    # Process positive evidence.
    for item in selected_option.get("evidence", []):

        property_name = item["property"]
        strength = item["strength"]

        if not isinstance(strength, int) or not 1 <= strength <= 3:
            raise ValueError(
                f"Invalid evidence strength for {property_name}."
            )

        if property_name not in student_profile["evidence"]:
            student_profile["evidence"][property_name] = {
                "total_strength": 0,
                "count": 0,
                "max_strength": 0,
                "observations": []
            }

        property_evidence = student_profile["evidence"][property_name]

        property_evidence["total_strength"] += strength
        property_evidence["count"] += 1

        property_evidence["max_strength"] = max(
            property_evidence["max_strength"],
            strength
        )

        property_evidence["observations"].append({
            "question_id": question_id,
            "strength": strength
        })

    # Process diagnostic information separately.
    for diagnostic_name, diagnostic_value in (
        selected_option.get("diagnostics", {}).items()
    ):

        if diagnostic_name not in student_profile["diagnostics"]:
            student_profile["diagnostics"][diagnostic_name] = []

        student_profile["diagnostics"][diagnostic_name].append({
            "question_id": question_id,
            "value": diagnostic_value
        })

    return student_profile


def get_evidence_summary(student_profile):
    """
    Return a readable summary of collected evidence.
    """

    summary = {}

    for property_name, evidence in student_profile["evidence"].items():

        count = evidence["count"]

        summary[property_name] = {
            "total_strength": evidence["total_strength"],
            "count": count,
            "average_strength": round(
                evidence["total_strength"] / count, 2
            ),
            "max_strength": evidence["max_strength"]
        }

    return summary


def get_diagnostic_summary(student_profile):
    """
    Return all diagnostic information separately.
    """

    return student_profile["diagnostics"]


def get_answered_question_ids(student_profile):
    """
    Return the IDs of questions already answered.
    """

    return [
        response["question_id"]
        for response in student_profile["responses"]
    ]
