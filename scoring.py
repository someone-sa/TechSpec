

def calculate_specialization_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate the compatibility score for one specialization.

    Returns a score between 0 and 100.
    """

    weights = knowledge_base["weights"]
    properties = knowledge_base["properties"]

    weighted_sum = 0
    total_weight = 0

    for property_key, property_info in properties.items():

        property_name = property_info["key"]

        # Get the student's interest and dislike values
        interest = student_profile.get(
            property_name, {}
        ).get("interest", 0)

        dislike = student_profile.get(
            property_name, {}
        ).get("dislike", 0)

        # Get the importance weight for this specialization
        weight = weights[property_key].get(
            specialization_code, 0
        )

        # Adjust the student's preference
        adjusted_value = interest - (0.5 * dislike)

        weighted_sum += weight * adjusted_value
        total_weight += weight

    if total_weight == 0:
        return 0

    score = (weighted_sum / (4 * total_weight)) * 100

    # Keep the score within the range 0–100
    score = max(0, min(100, score))

    return round(score, 2)


def calculate_all_scores(student_profile, knowledge_base):
    """
    Calculate compatibility scores for all specializations.

    Returns a dictionary containing specialization codes and scores.
    """

    specializations = knowledge_base["specializations"]

    scores = {}

    for specialization_code in specializations:

        score = calculate_specialization_score(
            student_profile,
            specialization_code,
            knowledge_base
        )

        scores[specialization_code] = score

    # Sort specializations from highest to lowest score
    sorted_scores = dict(
        sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

    return sorted_scores
