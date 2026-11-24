
from scoring import (
    get_property_value,
    calculate_specialization_coverage
)


def generate_explanation(
    student_profile,
    specialization_code,
    knowledge_base,
    matched_rules,
    score
):
    specialization = knowledge_base["specializations"][
        specialization_code
    ]

    properties = knowledge_base["properties"]
    weights = knowledge_base["weights"]

    positive_factors = []
    negative_factors = []

    is_adaptive_profile = "evidence" in student_profile

    for property_key, property_info in properties.items():
        property_name = property_info["key"]
        property_label = property_info["name"]

        weight = weights[property_key].get(
            specialization_code, 0
        )

        if weight <= 0:
            continue

        value, maximum_value = get_property_value(
            student_profile,
            property_name
        )

        # Ignore properties that have not been measured.
        if value is None:
            continue

        if is_adaptive_profile:
            # Evidence strength ranges from 1 to 3.
            positive_factors.append({
                "property": property_label,
                "property_key": property_name,
                "evidence_strength": round(value, 2),
                "maximum_strength": 3,
                "weight": weight,
                "evidence_count": student_profile["evidence"][
                    property_name
                ]["count"],
                "contribution": round(
                    value * weight, 2
                )
            })

        else:
            # Legacy interest/dislike profile.
            item = student_profile.get(property_name, {})

            interest = item.get("interest", 0)
            dislike = item.get("dislike", 0)

            if interest >= 3:
                positive_factors.append({
                    "property": property_label,
                    "property_key": property_name,
                    "interest": interest,
                    "weight": weight,
                    "contribution": round(
                        interest * weight, 2
                    )
                })

            if dislike >= 3:
                negative_factors.append({
                    "property": property_label,
                    "property_key": property_name,
                    "dislike": dislike,
                    "weight": weight,
                    "contribution": round(
                        dislike * weight, 2
                    )
                })

    positive_factors.sort(
        key=lambda item: item["contribution"],
        reverse=True
    )

    negative_factors.sort(
        key=lambda item: item["contribution"],
        reverse=True
    )

    specialization_rules = [
        rule for rule in matched_rules
        if rule["specialization"] == specialization_code
    ]

    # Keep diagnostics separate from interest and dislike.
    diagnostic_notes = student_profile.get(
        "diagnostics", {}
    )

    coverage = calculate_specialization_coverage(
        student_profile,
        specialization_code,
        knowledge_base
    )

    return {
        "specialization": specialization,
        "score": score,
        "coverage": coverage,
        "matched_rules": specialization_rules,
        "positive_factors": positive_factors,
        "negative_factors": negative_factors,
        "diagnostic_notes": diagnostic_notes,
        "is_adaptive_profile": is_adaptive_profile
    }
