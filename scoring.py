
def get_property_value(student_profile, property_name):
    """
    Return a normalized value and its maximum possible value.

    New adaptive format:
        student_profile["evidence"][property_name]

    Legacy format:
        student_profile[property_name]["interest"]
        student_profile[property_name]["dislike"]

    Returns:
        (value, maximum_value)
        (None, None) if the property has not been measured.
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


def calculate_fit_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate compatibility using observed properties only.

    This score measures compatibility, not evidence completeness.
    """

    weights = knowledge_base["weights"]
    properties = knowledge_base["properties"]

    weighted_sum = 0
    observed_weight = 0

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

        # Ignore properties without evidence.
        if value is None or maximum_value is None:
            continue

        normalized_value = value / maximum_value

        weighted_sum += weight * normalized_value
        observed_weight += weight

    if observed_weight == 0:
        return 0

    fit_score = (
        weighted_sum / observed_weight
    ) * 100

    return round(
        max(0, min(100, fit_score)),
        2
    )


def calculate_specialization_coverage(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate the percentage of relevant specialization
    weights covered by available evidence.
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

        value, maximum_value = get_property_value(
            student_profile,
            property_name
        )

        if value is not None and maximum_value is not None:
            observed_weight += weight

    if total_weight == 0:
        return 0

    coverage = (
        observed_weight / total_weight
    ) * 100

    return round(
        max(0, min(100, coverage)),
        2
    )


def calculate_overall_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate the overall score by combining fit and coverage.

    Overall Score = Fit Score * Coverage / 100

    This preserves the mathematical behavior of Version 2.
    """

    fit_score = calculate_fit_score(
        student_profile,
        specialization_code,
        knowledge_base
    )

    coverage = calculate_specialization_coverage(
        student_profile,
        specialization_code,
        knowledge_base
    )

    overall_score = (
        fit_score * coverage
    ) / 100

    return round(
        max(0, min(100, overall_score)),
        2
    )


def calculate_specialization_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Backward-compatible function.

    Existing modules can continue calling this function.
    It returns the Overall Score.
    """

    return calculate_overall_score(
        student_profile,
        specialization_code,
        knowledge_base
    )


def calculate_all_scores(student_profile, knowledge_base):
    """
    Calculate and rank all specializations by Overall Score.
    """

    specializations = knowledge_base["specializations"]
    scores = {}

    for specialization_code in specializations:

        scores[specialization_code] = (
            calculate_overall_score(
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


def calculate_all_fit_scores(
    student_profile,
    knowledge_base
):
    """
    Calculate Fit Scores for all specializations.
    """

    specializations = knowledge_base["specializations"]
    scores = {}

    for specialization_code in specializations:

        scores[specialization_code] = (
            calculate_fit_score(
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
    """
    Calculate coverage for all specializations.
    """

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

def calculate_hybrid_score(
    student_profile,
    specialization_code,
    knowledge_base
):
    """
    Calculate Hybrid Score:
    80% Fit + 20% Coverage.
    """

    fit = calculate_fit_score(
        student_profile,
        specialization_code,
        knowledge_base
    )

    coverage = calculate_specialization_coverage(
        student_profile,
        specialization_code,
        knowledge_base
    )

    hybrid = (0.8 * fit) + (0.2 * coverage)

    return round(
        max(0, min(100, hybrid)),
        2
    )


def calculate_all_hybrid_scores(
    student_profile,
    knowledge_base
):
    """
    Calculate and rank all specializations by Hybrid Score.
    """

    specializations = knowledge_base["specializations"]
    scores = {}

    for specialization_code in specializations:
        scores[specialization_code] = calculate_hybrid_score(
            student_profile,
            specialization_code,
            knowledge_base
        )

    return dict(
        sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

