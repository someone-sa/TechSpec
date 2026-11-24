
import json
from pathlib import Path


def load_knowledge_base(file_path="knowledge_base.json"):
    """
    Load the knowledge base from a JSON file.
    """

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        knowledge_base = json.load(file)

    return knowledge_base


def get_student_value(student_profile, property_name):
    """
    Get the interest value of a student property.

    Supports both formats:

    Old format:
        "programming": 4

    New format:
        "programming": {
            "interest": 4,
            "dislike": 0
        }
    """

    value = student_profile.get(property_name, 0)

    if isinstance(value, dict):
        return value.get("interest", 0)

    return value


def evaluate_condition(condition, student_profile):
    """
    Evaluate one condition against the student's profile.
    """

    property_name = condition["property"]
    operator = condition["operator"]
    required_value = condition["value"]

    student_value = get_student_value(
        student_profile,
        property_name
    )

    if operator == ">=":
        return student_value >= required_value

    elif operator == "<=":
        return student_value <= required_value

    elif operator == "==":
        return student_value == required_value

    elif operator == ">":
        return student_value > required_value

    elif operator == "<":
        return student_value < required_value

    else:
        raise ValueError(
            f"Unsupported operator: {operator}"
        )


def evaluate_rule(rule, student_profile):
    """
    A rule is satisfied only if all its conditions are satisfied.
    """

    conditions = rule["conditions"]

    return all(
        evaluate_condition(condition, student_profile)
        for condition in conditions
    )


def run_inference(student_profile, knowledge_base=None):
    """
    Apply Forward Chaining to the student's profile.

    Returns:
        - matched_rules
        - recommended_specializations
    """

    if knowledge_base is None:
        knowledge_base = load_knowledge_base()

    rules = knowledge_base["rules"]

    matched_rules = []
    recommended_specializations = set()

    for rule in rules:

        if evaluate_rule(rule, student_profile):

            matched_rules.append(rule)

            recommended_specializations.add(
                rule["specialization"]
            )

    return {
        "matched_rules": matched_rules,
        "recommended_specializations": sorted(
            recommended_specializations
        )
    }
