
import streamlit as st

from inference_engine import (
    load_knowledge_base,
    run_inference
)

from scoring import (
    calculate_all_scores,
    calculate_all_coverages
)

from explanation import generate_explanation

from evidence_processor import (
    create_student_profile,
    process_answer
)

from adaptive_engine import (
    load_questions,
    select_next_question
)


# --------------------------------------------------
# 1. Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="TechSpec | Technical Specialization Advisor",
    page_icon="🎓",
    layout="wide"
)


# --------------------------------------------------
# 2. Load Data
# --------------------------------------------------

@st.cache_data
def get_knowledge_base():
    return load_knowledge_base()


@st.cache_data
def get_questions_data():
    return load_questions()


knowledge_base = get_knowledge_base()
questions_data = get_questions_data()


# --------------------------------------------------
# 3. Session Initialization
# --------------------------------------------------

def initialize_session():
    if "student_profile" not in st.session_state:
        st.session_state.student_profile = (
            create_student_profile()
        )

    if "current_question_id" not in st.session_state:
        st.session_state.current_question_id = None

    if "completed" not in st.session_state:
        st.session_state.completed = False


def reset_questionnaire():
    st.session_state.student_profile = (
        create_student_profile()
    )

    st.session_state.current_question_id = None
    st.session_state.completed = False

    st.rerun()


initialize_session()


# --------------------------------------------------
# 4. Question Helpers
# --------------------------------------------------

def get_question_by_id(question_id):
    for question in questions_data["questions"]:
        if question["id"] == question_id:
            return question

    return None


def get_next_question():
    return select_next_question(
        questions_data,
        st.session_state.student_profile,
        knowledge_base
    )


def initialize_current_question():
    if st.session_state.completed:
        return

    if st.session_state.current_question_id is None:
        question = get_next_question()

        if question is None:
            st.session_state.completed = True
        else:
            st.session_state.current_question_id = (
                question["id"]
            )


# --------------------------------------------------
# 5. Result Calculation
# --------------------------------------------------

def calculate_results():
    profile = st.session_state.student_profile

    scores = calculate_all_scores(
        profile,
        knowledge_base
    )

    coverages = calculate_all_coverages(
        profile,
        knowledge_base
    )

    inference_result = run_inference(
        profile,
        knowledge_base
    )

    explanations = {}

    for code in list(scores.keys())[:3]:
        explanations[code] = generate_explanation(
            profile,
            code,
            knowledge_base,
            inference_result["matched_rules"],
            scores[code]
        )

    return {
        "scores": scores,
        "coverages": coverages,
        "inference": inference_result,
        "explanations": explanations
    }


# --------------------------------------------------
# 6. Header
# --------------------------------------------------

st.title("🎓 TechSpec")

st.subheader("Technical Specialization Expert System")

st.markdown(
    """
    يساعدك TechSpec على استكشاف ميولك التقنية
    وتحديد التخصصات الأقرب إلى اهتماماتك من خلال
    استبيان تكيفي يتغير بناءً على إجاباتك.
    """
)

st.divider()


# --------------------------------------------------
# 7. Questionnaire Interface
# --------------------------------------------------

def show_questionnaire():

    profile = st.session_state.student_profile

    total_answered = len(profile["responses"])

    settings = questions_data["settings"]

    maximum = settings["maximum_questions"]

    initialize_current_question()

    if st.session_state.completed:
        return

    question = get_question_by_id(
        st.session_state.current_question_id
    )

    if question is None:
        st.session_state.completed = True
        st.rerun()
        return

    # Progress
    st.progress(
        min(total_answered / maximum, 1.0)
    )

    col1, col2 = st.columns(2)

    with col1:
        st.caption(
            f"السؤال {total_answered + 1} من {maximum}"
        )

    with col2:
        st.caption(
            f"الحد الأدنى للإجابة: {settings['minimum_questions']}"
        )

    # Stage names
    stage_names = {
        "exploration": "الاستكشاف العام",
        "deepening": "التعمق في الميول",
        "validation": "التحقق من الميول",
        "final_review": "المراجعة النهائية"
    }

    stage_name = stage_names.get(
        question["stage"],
        question["stage"]
    )

    st.markdown(f"**المرحلة: {stage_name}**")

    st.markdown("### " + question["text"])

    # Answer form
    with st.form(
        key=f"question_form_{question['id']}"
    ):

        option_ids = [
            option["id"]
            for option in question["options"]
        ]

        option_texts = {
            option["id"]: option["text"]
            for option in question["options"]
        }

        selected_option = st.radio(
            "اختر الإجابة الأقرب إليك:",
            options=option_ids,
            format_func=lambda option_id: (
                option_texts[option_id]
            ),
            index=None
        )

        submitted = st.form_submit_button(
            "تأكيد الإجابة والانتقال للسؤال التالي",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if selected_option is None:
                st.warning(
                    "يرجى اختيار إجابة قبل المتابعة."
                )

            else:
                process_answer(
                    profile,
                    question,
                    selected_option
                )

                next_question = get_next_question()

                if next_question is None:
                    st.session_state.current_question_id = None
                    st.session_state.completed = True

                else:
                    st.session_state.current_question_id = (
                        next_question["id"]
                    )

                st.rerun()


# --------------------------------------------------
# 8. Results Interface
# --------------------------------------------------

def show_results():

    profile = st.session_state.student_profile

    results = calculate_results()

    scores = results["scores"]
    coverages = results["coverages"]

    explanations = results["explanations"]

    st.success("اكتمل الاستبيان بنجاح!")

    st.title("📊 نتائج التحليل")

    st.markdown(
        f"عدد الأسئلة التي أجبت عنها: **{len(profile['responses'])}**"
    )

    st.divider()

    # Best specialization
    best_code = next(iter(scores))

    best_info = knowledge_base["specializations"][
        best_code
    ]

    best_explanation = explanations[best_code]

    best_name = best_info.get(
        "name_ar",
        best_info["name"]
    )

    st.subheader("التخصص الأعلى توافقًا معك")

    st.markdown(f"## {best_name}")

    st.write(best_info["description"])

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "درجة التوافق",
            f"{scores[best_code]}%"
        )

    with col2:
        st.metric(
            "تغطية الأدلة",
            f"{coverages[best_code]}%"
        )

    st.caption(
        "درجة التوافق تقيس مدى توافق الأدلة المسجلة مع التخصص. "
        "أما تغطية الأدلة فتوضح مقدار المعلومات المتاحة "
        "التي استند إليها التقييم."
    )

    st.divider()

    # All specializations
    st.subheader("ترتيب التخصصات")

    for code, score in scores.items():

        specialization = (
            knowledge_base["specializations"][code]
        )

        name = specialization.get(
            "name_ar",
            specialization["name"]
        )

        coverage = coverages[code]

        with st.expander(
            f"{name} — {score}% توافق"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "التوافق",
                    f"{score}%"
                )

            with col2:
                st.metric(
                    "تغطية الأدلة",
                    f"{coverage}%"
                )

            st.progress(score / 100)

            st.caption(
                specialization["description"]
            )

    st.divider()

    # Explanation of top 3
    st.subheader("لماذا ظهرت هذه التخصصات؟")

    for code, explanation in explanations.items():

        specialization = (
            knowledge_base["specializations"][code]
        )

        name = specialization.get(
            "name_ar",
            specialization["name"]
        )

        with st.expander(
            f"تفسير ترشيح {name}",
            expanded=(code == best_code)
        ):

            st.markdown("**العوامل الإيجابية:**")

            positive = explanation["positive_factors"]

            if positive:

                for factor in positive:

                    if explanation["is_adaptive_profile"]:
                        st.write(
                            f"- {factor['property']}: "
                            f"قوة الدليل {factor['evidence_strength']}/3 "
                            f"(ظهر في {factor['evidence_count']} إجابة)"
                        )

                    else:
                        st.write(
                            f"- {factor['property']}: "
                            f"الاهتمام {factor['interest']}/4"
                        )

            else:
                st.info(
                    "لا توجد أدلة إيجابية كافية مسجلة لهذا التخصص."
                )

            if explanation["negative_factors"]:

                st.markdown("**العوامل السلبية:**")

                for factor in explanation["negative_factors"]:
                    st.write(
                        f"- {factor['property']}: "
                        f"درجة النفور {factor['dislike']}/4"
                    )

            # Rules
            st.markdown("**قواعد الاستدلال المتحققة:**")

            matched_rules = explanation["matched_rules"]

            if matched_rules:

                for rule in matched_rules:
                    st.write(
                        f"- {rule.get('description', rule['id'])}"
                    )

            else:
                st.caption(
                    "لم تتحقق قاعدة استدلال لهذا التخصص. "
                    "قد يظل مرشحًا بناءً على التقييم الكمي للأدلة."
                )

    # Diagnostics
    st.divider()

    st.subheader("ملاحظات تشخيصية")

    diagnostics = profile["diagnostics"]

    if diagnostics:

        for diagnostic_name, observations in diagnostics.items():

            st.markdown(
                f"**{diagnostic_name}**"
            )

            for observation in observations:
                st.write(
                    f"- السؤال {observation['question_id']}: "
                    f"{observation['value']}"
                )

    else:
        st.info(
            "لم تُسجل ملاحظات تشخيصية إضافية."
        )

    st.divider()

    st.caption(
        "هذه النتائج إرشادية لمساعدتك على استكشاف المجالات "
        "التقنية المناسبة لميولك، وليست حكمًا نهائيًا "
        "على قدراتك أو فرص نجاحك."
    )

    if st.button(
        "إعادة الاختبار",
        type="primary",
        use_container_width=True
    ):
        reset_questionnaire()


# --------------------------------------------------
# 9. Main Application
# --------------------------------------------------

if st.session_state.completed:

    show_results()

    profile = st.session_state.student_profile

    with st.expander("Developer Debug: Questionnaire Evidence"):

        st.write("### Selected Answers")

        for response in profile["responses"]:
            question = get_question_by_id(
                response["question_id"]
            )

            option = next(
                item for item in question["options"]
                if item["id"] == response["selected_option"]
            )

            st.write({
                "question": question["id"],
                "stage": question["stage"],
                "question_text": question["text"],
                "selected_answer": option["text"],
                "evidence": option.get("evidence", []),
                "diagnostics": option.get("diagnostics", {})
            })

        st.write("### Aggregated Evidence")

        st.json(profile["evidence"])

else:

    show_questionnaire()


# --------------------------------------------------
# 10. Footer
# --------------------------------------------------

st.divider()

st.caption(
    "TechSpec | Technical Specialization Expert System"
)
