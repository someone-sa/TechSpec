
def get_property_value(student_profile, property_name):
    """
    Return a normalized value and its maximum possible value.

    New format:
        student_profile["evidence"][property_name]

    Old format:
        student_profile[property_name]["interest"]
        student_profile[property_name]["dislike"]

    Return None when the property has not been measured.
    """

    # New adaptive questionnaire format
    evidence = student_profile.get("evidence", {})

    if property_name in evidence:
        item = evidence[property_name]
        count = item.get("count", 0)

        if count <= 0:
            return None, None

        average = item["total_strength"] / count
        return average, 3

    # Legacy profile format
    if property_name in student_profile:
        item = student_profile[property_name]

        if not isinstance(item, dict):
            return None, None

        if "interest" not in item:
            return None, None

        interest = item["interest"]
        dislike = item.get("dislike", 0)

        adjusted_value = max(
            0,
            min(4, interest - (0.5 * dislike))
        )

        return adjusted_value, 4

    return None, None


def calculate_specialization_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    weights = knowledge_base["weights"]
    properties = knowledge_base["properties"]

    weighted_sum = 0
    total_observed_weight = 0

    for property_key, property_info in properties.items():
        property_name = property_info["key"]

        weight = weights[property_key].get(
            specialization_code, 0
        )

        if weight <= 0:
            continue

        value, maximum_value = get_property_value(
            student_profile,
            property_name
        )

        # Unknown properties must not reduce the score.
        if value is None:
            continue

        normalized_value = value / maximum_value

        weighted_sum += weight * normalized_value
        total_observed_weight += weight

    if total_observed_weight == 0:
        return 0

    score = (
        weighted_sum / total_observed_weight
    ) * 100

    return round(max(0, min(100, score)), 2)


def calculate_specialization_coverage(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate how much of a specialization's weighted properties
    have actually been measured.
    """

    weights = knowledge_base["weights"]
    properties = knowledge_base["properties"]

    total_weight = 0
    observed_weight = 0

    for property_key, property_info in properties.items():
        property_name = property_info["key"]

        weight = weights[property_key].get(
            specialization_code, 0
        )

        if weight <= 0:
            continue

        total_weight += weight

        value, _ = get_property_value(
            student_profile,
            property_name
        )

        if value is not None:
            observed_weight += weight

    if total_weight == 0:
        return 0

    return round(
        (observed_weight / total_weight) * 100,
        2
    )


def calculate_all_scores(student_profile, knowledge_base):
    specializations = knowledge_base["specializations"]
    scores = {}

    for specialization_code in specializations:
        scores[specialization_code] = (
            calculate_specialization_score(
                student_profile,
                specialization_code,
                knowledge_base
            )
        )

    return dict(
        sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )


def calculate_all_coverages(student_profile, knowledge_base):
    specializations = knowledge_base["specializations"]
    coverages = {}

    for specialization_code in specializations:
        coverages[specialization_code] = (
            calculate_specialization_coverage(
                student_profile,
                specialization_code,
                knowledge_base
            )
        )

    return dict(
        sorted(
            coverages.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )
