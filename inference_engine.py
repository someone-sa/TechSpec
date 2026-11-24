
import json
from pathlib import Path


def load_knowledge_base(file_path="knowledge_base.json"):
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_student_value(student_profile, property_name):
    """
    Read a property from either the new evidence format
    or the legacy interest profile.

    Returns None if the property is unknown.
    """

    evidence = student_profile.get("evidence", {})

    if property_name in evidence:
        item = evidence[property_name]
        count = item.get("count", 0)

        if count <= 0:
            return None

        return item["total_strength"] / count

    if property_name in student_profile:
        item = student_profile[property_name]

        if isinstance(item, dict) and "interest" in item:
            return item["interest"]

        if isinstance(item, (int, float)):
            return item

    return None


def evaluate_condition(condition, student_profile):
    property_name = condition["property"]
    operator = condition["operator"]
    required_value = condition["value"]

    student_value = get_student_value(
        student_profile,
        property_name
    )

    # An unknown property cannot satisfy a rule condition.
    if student_value is None:
        return False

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
    conditions = rule["conditions"]

    return all(
        evaluate_condition(condition, student_profile)
        for condition in conditions
    )


def run_inference(student_profile, knowledge_base=None):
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
