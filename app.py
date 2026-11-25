
import streamlit as st

from inference_engine import (
    load_knowledge_base,
    run_inference
)

from scoring import (
    calculate_all_scores,
    calculate_all_fit_scores,
    calculate_all_hybrid_scores,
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

    # Preserve an existing session if the app is refreshed mid-questionnaire.
    if "started" not in st.session_state:
        st.session_state.started = (
            st.session_state.completed
            or st.session_state.current_question_id is not None
            or bool(st.session_state.student_profile.get("responses", []))
        )


def reset_questionnaire():

    st.session_state.student_profile = (
        create_student_profile()
    )

    st.session_state.current_question_id = None
    st.session_state.completed = False
    st.session_state.started = False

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

    # Calculate Hybrid Scores
    hybrid_scores = calculate_all_hybrid_scores(
        profile,
        knowledge_base
    )

    # Calculate Fit Scores
    fit_scores = calculate_all_fit_scores(
        profile,
        knowledge_base
    )

    # Calculate Overall Scores
    overall_scores = calculate_all_scores(
        profile,
        knowledge_base
    )

    # Calculate Coverage
    coverages = calculate_all_coverages(
        profile,
        knowledge_base
    )

    # Run Rule-Based Inference
    inference_result = run_inference(
        profile,
        knowledge_base
    )

    # Generate Explanations for Top 3
    explanations = {}

    for code in list(hybrid_scores.keys())[:3]:

        explanations[code] = generate_explanation(
            profile,
            code,
            knowledge_base,
            inference_result["matched_rules"],
            hybrid_scores[code]
        )

    return {
        "scores": hybrid_scores,
        "fit_scores": fit_scores,
        "overall_scores": overall_scores,
        "coverages": coverages,
        "inference": inference_result,
        "explanations": explanations
    }


# --------------------------------------------------
# 6. Landing Page & Header
# --------------------------------------------------

def show_landing_page():
    """Render the editorial-style introduction before the assessment."""

    st.caption("TECHSPEC  /  TECHNICAL SPECIALIZATION ADVISOR")

    with st.container(border=True):
        hero_text, hero_guide = st.columns([1.55, 0.85], gap="large")

        with hero_text:
            st.badge(
                "نظام خبير قائم على القواعد",
                color="green",
                icon=":material/psychology:"
            )

            st.title("اكتشف المسار التقني الذي يشبه طريقة تفكيرك")

            st.markdown(
                """
                ليس عليك اختيار تخصصك بالتخمين.
                يطرح عليك **TechSpec** أسئلة تكيفية لفهم اهتماماتك
                وطريقة تعاملك مع المشكلات التقنية، ثم يحلل الأدلة
                لترتيب التخصصات الأقرب إليك.
                """
            )

            st.write("")

            if st.button(
                "ابدأ التقييم",
                type="primary",
                icon=":material/arrow_forward:",
                width="stretch",
                key="start_assessment"
            ):
                st.session_state.started = True
                initialize_current_question()
                st.rerun()

            st.caption(
                "تجربة إرشادية تساعدك على استكشاف ميولك، "
                "وليست حكمًا نهائيًا على قدراتك."
            )

        with hero_guide:
            st.markdown("#### من الإجابة إلى التوصية")
            st.caption("ثلاث خطوات تشكل رحلة التقييم")

            with st.container(border=True):
                st.markdown("**01 — استكشف**")
                st.caption(
                    "أجب عن أسئلة عامة تكشف اهتماماتك الأولية."
                )

            with st.container(border=True):
                st.markdown("**02 — تعمّق**")
                st.caption(
                    "تتغير الأسئلة تدريجيًا وفق الأدلة التي تقدمها."
                )

            with st.container(border=True):
                st.markdown("**03 — افهم النتيجة**")
                st.caption(
                    "اطّلع على ترتيب التخصصات والعوامل التي أثرت في الترشيح."
                )

    st.write("")

    st.markdown("#### ما الذي يميز تجربة TechSpec؟")

    feature_columns = st.columns(3, gap="medium")

    features = [
        (
            ":material/route:",
            "أسئلة تكيفية",
            "اختيار السؤال التالي يعتمد على إجاباتك والأدلة المتاحة."
        ),
        (
            ":material/rule:",
            "استدلال قائم على القواعد",
            "يقارن محرك الاستدلال الأدلة بالشروط المعرفة لكل تخصص."
        ),
        (
            ":material/insights:",
            "تفسير واضح",
            "يعرض التقييم ترتيب التخصصات والعوامل الإيجابية والسلبية."
        ),
    ]

    for column, (icon, title, description) in zip(feature_columns, features):
        with column:
            with st.container(border=True):
                st.markdown(f"### {icon}")
                st.markdown(f"**{title}**")
                st.caption(description)

    st.write("")

    st.caption(
        "8 تخصصات تقنية  ·  تقييم تكيفي  ·  نتائج قابلة للتفسير"
    )


def show_compact_header():
    """Keep a quiet brand marker on the questionnaire and results screens."""

    brand_column, context_column = st.columns([1, 3])

    with brand_column:
        st.markdown("**TechSpec**")

    with context_column:
        st.caption("مستشار التخصصات التقنية")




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
            f"الحد الأدنى للإجابة: "
            f"{settings['minimum_questions']}"
        )

    # Stage Names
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

    st.markdown(
        f"**المرحلة: {stage_name}**"
    )

    st.markdown(
        "### " + question["text"]
    )

    # Answer Form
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
            width="stretch"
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

    # Scoring Results
    scores = results["scores"]
    fit_scores = results["fit_scores"]
    overall_scores = results["overall_scores"]
    coverages = results["coverages"]

    explanations = results["explanations"]

    inference_result = results["inference"]

    # Completion Message
    st.success(
        "اكتمل الاستبيان بنجاح!"
    )

    st.title("📊 نتائج التحليل")

    st.markdown(
        f"عدد الأسئلة التي أجبت عنها: "
        f"**{len(profile['responses'])}**"
    )

    st.divider()

    # --------------------------------------------------
    # Best Specialization
    # --------------------------------------------------

    best_code = next(iter(scores))

    best_info = knowledge_base["specializations"][
        best_code
    ]

    best_name = best_info.get(
        "name_ar",
        best_info["name"]
    )

    st.subheader(
        "التخصص الأعلى توافقًا معك"
    )

    st.markdown(
        f"## {best_name}"
    )

    st.write(
        best_info["description"]
    )

    # Main Metrics
    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "الدرجة الهجينة (Hybrid Score)",
            f"{scores[best_code]}%"
        )

    with col2:

        st.metric(
            "درجة التوافق (Fit Score)",
            f"{fit_scores[best_code]}%"
        )

    with col3:

        st.metric(
            "التغطية (Coverage)",
            f"{coverages[best_code]}%"
        )

    st.metric(
        "الدرجة الإجمالية (Overall Score)",
        f"{overall_scores[best_code]}%"
    )

    st.caption(
        "الدرجة الهجينة تجمع بين درجة التوافق والتغطية "
        "وفق الأوزان التجريبية المعتمدة في النموذج الأولي. "
        "درجة التوافق تقيس ملاءمة الأدلة المرصودة، "
        "والتغطية توضح مقدار الأدلة المتاحة."
    )

    st.divider()

    # --------------------------------------------------
    # All Specializations
    # --------------------------------------------------

    st.subheader(
        "ترتيب التخصصات"
    )

    st.caption(
        "الترتيب مبني على الدرجة الهجينة (Hybrid Score)."
    )

    for rank, (code, hybrid_score) in enumerate(
        scores.items(),
        start=1
    ):

        specialization = (
            knowledge_base["specializations"][code]
        )

        name = specialization.get(
            "name_ar",
            specialization["name"]
        )

        fit = fit_scores[code]
        overall = overall_scores[code]
        coverage = coverages[code]

        with st.expander(
            f"{rank}. {name} — {hybrid_score}%"
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "الدرجة الهجينة (Hybrid Score)",
                    f"{hybrid_score}%"
                )

                st.metric(
                    "درجة التوافق (Fit Score)",
                    f"{fit}%"
                )

            with col2:

                st.metric(
                    "التغطية (Coverage)",
                    f"{coverage}%"
                )

                st.metric(
                    "الدرجة الإجمالية (Overall Score)",
                    f"{overall}%"
                )

            st.progress(
                hybrid_score / 100
            )

            st.caption(
                specialization["description"]
            )

    st.divider()

    # --------------------------------------------------
    # Explanation of Top 3
    # --------------------------------------------------

    st.subheader(
        "لماذا ظهرت هذه التخصصات؟"
    )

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

            st.markdown(
                "**العوامل الإيجابية:**"
            )

            positive = explanation["positive_factors"]

            if positive:

                for factor in positive:

                    if explanation["is_adaptive_profile"]:

                        st.write(
                            f"- {factor['property']}: "
                            f"قوة الدليل "
                            f"{factor['evidence_strength']}/3 "
                            f"(ظهر في "
                            f"{factor['evidence_count']} إجابة)"
                        )

                    else:

                        st.write(
                            f"- {factor['property']}: "
                            f"الاهتمام "
                            f"{factor['interest']}/4"
                        )

            else:

                st.info(
                    "لا توجد أدلة إيجابية كافية مسجلة لهذا التخصص."
                )

            # Negative Factors
            if explanation["negative_factors"]:

                st.markdown(
                    "**العوامل السلبية:**"
                )

                for factor in explanation["negative_factors"]:

                    st.write(
                        f"- {factor['property']}: "
                        f"درجة النفور "
                        f"{factor['dislike']}/4"
                    )

            # Inference Rules
            st.markdown(
                "**قواعد الاستدلال المتحققة:**"
            )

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

    # --------------------------------------------------
    # Inference Summary
    # --------------------------------------------------

    st.divider()

    st.subheader(
        "ملخص محرك الاستدلال (Inference Engine)"
    )

    matched_rules = inference_result["matched_rules"]

    if matched_rules:

        st.success(
            f"عدد قواعد الاستدلال المتحققة: "
            f"{len(matched_rules)}"
        )

    else:

        st.info(
            "لم تتحقق قواعد استدلال في هذه الجلسة. "
            "تم ترتيب التخصصات باستخدام التقييم الكمي للأدلة."
        )

    # --------------------------------------------------
    # Diagnostics
    # --------------------------------------------------

    st.divider()

    st.subheader(
        "ملاحظات تشخيصية"
    )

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

    # --------------------------------------------------
    # Final Disclaimer
    # --------------------------------------------------

    st.divider()

    st.caption(
        "هذه النتائج إرشادية لمساعدتك على استكشاف المجالات "
        "التقنية المناسبة لميولك، وليست حكمًا نهائيًا "
        "على قدراتك أو فرص نجاحك."
    )

    # --------------------------------------------------
    # Restart
    # --------------------------------------------------

    if st.button(
        "إعادة الاختبار",
        type="primary",
        width="stretch"
    ):

        reset_questionnaire()


# --------------------------------------------------
# 9. Main Application
# --------------------------------------------------

if not st.session_state.started and not st.session_state.completed:

    show_landing_page()

elif st.session_state.completed:

    show_compact_header()
    show_results()

    profile = st.session_state.student_profile

    # Developer Debug
    with st.expander(
        "Developer Debug: Questionnaire Evidence"
    ):

        st.write(
            "### Selected Answers"
        )

        for response in profile["responses"]:

            question = get_question_by_id(
                response["question_id"]
            )

            option = next(
                item
                for item in question["options"]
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

        st.write(
            "### Aggregated Evidence"
        )

        st.json(
            profile["evidence"]
        )

else:

    show_compact_header()
    show_questionnaire()


# --------------------------------------------------
# 10. Footer
# --------------------------------------------------

st.divider()

st.caption(
    "TechSpec | Technical Specialization Expert System"
)
