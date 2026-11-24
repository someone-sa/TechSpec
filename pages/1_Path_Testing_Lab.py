
import streamlit as st

from scoring import (
    calculate_all_scores,
    calculate_all_coverages
)

from explanation import generate_explanation

import json
from pathlib import Path


# ----------------------------------
# Page Configuration
# ----------------------------------

st.set_page_config(
    page_title="TechSpec - Path Testing Lab",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 TechSpec - Path Testing Lab")

st.write(
    "اختبار محرك التقييم باستخدام ملفات أدلة اصطناعية "
    "تمثل ميولًا واضحة لمختلف التخصصات."
)

st.warning(
    "هذه اختبارات لمحرك التقييم والأوزان، "
    "وليست محاكاة كاملة لاختيار الأسئلة التكيفي."
)


# ----------------------------------
# Load Knowledge Base
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

with open(
    BASE_DIR / "knowledge_base.json",
    "r",
    encoding="utf-8"
) as file:
    knowledge_base = json.load(file)


# ----------------------------------
# Test Scenarios
# ----------------------------------

SCENARIOS = {
    "AI": {
        "name": "Artificial Intelligence",
        "properties": {
            "mathematics": 3,
            "statistics": 3,
            "algorithms": 3,
            "intelligent_models": 3,
            "data_analysis": 2
        }
    },

    "DS": {
        "name": "Data Science",
        "properties": {
            "statistics": 3,
            "data_analysis": 3,
            "mathematics": 3,
            "algorithms": 2
        }
    },

    "CY": {
        "name": "Cybersecurity",
        "properties": {
            "security": 3,
            "technical_investigation": 3,
            "networking": 2,
            "automation": 2
        }
    },

    "SE": {
        "name": "Software Engineering",
        "properties": {
            "programming": 3,
            "algorithms": 3,
            "application_development": 3,
            "system_design": 3
        }
    },

    "WD": {
        "name": "Web Development",
        "properties": {
            "programming": 3,
            "ui_ux_design": 3,
            "web_technologies": 3,
            "application_development": 2
        }
    },

    "MD": {
        "name": "Mobile Development",
        "properties": {
            "programming": 3,
            "ui_ux_design": 3,
            "mobile_features": 3,
            "application_development": 3
        }
    },

    "NW": {
        "name": "Computer Networks",
        "properties": {
            "networking": 3,
            "infrastructure": 3,
            "technical_investigation": 3,
            "security": 2
        }
    },

    "CL": {
        "name": "Cloud Computing",
        "properties": {
            "infrastructure": 3,
            "system_design": 3,
            "automation": 3,
            "networking": 2
        }
    }
}


# ----------------------------------
# Build Synthetic Profile
# ----------------------------------

def create_test_profile(properties):

    evidence = {}

    for property_name, strength in properties.items():

        evidence[property_name] = {
            "total_strength": strength,
            "count": 1,
            "max_strength": strength,
            "observations": []
        }

    return {
        "responses": [],
        "evidence": evidence,
        "diagnostics": {}
    }


# ----------------------------------
# Run One Scenario
# ----------------------------------

def run_scenario(code, scenario):

    profile = create_test_profile(
        scenario["properties"]
    )

    scores = calculate_all_scores(
        profile,
        knowledge_base
    )

    coverages = calculate_all_coverages(
        profile,
        knowledge_base
    )

    actual = max(
        scores,
        key=scores.get
    )

    return {
        "expected": code,
        "actual": actual,
        "expected_name": scenario["name"],
        "actual_name": knowledge_base[
            "specializations"
        ][actual]["name"],
        "scores": scores,
        "coverages": coverages,
        "passed": actual == code,
        "profile": profile
    }


# ----------------------------------
# Run All Tests
# ----------------------------------

if st.button(
    "▶ Run All Path Tests",
    type="primary",
    use_container_width=True
):

    results = {}

    for code, scenario in SCENARIOS.items():

        results[code] = run_scenario(
            code,
            scenario
        )

    st.session_state["path_test_results"] = results


# ----------------------------------
# Display Results
# ----------------------------------

if "path_test_results" in st.session_state:

    results = st.session_state["path_test_results"]

    passed = sum(
        result["passed"]
        for result in results.values()
    )

    total = len(results)

    st.divider()

    st.subheader("📊 Overall Test Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tests", total)

    col2.metric("Passed", passed)

    col3.metric("Failed", total - passed)

    st.progress(passed / total)

    if passed == total:
        st.success("All path tests passed!")
    else:
        st.error(
            f"{total - passed} path tests failed. "
            "The scoring system needs investigation."
        )

    st.divider()

    st.subheader("Individual Path Results")

    for code, result in results.items():

        with st.expander(
            f"{'✅' if result['passed'] else '❌'} "
            f"{code} - {result['expected_name']}",
            expanded=not result["passed"]
        ):

            col1, col2 = st.columns(2)

            col1.metric(
                "Expected Result",
                result["expected_name"]
            )

            col2.metric(
                "Actual Result",
                result["actual_name"]
            )

            st.write(
                f"Expected code: `{result['expected']}`"
            )

            st.write(
                f"Actual code: `{result['actual']}`"
            )

            st.write("### Specialization Scores")

            score_rows = []

            for specialization, score in result["scores"].items():

                score_rows.append({
                    "Specialization": knowledge_base[
                        "specializations"
                    ][specialization]["name"],
                    "Score": score,
                    "Coverage": result["coverages"].get(
                        specialization, 0
                    )
                })

            st.dataframe(
                score_rows,
                use_container_width=True,
                hide_index=True
            )

            st.write("### Scenario Evidence")

            st.json(result["profile"]["evidence"])
