
import streamlit as st

from inference_engine import load_knowledge_base, run_inference
from scoring import calculate_all_scores
from explanation import generate_explanation


# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="TechSpec",
    page_icon="💻",
    layout="wide"
)


# ==========================================
# 2. Load Knowledge Base
# ==========================================

@st.cache_data
def get_knowledge_base():
    return load_knowledge_base()


knowledge_base = get_knowledge_base()

properties = knowledge_base["properties"]
specializations = knowledge_base["specializations"]


# ==========================================
# 3. Header
# ==========================================

st.title("💻 TechSpec")

st.subheader(
    "Technical Specialization Expert System"
)

st.write(
    "اكتشف التخصص التقني الأقرب إلى اهتماماتك "
    "من خلال نظام خبير يعتمد على قواعد المعرفة والاستدلال."
)

st.divider()


# ==========================================
# 4. Introduction
# ==========================================

st.header("مرحبًا بك في TechSpec")

st.write(
    """
    يساعدك TechSpec على استكشاف التخصصات التقنية
    المناسبة لاهتماماتك وميولك.

    أجب عن الأسئلة التالية بصدق، وسيقوم النظام
    بتحليل إجاباتك ومقارنتها بثمانية تخصصات تقنية.
    """
)

with st.expander("كيف يعمل النظام؟"):
    st.write(
        """
        1. تحدد مستوى اهتمامك بكل خاصية تقنية.
        2. تحدد مستوى نفورك من الخصائص نفسها.
        3. يفحص النظام إجاباتك باستخدام قواعد الاستدلال.
        4. يحسب درجة التوافق مع كل تخصص.
        5. يعرض النتائج مع تفسير أسباب الترشيح.
        """
    )


# ==========================================
# 5. Questionnaire
# ==========================================

st.divider()

st.header("استبيان الاهتمامات التقنية")

st.write(
    "قيّم اهتمامك ونفورك من كل خاصية باستخدام "
    "مقياس من 0 إلى 4."
)

st.caption(
    "0 = لا يوجد | 1 = منخفض جدًا | "
    "2 = متوسط | 3 = مرتفع | 4 = مرتفع جدًا"
)


student_profile = {}

with st.form("techspec_questionnaire"):

    for property_id, property_info in properties.items():

        property_name = property_info["key"]

        display_name = property_info.get(
            "name_ar",
            property_info.get("name", property_name)
        )

        with st.expander(display_name):

            col1, col2 = st.columns(2)

            with col1:
                interest = st.slider(
                    "مستوى الاهتمام",
                    min_value=0,
                    max_value=4,
                    value=0,
                    key=f"interest_{property_name}"
                )

            with col2:
                dislike = st.slider(
                    "مستوى النفور",
                    min_value=0,
                    max_value=4,
                    value=0,
                    key=f"dislike_{property_name}"
                )

            if interest >= 3 and dislike >= 3:
                st.warning(
                    "لاحظنا وجود اهتمام ونفور مرتفعين "
                    "للخاصية نفسها. راجع إجابتك إن لزم."
                )

            student_profile[property_name] = {
                "interest": interest,
                "dislike": dislike
            }

    submitted = st.form_submit_button(
        "تحليل إجاباتي",
        use_container_width=True
    )


# ==========================================
# 6. Analyze Student Profile
# ==========================================

if submitted:

    has_answers = any(
        value["interest"] > 0 or value["dislike"] > 0
        for value in student_profile.values()
    )

    if not has_answers:

        st.warning(
            "يرجى الإجابة عن بعض الخصائص على الأقل "
            "قبل تحليل النتائج."
        )

    else:

        # Run inference engine
        inference_results = run_inference(
            student_profile,
            knowledge_base
        )

        # Run scoring engine
        scores = calculate_all_scores(
            student_profile,
            knowledge_base
        )

        st.session_state["student_profile"] = student_profile
        st.session_state["inference_results"] = inference_results
        st.session_state["scores"] = scores

        st.success("تم تحليل إجاباتك بنجاح!")


# ==========================================
# 7. Display Results
# ==========================================

if "scores" in st.session_state:

    st.divider()

    st.header("📊 نتائج التحليل")

    scores = st.session_state["scores"]

    student_profile = st.session_state["student_profile"]

    inference_results = st.session_state["inference_results"]

    # Get the highest scoring specialization
    best_specialization = next(iter(scores))

    best_score = scores[best_specialization]

    best_info = specializations[best_specialization]

    st.subheader("التخصص الأعلى توافقًا معك")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(
            f"### {best_info['name_ar']}"
        )

        st.write(best_info["description"])

    with col2:
        st.metric(
            "درجة التوافق",
            f"{best_score}%"
        )

    st.divider()

    # Display all scores
    st.subheader("مقارنة التخصصات")

    for specialization_code, score in scores.items():

        specialization = specializations[
            specialization_code
        ]

        name = specialization["name_ar"]

        col1, col2 = st.columns([3, 1])

        with col1:
            st.write(f"**{name}**")
            st.progress(int(round(score)))

        with col2:
            st.write(f"**{score}%**")

    st.divider()

    # Display inference results
    st.subheader("أدلة الاستدلال")

    matched_rules = inference_results["matched_rules"]

    if matched_rules:

        st.write(
            "القواعد التي تحققت بناءً على إجاباتك:"
        )

        for rule in matched_rules:

            specialization_name = specializations[
                rule["specialization"]
            ]["name_ar"]

            with st.expander(
                f"{rule['id']} – {specialization_name}"
            ):

                st.write(rule["explanation"])

    else:

        st.info(
            "لم تتحقق شروط أي قاعدة استدلال في هذه الإجابات. "
            "لا يزال النظام يستطيع عرض درجات التوافق "
            "المحسوبة من نموذج الأوزان."
        )

    st.divider()

    # Display explanation for top 3 specializations
    st.subheader("لماذا رشحنا هذه التخصصات؟")

    top_three = list(scores.items())[:3]

    for specialization_code, score in top_three:

        explanation = generate_explanation(
            student_profile,
            specialization_code,
            knowledge_base,
            matched_rules,
            score
        )

        specialization = explanation["specialization"]

        with st.expander(
            f"{specialization['name_ar']} – {score}%"
        ):

            st.write(specialization["description"])

            st.markdown("**الخصائص الإيجابية:**")

            if explanation["positive_factors"]:

                for factor in explanation["positive_factors"]:

                    st.write(
                        f"- {factor['property']} "
                        f"(الاهتمام: {factor['interest']}/4)"
                    )

            else:

                st.write("لا توجد خصائص إيجابية مرتفعة.")

            st.markdown("**الخصائص التي يوجد منها نفور:**")

            if explanation["negative_factors"]:

                for factor in explanation["negative_factors"]:

                    st.write(
                        f"- {factor['property']} "
                        f"(النفور: {factor['dislike']}/4)"
                    )

            else:

                st.write("لا توجد خصائص ذات نفور مرتفع.")

            st.markdown("**قواعد الاستدلال الداعمة:**")

            if explanation["matched_rules"]:

                for rule in explanation["matched_rules"]:
                    st.write(
                        f"- {rule['id']}: {rule['explanation']}"
                    )

            else:

                st.write(
                    "لم تتحقق قاعدة استدلال لهذا التخصص."
                )

    st.divider()

    st.caption(
        "تنويه: درجات التوافق مؤشرات مبنية على "
        "اهتماماتك وأوزان قاعدة المعرفة، "
        "وليست احتمالات للنجاح أو ضمانًا للتميز في التخصص."
    )
