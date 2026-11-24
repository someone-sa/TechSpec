
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from scoring import (
    calculate_fit_score,
    calculate_specialization_coverage,
    calculate_overall_score,
)


# =========================================================
# إعداد الصفحة (Page Configuration)
# =========================================================

st.set_page_config(
    page_title="مختبر اختبار المسارات (Path Testing Lab)",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 مختبر اختبار المسارات (Path Testing Lab)")

st.markdown(
    """
يتيح هذا المختبر اختبار ومقارنة استراتيجيات ترتيب التخصصات
(Scoring Strategies) باستخدام ملفات أدلة اصطناعية (Synthetic Evidence)
تمثل ميولًا واضحة لمختلف التخصصات.

هذه اختبارات لمحرك التقييم (Scoring Engine) والأوزان (Weights)،
وليست محاكاة كاملة لعملية اختيار الأسئلة التكيفية (Adaptive Question Selection).
"""
)


# =========================================================
# تحميل قاعدة المعرفة (Knowledge Base)
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
KB_PATH = PROJECT_DIR / "knowledge_base.json"


@st.cache_data
def load_knowledge_base():
    with open(KB_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


knowledge_base = load_knowledge_base()


# =========================================================
# أسماء التخصصات (Specialization Names)
# =========================================================

SPECIALIZATIONS = {
    "AI": "الذكاء الاصطناعي (Artificial Intelligence)",
    "DS": "علم البيانات (Data Science)",
    "CY": "الأمن السيبراني (Cybersecurity)",
    "SE": "هندسة البرمجيات (Software Engineering)",
    "WD": "تطوير الويب (Web Development)",
    "MD": "تطوير تطبيقات الهاتف (Mobile Development)",
    "NW": "شبكات الحاسوب (Computer Networks)",
    "CL": "الحوسبة السحابية (Cloud Computing)",
}


# =========================================================
# أسماء الخصائص (Property Names)
# =========================================================

PROPERTY_NAMES = {
    "mathematics": "الرياضيات (Mathematics)",
    "statistics": "الإحصاء (Statistics)",
    "data_analysis": "تحليل البيانات (Data Analysis)",
    "programming": "البرمجة (Programming)",
    "algorithms": "الخوارزميات (Algorithms)",
    "security": "الأمن (Security)",
    "networking": "الشبكات (Networking)",
    "ui_ux_design": "تصميم واجهات وتجربة المستخدم (UI/UX Design)",
    "application_development": "تطوير التطبيقات (Application Development)",
    "infrastructure": "البنية التحتية (Infrastructure)",
    "technical_investigation": "التحقيق التقني (Technical Investigation)",
    "automation": "الأتمتة (Automation)",
    "intelligent_models": "النماذج الذكية (Intelligent Models)",
    "system_design": "تصميم الأنظمة (System Design)",
    "web_technologies": "تقنيات الويب (Web Technologies)",
    "mobile_features": "خصائص تطبيقات الهاتف (Mobile Features)",
}


# =========================================================
# سيناريوهات الاختبار (Test Scenarios)
# =========================================================

SCENARIOS = {
    "AI": {
        "name": "الذكاء الاصطناعي (Artificial Intelligence)",
        "evidence": {
            "mathematics": 3,
            "statistics": 3,
            "algorithms": 3,
            "intelligent_models": 3,
            "data_analysis": 2,
        },
    },
    "DS": {
        "name": "علم البيانات (Data Science)",
        "evidence": {
            "statistics": 3,
            "data_analysis": 3,
            "mathematics": 3,
            "algorithms": 2,
        },
    },
    "CY": {
        "name": "الأمن السيبراني (Cybersecurity)",
        "evidence": {
            "security": 3,
            "technical_investigation": 3,
            "networking": 2,
            "automation": 2,
        },
    },
    "SE": {
        "name": "هندسة البرمجيات (Software Engineering)",
        "evidence": {
            "programming": 3,
            "algorithms": 3,
            "application_development": 3,
            "system_design": 3,
        },
    },
    "WD": {
        "name": "تطوير الويب (Web Development)",
        "evidence": {
            "programming": 3,
            "ui_ux_design": 3,
            "web_technologies": 3,
            "application_development": 2,
        },
    },
    "MD": {
        "name": "تطوير تطبيقات الهاتف (Mobile Development)",
        "evidence": {
            "programming": 3,
            "ui_ux_design": 3,
            "mobile_features": 3,
            "application_development": 3,
        },
    },
    "NW": {
        "name": "شبكات الحاسوب (Computer Networks)",
        "evidence": {
            "networking": 3,
            "infrastructure": 3,
            "technical_investigation": 3,
            "security": 2,
        },
    },
    "CL": {
        "name": "الحوسبة السحابية (Cloud Computing)",
        "evidence": {
            "infrastructure": 3,
            "system_design": 3,
            "automation": 3,
            "networking": 2,
        },
    },
}


# =========================================================
# إنشاء ملف الطالب الاصطناعي (Synthetic Student Profile)
# =========================================================

def create_test_profile(evidence_data):
    """
    إنشاء ملف طالب اصطناعي بصيغة الأدلة التكيفية
    (Adaptive Evidence Format).
    """

    profile = {
        "responses": [],
        "evidence": {},
        "diagnostics": {},
    }

    for property_name, strength in evidence_data.items():

        profile["evidence"][property_name] = {
            "total_strength": strength,
            "count": 1,
            "max_strength": strength,
            "observations": [],
        }

    return profile


# =========================================================
# حساب درجات التقييم (Scoring Calculations)
# =========================================================

def calculate_strategy_results(profile):
    """
    حساب درجات التوافق والتغطية والدرجة الإجمالية
    والدرجة الهجينة لجميع التخصصات.
    """

    results = {}

    for code in SPECIALIZATIONS:

        fit = calculate_fit_score(
            profile,
            code,
            knowledge_base,
        )

        coverage = calculate_specialization_coverage(
            profile,
            code,
            knowledge_base,
        )

        overall = calculate_overall_score(
            profile,
            code,
            knowledge_base,
        )

        # الطريقة الهجينة (Hybrid Score)
        hybrid = (0.8 * fit) + (0.2 * coverage)

        results[code] = {
            "Fit": fit,
            "Coverage": coverage,
            "Overall": overall,
            "Hybrid": hybrid,
        }

    return results


# =========================================================
# استراتيجيات التقييم (Scoring Strategies)
# =========================================================

STRATEGIES = {
    "Overall": {
        "name": "الدرجة الإجمالية (Overall Score)",
        "description": (
            "الطريقة الحالية: درجة التوافق × التغطية."
        ),
    },
    "Fit": {
        "name": "درجة التوافق فقط (Fit Only)",
        "description": (
            "طريقة تشخيصية للمقارنة، وليست مناسبة حاليًا للترتيب النهائي."
        ),
    },
    "Hybrid": {
        "name": "الطريقة الهجينة (Hybrid Score)",
        "description": (
            "80% من درجة التوافق + 20% من التغطية. طريقة تجريبية."
        ),
    },
}


# =========================================================
# ترتيب التخصصات (Specialization Ranking)
# =========================================================

def rank_specializations(results, strategy):

    ranked = sorted(
        results.items(),
        key=lambda item: item[1][strategy],
        reverse=True,
    )

    return ranked


# =========================================================
# ملخص ترتيب النتائج (Ranking Summary)
# =========================================================

def get_ranking_summary(results, strategy, expected):

    ranked = rank_specializations(results, strategy)

    winner_code, winner_data = ranked[0]
    second_code, second_data = ranked[1]

    winner_score = winner_data[strategy]
    second_score = second_data[strategy]

    gap = winner_score - second_score

    return {
        "winner": winner_code,
        "winner_score": winner_score,
        "second": second_code,
        "second_score": second_score,
        "gap": gap,
        "expected": expected,
        "passed": winner_code == expected,
    }


# =========================================================
# تنفيذ الاختبارات (Run Tests)
# =========================================================

all_results = {}

all_summaries = {
    strategy: {}
    for strategy in STRATEGIES
}

for expected_code, scenario in SCENARIOS.items():

    profile = create_test_profile(scenario["evidence"])

    results = calculate_strategy_results(profile)

    all_results[expected_code] = results

    for strategy in STRATEGIES:

        summary = get_ranking_summary(
            results,
            strategy,
            expected_code,
        )

        all_summaries[strategy][expected_code] = summary


# =========================================================
# الملخص العام (Overall Test Summary)
# =========================================================

st.header("📊 الملخص العام للاختبارات (Overall Test Summary)")

comparison_rows = []

for strategy, info in STRATEGIES.items():

    summaries = all_summaries[strategy]

    total = len(summaries)

    passed = sum(
        1 for result in summaries.values()
        if result["passed"]
    )

    failed = total - passed

    accuracy = (passed / total) * 100 if total else 0

    comparison_rows.append({
        "استراتيجية التقييم (Scoring Strategy)": info["name"],
        "إجمالي الاختبارات (Total Tests)": total,
        "الاختبارات الناجحة (Passed)": passed,
        "الاختبارات الفاشلة (Failed)": failed,
        "دقة النتائج (Accuracy %)": round(accuracy, 2),
    })


comparison_df = pd.DataFrame(comparison_rows)

st.dataframe(
    comparison_df,
    use_container_width=True,
    hide_index=True,
)


# =========================================================
# شرح استراتيجيات التقييم (Strategy Definitions)
# =========================================================

st.header("📖 استراتيجيات التقييم (Scoring Strategies)")

for strategy, info in STRATEGIES.items():

    if strategy == "Overall":

        st.markdown(
            f"**{info['name']}**: {info['description']} "
            "تمثل هذه الطريقة خط الأساس الحالي (Baseline) "
            "لمحرك التقييم."
        )

    elif strategy == "Fit":

        st.markdown(
            f"**{info['name']}**: {info['description']} "
            "قد تحصل تخصصات ذات تغطية منخفضة على درجات مرتفعة."
        )

    else:

        st.markdown(
            f"**{info['name']}**: {info['description']} "
            "لم يتم اعتمادها بعد، ونتائجها تحتاج إلى اختبارات إضافية."
        )


# =========================================================
# النتائج التفصيلية (Detailed Scenario Results)
# =========================================================

st.header("🔬 النتائج التفصيلية للسيناريوهات (Scenario Results)")

for expected_code, scenario in SCENARIOS.items():

    st.divider()

    st.subheader(
        f"{expected_code} – {scenario['name']}"
    )

    st.markdown(
        f"**التخصص المتوقع (Expected Specialization):** "
        f"{SPECIALIZATIONS[expected_code]}"
    )

    scenario_results = all_results[expected_code]

    # ---------------------------------------------
    # مقارنة الفائزين (Strategy Winners)
    # ---------------------------------------------

    columns = st.columns(3)

    for index, strategy in enumerate(STRATEGIES):

        summary = all_summaries[strategy][expected_code]

        with columns[index]:

            st.markdown(
                f"**{STRATEGIES[strategy]['name']}**"
            )

            if summary["passed"]:

                st.success(
                    f"الفائز (Winner): "
                    f"{summary['winner']} – "
                    f"{SPECIALIZATIONS[summary['winner']]}"
                )

            else:

                st.error(
                    f"الفائز (Winner): "
                    f"{summary['winner']} – "
                    f"{SPECIALIZATIONS[summary['winner']]}"
                )

            st.metric(
                "درجة الفائز (Winner Score)",
                f"{summary['winner_score']:.2f}%",
            )

            st.caption(
                f"المركز الثاني (Second Place): "
                f"{summary['second']} "
                f"({summary['second_score']:.2f}%)"
            )

            st.caption(
                f"الفارق بين المركزين (Ranking Gap): "
                f"{summary['gap']:.2f} نقطة"
            )

    # ---------------------------------------------
    # جدول درجات التخصصات (Specialization Scores)
    # ---------------------------------------------

    rows = []

    for code, values in scenario_results.items():

        rows.append({
            "التخصص (Specialization)": (
                f"{code} – {SPECIALIZATIONS[code]}"
            ),
            "درجة التوافق (Fit Score %)": round(values["Fit"], 2),
            "التغطية (Coverage %)": round(values["Coverage"], 2),
            "الدرجة الإجمالية (Overall Score %)": round(values["Overall"], 2),
            "الدرجة الهجينة (Hybrid Score %)": round(values["Hybrid"], 2),
        })

    details_df = pd.DataFrame(rows)

    details_df = details_df.sort_values(
        "الدرجة الإجمالية (Overall Score %)",
        ascending=False,
    )

    st.markdown(
        "**مقارنة درجات جميع التخصصات (All Specialization Scores)**"
    )

    st.dataframe(
        details_df,
        use_container_width=True,
        hide_index=True,
    )

    # ---------------------------------------------
    # ترتيب التخصصات (Ranking Positions)
    # ---------------------------------------------

    ranking_rows = []

    for code in scenario_results:

        row = {
            "التخصص (Specialization)": (
                f"{code} – {SPECIALIZATIONS[code]}"
            )
        }

        for strategy in STRATEGIES:

            ranked = rank_specializations(
                scenario_results,
                strategy,
            )

            position = next(
                index + 1
                for index, item in enumerate(ranked)
                if item[0] == code
            )

            row[
                f"الترتيب حسب {STRATEGIES[strategy]['name']}"
            ] = position

        ranking_rows.append(row)

    ranking_df = pd.DataFrame(ranking_rows)

    st.markdown(
        "**مراكز التخصصات حسب كل استراتيجية "
        "(Specialization Ranking Positions)**"
    )

    st.dataframe(
        ranking_df.sort_values(
            "الترتيب حسب الدرجة الإجمالية (Overall Score)"
        ),
        use_container_width=True,
        hide_index=True,
    )

    # ---------------------------------------------
    # الأدلة الاصطناعية (Synthetic Evidence)
    # ---------------------------------------------

    with st.expander(
        "عرض الأدلة المستخدمة (View Test Evidence)"
    ):

        evidence_df = pd.DataFrame([
            {
                "الخاصية (Property)": PROPERTY_NAMES.get(
                    property_name,
                    property_name,
                ),
                "قوة الدليل (Evidence Strength)": strength,
            }
            for property_name, strength
            in scenario["evidence"].items()
        ])

        st.dataframe(
            evidence_df,
            use_container_width=True,
            hide_index=True,
        )


# =========================================================
# التقييم النهائي (Final Evaluation)
# =========================================================

st.divider()

st.header("🧭 ملاحظات التقييم النهائي (Final Evaluation)")

st.markdown(
    """
لا نختار استراتيجية التقييم الأفضل (Best Scoring Strategy)
اعتمادًا على دقة النتائج (Accuracy) وحدها، بل يجب مراجعة عدة جوانب:

1. **سلامة المنطق الرياضي (Mathematical Validity):**
   هل طريقة الحساب منطقية ومتوافقة مع هدف النظام؟

2. **قوة الاختبارات (Test Quality):**
   هل السيناريوهات متنوعة وتمثل حالات واقعية؟

3. **الفارق بين النتائج (Ranking Gap):**
   هل يتفوق التخصص الأول بفارق واضح عن التخصص الثاني؟

4. **استقرار النتائج (Stability):**
   هل تتغير النتائج عند إضافة أدلة جديدة؟

5. **قابلية التعميم (Generalization):**
   هل تنجح الاستراتيجية مع سيناريوهات لم تُستخدم أثناء تصميمها؟
"""
)

st.warning(
    """
مهم: هذه الصفحة مخصصة للتجارب والمقارنة فقط
(Experimental Testing).

لا تغيّر هذه الاختبارات طريقة التقييم الفعلية
(Production Scoring Logic) في المشروع.
"""
)
