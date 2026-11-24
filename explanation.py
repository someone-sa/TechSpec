
def generate_explanation(
    student_profile,
    specialization_code,
    knowledge_base,
    matched_rules,
    score
):
    """
    Generate an explanation for a specialization recommendation.

    The explanation includes:
    - Compatibility score
    - Matched inference rules
    - Strong positive interests
    - Negative interests
    """

    specialization = knowledge_base["specializations"][
        specialization_code
    ]

    properties = knowledge_base["properties"]
    weights = knowledge_base["weights"]

    positive_factors = []
    negative_factors = []

    for property_key, property_info in properties.items():

        property_name = property_info["key"]
        property_label = property_info["name"]

        interest = student_profile.get(
            property_name, {}
        ).get("interest", 0)

        dislike = student_profile.get(
            property_name, {}
        ).get("dislike", 0)

        weight = weights[property_key].get(
            specialization_code, 0
        )

        # Consider only properties relevant to this specialization
        if weight == 0:
            continue

        if interest >= 3:
            positive_factors.append({
                "property": property_label,
                "interest": interest,
                "weight": weight
            })

        if dislike >= 3:
            negative_factors.append({
                "property": property_label,
                "dislike": dislike,
                "weight": weight
            })

    # Sort factors by their importance
    positive_factors.sort(
        key=lambda item: item["weight"] * item["interest"],
        reverse=True
    )

    negative_factors.sort(
        key=lambda item: item["weight"] * item["dislike"],
        reverse=True
    )

    # Extract rules supporting this specialization
    specialization_rules = [
        rule for rule in matched_rules
        if rule["specialization"] == specialization_code
    ]

    return {
        "specialization": specialization,
        "score": score,
        "matched_rules": specialization_rules,
        "positive_factors": positive_factors,
        "negative_factors": negative_factors
    }
