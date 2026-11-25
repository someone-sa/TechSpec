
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


# The intended order of questionnaire stages.
DEFAULT_STAGE_ORDER = [
    "exploration",
    "deepening",
    "validation",
    "final_review"
]


def load_questions(file_path="questions.json"):
    """Load questionnaire data from a JSON file."""

    with Path(file_path).open("r", encoding="utf-8") as file:
        return json.load(file)


def get_property_weights(knowledge_base):
    """
    Map property names to their specialization weights.

    Example:
        {
            "programming": {"AI": 3, "SE": 3, ...},
            ...
        }
    """

    result = {}

    for property_key, info in knowledge_base["properties"].items():
        result[info["key"]] = knowledge_base["weights"][property_key]

    return result


def _get_evidence_average(student_profile, property_name):
    """
    Return:
        (average_strength, count, total_strength)

    Returns (None, 0, 0) if the property has no evidence.
    """

    evidence = student_profile.get("evidence", {})
    item = evidence.get(property_name)

    if not isinstance(item, dict):
        return None, 0, 0

    count = item.get("count", 0)
    total_strength = item.get("total_strength", 0)

    if count <= 0:
        return None, 0, 0

    return total_strength / count, count, total_strength


def calculate_path_scores(student_profile, knowledge_base):
    """
    Calculate normalized evidence scores for adaptive paths.

    Scores are weighted averages based on observed properties.
    They are used only for question selection, not final ranking.
    """

    property_weights = get_property_weights(knowledge_base)
    path_scores = {}

    for path, specialization_codes in PATH_SPECIALIZATIONS.items():

        weighted_sum = 0
        observed_weight = 0

        for property_name, weights in property_weights.items():

            path_weight = max(
                (
                    weights.get(code, 0)
                    for code in specialization_codes
                ),
                default=0
            )

            if path_weight <= 0:
                continue

            average, count, _ = _get_evidence_average(
                student_profile,
                property_name
            )

            if average is None:
                continue

            normalized_value = average / 3

            weighted_sum += path_weight * normalized_value
            observed_weight += path_weight

        if observed_weight == 0:
            path_scores[path] = 0
        else:
            path_scores[path] = round(
                (weighted_sum / observed_weight) * 100,
                2
            )

    return dict(
        sorted(
            path_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )


def get_answered_ids(student_profile):
    """Return IDs of questions already answered."""

    return {
        response["question_id"]
        for response in student_profile.get("responses", [])
    }


def get_stage_count(student_profile, stage):
    """Count how many questions were answered in a given stage."""

    return sum(
        1
        for response in student_profile.get("responses", [])
        if response.get("stage") == stage
    )


def get_question_properties(question):
    """
    Return all properties that may be measured by a question.

    Includes target_properties and properties in its answer options.
    """

    properties = set(
        question.get("selection", {}).get("target_properties", [])
    )

    for option in question.get("options", []):
        for item in option.get("evidence", []):
            property_name = item.get("property")

            if property_name:
                properties.add(property_name)

    return properties


def _get_option_evidence(option):
    """
    Extract the strongest evidence value for each property
    within one answer option.

    Different options are mutually exclusive, so their evidence
    must not be combined.
    """

    result = {}

    for item in option.get("evidence", []):

        property_name = item.get("property")
        strength = item.get("strength", 0)

        if not property_name:
            continue

        try:
            strength = float(strength)
        except (TypeError, ValueError):
            continue

        result[property_name] = max(
            result.get(property_name, 0),
            strength
        )

    return result


def _condition_is_satisfied(value, operator, required_value):
    """Evaluate a rule condition using the same operators as inference_engine."""

    if value is None:
        return False

    if operator == ">=":
        return value >= required_value

    if operator == "<=":
        return value <= required_value

    if operator == "==":
        return value == required_value

    if operator == ">":
        return value > required_value

    if operator == "<":
        return value < required_value

    raise ValueError(f"Unsupported operator: {operator}")


def _condition_distance(value, operator, required_value):
    """
    Calculate normalized distance from satisfying a condition.
    """

    scale = max(abs(required_value), 1)

    if value is None:
        return 1.0

    if _condition_is_satisfied(
        value,
        operator,
        required_value
    ):
        return 0.0

    if operator == ">=":
        return max(0, required_value - value) / scale

    if operator == ">":
        return max(
            1e-9,
            required_value - value
        ) / scale

    if operator == "<=":
        return max(0, value - required_value) / scale

    if operator == "<":
        return max(
            1e-9,
            value - required_value
        ) / scale

    if operator == "==":
        return abs(value - required_value) / scale

    raise ValueError(f"Unsupported operator: {operator}")


def _estimate_value_after_answer(
    student_profile,
    property_name,
    new_strength
):
    """
    Estimate the property's average after receiving new evidence.

    This calculation does not modify the original student profile.
    """

    average, count, total_strength = _get_evidence_average(
        student_profile,
        property_name
    )

    if count == 0:
        return new_strength

    return (
        total_strength + new_strength
    ) / (count + 1)

def calculate_rule_gain(
    question,
    student_profile,
    knowledge_base
):
    """
    Estimate how much a question can help satisfy knowledge rules.

    Each answer option is evaluated separately because the user
    can select only one option.

    The function returns the strongest expected rule improvement.
    It does not assume that the user will choose that option.
    """

    rules = knowledge_base.get("rules", [])

    if not rules:
        return 0

    best_option_gain = 0

    for option in question.get("options", []):

        option_evidence = _get_option_evidence(option)

        if not option_evidence:
            continue

        option_gain = 0

        for rule in rules:

            conditions = rule.get("conditions", [])

            if not conditions:
                continue

            rule_gain = 0

            for condition in conditions:

                property_name = condition["property"]
                operator = condition["operator"]
                required_value = condition["value"]

                # This option cannot contribute to this condition.
                if property_name not in option_evidence:
                    continue

                current_value, _, _ = _get_evidence_average(
                    student_profile,
                    property_name
                )

                new_value = _estimate_value_after_answer(
                    student_profile,
                    property_name,
                    option_evidence[property_name]
                )

                old_distance = _condition_distance(
                    current_value,
                    operator,
                    required_value
                )

                new_distance = _condition_distance(
                    new_value,
                    operator,
                    required_value
                )

                improvement = max(
                    0,
                    old_distance - new_distance
                )

                # Give additional value when the estimated answer
                # would make an unsatisfied condition become satisfied.
                if (
                    old_distance > 0
                    and new_distance == 0
                ):
                    improvement += 0.15

                rule_gain += improvement

            # Normalize by the number of conditions in the rule.
            rule_gain /= len(conditions)

            option_gain = max(
                option_gain,
                rule_gain
            )

        best_option_gain = max(
            best_option_gain,
            option_gain
        )

    return round(best_option_gain, 4)


def _calculate_information_gain(
    question,
    student_profile
):
    """
    Estimate how much new property information a question may provide.

    Uses the properties available in each option separately,
    rather than combining mutually exclusive options.
    """

    evidence = student_profile.get("evidence", {})
    selection = question.get("selection", {})

    target_properties = set(
        selection.get("target_properties", [])
    )

    best_gain = 0

    for option in question.get("options", []):

        option_properties = {
            item.get("property")
            for item in option.get("evidence", [])
            if item.get("property")
        }

        option_properties.update(target_properties)

        option_gain = 0

        for property_name in option_properties:

            count = evidence.get(
                property_name, {}
            ).get("count", 0)

            option_gain += 1 / (count + 1)

        best_gain = max(
            best_gain,
            option_gain
        )

    # Also support questions whose target_properties exist
    # but whose options do not contain evidence entries.
    if not question.get("options"):
        for property_name in target_properties:

            count = evidence.get(
                property_name, {}
            ).get("count", 0)

            best_gain += 1 / (count + 1)

    return best_gain


def _calculate_path_relevance(
    question,
    path_scores
):
    """
    Calculate how relevant a question is to the strongest
    currently promising path.

    Uses the maximum eligible path score instead of summing
    all eligible paths.
    """

    eligible_paths = question.get(
        "selection", {}
    ).get("eligible_paths", [])

    if not eligible_paths:
        eligible_paths = list(PATH_SPECIALIZATIONS)

    eligible_scores = [
        path_scores.get(path, 0)
        for path in eligible_paths
    ]

    if not eligible_scores:
        return 0

    highest_path_score = max(
        path_scores.values(),
        default=0
    )

    if highest_path_score <= 0:
        return 0

    return max(eligible_scores) / highest_path_score


def calculate_question_value(
    question,
    student_profile,
    knowledge_base,
    path_scores
):
    """
    Estimate the usefulness of a question.

    Components:
    - Priority.
    - Information gain.
    - Path relevance.
    - Expected improvement toward knowledge rules.
    """

    selection = question.get("selection", {})

    priority = selection.get("priority", 1)

    try:
        priority = max(0, float(priority))
    except (TypeError, ValueError):
        priority = 1

    information_gain = _calculate_information_gain(
        question,
        student_profile
    )

    path_relevance = _calculate_path_relevance(
        question,
        path_scores
    )

    rule_gain = calculate_rule_gain(
        question,
        student_profile,
        knowledge_base
    )

    # Weighted question utility.
    #
    # Rule improvement receives the strongest influence because
    # the purpose of the questionnaire is to support rule inference.
    #
    # These coefficients are ranking parameters, not probabilities.
    return (
        priority * 1.5
        + information_gain * 2.0
        + path_relevance * 2.0
        + rule_gain * 12.0
    )


def _count_diagnostic_values(value):
    """
    Count actual diagnostic answers, not characters in text values.

    Examples:
        {"openness": "high"} -> 1
        {"openness": "high", "experience": "low"} -> 2
        {"group": {"openness": "high"}} -> 1
        {"experience": [{"question_id": "V01", "value": "low"}]} -> 1
    """

    if isinstance(value, dict):
        return sum(
            _count_diagnostic_values(item)
            for key, item in value.items()
            if key != "question_id"
        )

    if isinstance(value, (list, tuple, set)):
        return sum(
            _count_diagnostic_values(item)
            for item in value
        )

    if value is None or value == "":
        return 0

    return 1


def has_sufficient_evidence(
    student_profile,
    knowledge_base=None,
    minimum_questions=15,
    minimum_diagnostics=2
):
    """
    Determine whether early stopping is justified.

    Early stopping requires:
    1. At least minimum_questions answers.
    2. At least minimum_diagnostics diagnostic answers.
    3. At least one matched knowledge-base rule.

    If the knowledge base is not supplied, early stopping is
    disabled because rule satisfaction cannot be verified.
    """

    if knowledge_base is None:
        return False

    total_answers = len(
        student_profile.get("responses", [])
    )

    if total_answers < minimum_questions:
        return False

    diagnostic_answers = _count_diagnostic_values(
        student_profile.get("diagnostics", {})
    )

    if diagnostic_answers < minimum_diagnostics:
        return False

    # Use the same inference implementation used by the application.
    # This guarantees that stopping and final inference use
    # the same rule-evaluation logic.
    from inference_engine import run_inference

    inference_result = run_inference(
        student_profile,
        knowledge_base
    )

    return bool(
        inference_result.get("matched_rules")
    )


def _get_stage_order(questions_data):
    """
    Return the stage order while preserving the intended progression.

    Only stages that actually have questions can be selected.
    """

    configured_stages = questions_data.get("stages", {})

    stage_order = list(DEFAULT_STAGE_ORDER)

    for stage in configured_stages:
        if stage not in stage_order:
            stage_order.append(stage)

    return stage_order


def _select_target_stage(
    questions_data,
    student_profile,
    available_questions
):
    """
    Select the next stage based on configured target counts.

    If a configured stage has no questions, it is skipped.

    If all available stage targets have been reached, the last
    available stage is used for remaining questions until the
    questionnaire reaches its maximum.
    """

    configured_stages = questions_data.get("stages", {})

    available_stages = {
        question.get("stage")
        for question in available_questions
    }

    stage_order = _get_stage_order(questions_data)

    # First, select the earliest available stage whose target
    # count has not yet been reached.
    for stage in stage_order:

        if stage not in available_stages:
            continue

        stage_settings = configured_stages.get(stage, {})
        target_count = stage_settings.get("target_count", 0)

        current_count = get_stage_count(
            student_profile,
            stage
        )

        if current_count < target_count:
            return stage

    # All configured targets have been reached, or no remaining
    # stage has an unmet target. Continue using the last available
    # stage rather than stopping because a configured stage is empty.
    for stage in reversed(stage_order):
        if stage in available_stages:
            return stage

    return None


def select_next_question(
    questions_data,
    student_profile,
    knowledge_base
):
    """
    Select the next adaptive question.

    Returns:
        A question dictionary, or None when the questionnaire
        should stop or no suitable questions remain.
    """

    settings = questions_data["settings"]

    minimum = settings["minimum_questions"]
    maximum = settings["maximum_questions"]

    total_answers = len(
        student_profile.get("responses", [])
    )

    # Maximum question limit.
    if total_answers >= maximum:
        return None

    # Early stopping is allowed only when the inference engine
    # confirms at least one rule.
    if has_sufficient_evidence(
        student_profile,
        knowledge_base,
        minimum_questions=minimum,
        minimum_diagnostics=2
    ):
        return None

    answered_ids = get_answered_ids(
        student_profile
    )

    available_questions = [
        question
        for question in questions_data["questions"]
        if question["id"] not in answered_ids
    ]

    if not available_questions:
        return None

    # Determine the next stage.
    target_stage = _select_target_stage(
        questions_data,
        student_profile,
        available_questions
    )

    if target_stage is None:
        return None

    stage_questions = [
        question
        for question in available_questions
        if question.get("stage") == target_stage
    ]

    if not stage_questions:
        return None

    # Calculate current path scores.
    path_scores = calculate_path_scores(
        student_profile,
        knowledge_base
    )

    # Rank available questions.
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


def get_questionnaire_status(
    student_profile,
    questions_data
):
    """
    Return current questionnaire progress.
    """

    total = len(
        student_profile.get("responses", [])
    )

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
            stage: get_stage_count(
                student_profile,
                stage
            )
            for stage in questions_data.get("stages", {})
        },
        "path_scores": None
    }
