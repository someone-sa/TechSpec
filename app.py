import os
import secrets
import uuid
from flask import Flask, jsonify, render_template_string, request, session

from inference_engine import load_knowledge_base, run_inference
from scoring import (
    calculate_all_scores,
    calculate_all_fit_scores,
    calculate_all_hybrid_scores,
    calculate_all_coverages,
)
from explanation import generate_explanation
from evidence_processor import create_student_profile, process_answer
from adaptive_engine import load_questions, select_next_question


# ------------------------------------------------------------
# TechSpec - Flask web application
# Keeps the existing expert-system engines and replaces only
# the Streamlit presentation/session layer.
# ------------------------------------------------------------

app = Flask(__name__)
app.secret_key = os.environ.get("TECHSPEC_SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False,  # Set True when deployed behind HTTPS.
    MAX_CONTENT_LENGTH=32 * 1024,
)

knowledge_base = load_knowledge_base()
questions_data = load_questions()

# Lightweight server-side session storage for this local prototype.
# Each browser receives only a random session identifier cookie.
SESSION_STORE = {}

STAGE_NAMES = {
    "exploration": "الاستكشاف العام",
    "deepening": "التعمّق في الميول",
    "validation": "التحقق من الميول",
    "final_review": "المراجعة النهائية",
}


def get_session_id():
    if "techspec_sid" not in session:
        session["techspec_sid"] = uuid.uuid4().hex
    return session["techspec_sid"]


def get_student_state(create=False):
    sid = get_session_id()
    if sid not in SESSION_STORE and create:
        SESSION_STORE[sid] = {
            "student_profile": create_student_profile(),
            "current_question_id": None,
            "completed": False,
            "started": False,
        }
    return SESSION_STORE.get(sid)


def get_question_by_id(question_id):
    if question_id is None:
        return None

    for question in questions_data["questions"]:
        if question["id"] == question_id:
            return question
    return None


def get_next_question(student_state):
    return select_next_question(
        questions_data,
        student_state["student_profile"],
        knowledge_base,
    )


def initialize_current_question(student_state):
    if student_state["completed"]:
        return

    if student_state["current_question_id"] is None:
        question = get_next_question(student_state)
        if question is None:
            student_state["completed"] = True
        else:
            student_state["current_question_id"] = question["id"]


def calculate_results(profile):
    hybrid_scores = calculate_all_hybrid_scores(profile, knowledge_base)
    fit_scores = calculate_all_fit_scores(profile, knowledge_base)
    overall_scores = calculate_all_scores(profile, knowledge_base)
    coverages = calculate_all_coverages(profile, knowledge_base)

    inference_result = run_inference(profile, knowledge_base)

    explanations = {}
    for code in list(hybrid_scores.keys())[:3]:
        explanations[code] = generate_explanation(
            profile,
            code,
            knowledge_base,
            inference_result["matched_rules"],
            hybrid_scores[code],
        )

    return {
        "scores": hybrid_scores,
        "fit_scores": fit_scores,
        "overall_scores": overall_scores,
        "coverages": coverages,
        "inference": inference_result,
        "explanations": explanations,
    }


def build_results_payload(profile):
    results = calculate_results(profile)
    scores = results["scores"]
    best_code = next(iter(scores))
    best_info = knowledge_base["specializations"][best_code]

    ranking = []
    for rank, (code, hybrid_score) in enumerate(scores.items(), start=1):
        specialization = knowledge_base["specializations"][code]
        ranking.append({
            "rank": rank,
            "code": code,
            "name": specialization.get("name_ar", specialization["name"]),
            "description": specialization.get("description", ""),
            "hybrid_score": hybrid_score,
            "fit_score": results["fit_scores"][code],
            "coverage": results["coverages"][code],
            "overall_score": results["overall_scores"][code],
        })

    explanation_items = []
    for code, explanation in results["explanations"].items():
        specialization = knowledge_base["specializations"][code]
        explanation_items.append({
            "code": code,
            "name": specialization.get("name_ar", specialization["name"]),
            "positive_factors": explanation.get("positive_factors", []),
            "negative_factors": explanation.get("negative_factors", []),
            "matched_rules": explanation.get("matched_rules", []),
            "is_adaptive_profile": explanation.get("is_adaptive_profile", False),
        })

    matched_rules = results["inference"].get("matched_rules", [])
    diagnostics = profile.get("diagnostics", {})

    selected_answers = []
    for response in profile.get("responses", []):
        question = get_question_by_id(response.get("question_id"))
        if not question:
            continue
        selected_option = next(
            (
                option for option in question.get("options", [])
                if option.get("id") == response.get("selected_option")
            ),
            None,
        )
        selected_answers.append({
            "question_id": question.get("id"),
            "stage": STAGE_NAMES.get(question.get("stage"), question.get("stage", "")),
            "question_text": question.get("text", ""),
            "selected_answer": selected_option.get("text", "") if selected_option else "",
        })

    return {
        "answered_count": len(profile.get("responses", [])),
        "best": {
            "code": best_code,
            "name": best_info.get("name_ar", best_info["name"]),
            "description": best_info.get("description", ""),
            "hybrid_score": scores[best_code],
            "fit_score": results["fit_scores"][best_code],
            "coverage": results["coverages"][best_code],
            "overall_score": results["overall_scores"][best_code],
        },
        "ranking": ranking,
        "explanations": explanation_items,
        "matched_rules": matched_rules,
        "diagnostics": diagnostics,
        "selected_answers": selected_answers,
        "evidence": profile.get("evidence", {}),
    }


def build_state_payload(student_state):
    if not student_state:
        return {"started": False, "completed": False}

    if not student_state["started"]:
        return {"started": False, "completed": False}

    profile = student_state["student_profile"]
    answered_count = len(profile.get("responses", []))
    settings = questions_data["settings"]
    maximum = settings["maximum_questions"]

    if student_state["started"] and not student_state["completed"]:
        initialize_current_question(student_state)

    if student_state["completed"]:
        return {
            "started": True,
            "completed": True,
            "results": build_results_payload(profile),
        }

    question = get_question_by_id(student_state["current_question_id"])
    if question is None:
        return {
            "started": True,
            "completed": True,
            "results": build_results_payload(profile),
        }

    return {
        "started": student_state["started"],
        "completed": False,
        "progress": {
            "answered": answered_count,
            "maximum": maximum,
            "minimum": settings["minimum_questions"],
            "percentage": min(round((answered_count / maximum) * 100), 100) if maximum else 0,
        },
        "question": {
            "id": question["id"],
            "stage": question.get("stage", ""),
            "stage_name": STAGE_NAMES.get(
                question.get("stage"),
                question.get("stage", ""),
            ),
            "text": question["text"],
            "options": [
                {"id": option["id"], "text": option["text"]}
                for option in question.get("options", [])
            ],
        },
    }


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.get("/api/state")
def api_state():
    return jsonify(build_state_payload(get_student_state()))


@app.post("/api/start")
def api_start():
    student_state = get_student_state(create=True)
    student_state["started"] = True
    initialize_current_question(student_state)
    return jsonify(build_state_payload(student_state))


@app.post("/api/answer")
def api_answer():
    student_state = get_student_state()
    if not student_state or not student_state["started"]:
        return jsonify({"error": "لم تبدأ جلسة التقييم بعد."}), 400

    if student_state["completed"]:
        return jsonify(build_state_payload(student_state))

    payload = request.get_json(silent=True) or {}
    question_id = payload.get("question_id")
    selected_option = payload.get("option_id")

    current_question = get_question_by_id(student_state["current_question_id"])
    if not current_question or question_id != current_question["id"]:
        return jsonify({"error": "السؤال الحالي غير متطابق. حدّث الصفحة وحاول مجددًا."}), 409

    valid_option_ids = {
        option["id"] for option in current_question.get("options", [])
    }
    if selected_option not in valid_option_ids:
        return jsonify({"error": "يرجى اختيار إجابة صحيحة قبل المتابعة."}), 400

    process_answer(
        student_state["student_profile"],
        current_question,
        selected_option,
    )

    next_question = get_next_question(student_state)
    if next_question is None:
        student_state["current_question_id"] = None
        student_state["completed"] = True
    else:
        student_state["current_question_id"] = next_question["id"]

    return jsonify(build_state_payload(student_state))


@app.post("/api/reset")
def api_reset():
    sid = get_session_id()
    SESSION_STORE[sid] = {
        "student_profile": create_student_profile(),
        "current_question_id": None,
        "completed": False,
        "started": False,
    }
    return jsonify({"started": False, "completed": False})


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({"error": "حجم الطلب أكبر من المسموح."}), 413


PAGE = r"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#051F20">
  <meta name="description" content="TechSpec يساعدك على استكشاف التخصصات التقنية الأقرب إلى ميولك من خلال تقييم تكيفي.">
  <title>TechSpec | مستشارك التقني</title>
  <style>
    :root {
      color-scheme: dark;
      --forest-950: #051F20;
      --forest-900: #0B2B26;
      --forest-800: #163832;
      --forest-700: #235347;
      --sage-400: #8EB69B;
      --mint-100: #DAF1DE;
      --muted: #9bb9aa;
      --line: rgba(142, 182, 155, .18);
      --panel: rgba(11, 43, 38, .82);
      --shadow: 0 24px 80px rgba(0, 0, 0, .22);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(ellipse at 12% 8%, rgba(35, 83, 71, .30), transparent 34rem),
        radial-gradient(ellipse at 92% 72%, rgba(22, 56, 50, .30), transparent 32rem),
        var(--forest-950);
      color: var(--mint-100);
      font-family: "Segoe UI", Tahoma, Arial, sans-serif;
      line-height: 1.75;
    }

    button { font: inherit; }
    button:focus-visible, a:focus-visible {
      outline: 3px solid var(--sage-400);
      outline-offset: 4px;
    }

    .shell { width: min(1120px, calc(100% - 40px)); margin: 0 auto; }
    .topbar {
      display: flex; align-items: center; justify-content: space-between;
      padding: 26px 0; border-bottom: 1px solid var(--line);
    }
    .brand { display: flex; align-items: center; gap: 12px; text-decoration: none; color: inherit; }
    .brand-mark {
      display: grid; place-items: center; width: 42px; height: 42px;
      border: 1px solid rgba(142,182,155,.35); border-radius: 14px;
      color: var(--sage-400); background: rgba(35,83,71,.35); font-weight: 800;
      letter-spacing: -2px;
    }
    .brand-name { font-size: 18px; font-weight: 800; letter-spacing: .08em; }
    .brand-sub { display: block; color: var(--muted); font-size: 10px; letter-spacing: .13em; direction: ltr; text-align: right; }
    .top-note { color: var(--muted); font-size: 12px; display: flex; align-items: center; gap: 9px; }
    .status-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--sage-400); box-shadow: 0 0 14px var(--sage-400); }

    main { padding: 52px 0 80px; }
    .eyebrow {
      display: inline-flex; align-items: center; gap: 10px;
      color: var(--sage-400); font-size: 11px; letter-spacing: .14em;
      font-weight: 700; text-transform: uppercase; direction: ltr;
    }
    .eyebrow::before { content: ""; width: 26px; height: 1px; background: var(--sage-400); }
    .hero {
      display: grid; grid-template-columns: 1.12fr .88fr; gap: 56px;
      align-items: center; padding: 48px 0 68px;
    }
    h1 {
      margin: 20px 0 18px; max-width: 680px;
      font-size: clamp(38px, 5.2vw, 66px); line-height: 1.23;
      letter-spacing: -.045em; font-weight: 750;
    }
    h1 span { color: var(--sage-400); }
    .hero-copy { max-width: 590px; color: #b5cfc0; font-size: 17px; line-height: 2; margin: 0 0 30px; }
    .primary-btn {
      border: 0; border-radius: 12px; padding: 14px 24px;
      color: #f4fff6; background: var(--forest-700);
      box-shadow: 0 10px 30px rgba(35,83,71,.25);
      cursor: pointer; font-weight: 700; transition: .2s ease;
      display: inline-flex; align-items: center; justify-content: center; gap: 12px;
    }
    .primary-btn:hover { background: #2d6657; transform: translateY(-2px); }
    .primary-btn:disabled { opacity: .5; cursor: not-allowed; transform: none; }
    .text-note { color: var(--muted); font-size: 12px; margin-top: 13px; }

    .visual-card {
      position: relative; min-height: 370px; padding: 30px;
      border: 1px solid var(--line); border-radius: 24px;
      background: linear-gradient(145deg, rgba(22,56,50,.82), rgba(11,43,38,.72));
      box-shadow: var(--shadow); overflow: hidden;
    }
    .visual-card::before {
      content: ""; position: absolute; width: 230px; height: 230px;
      border: 1px solid rgba(142,182,155,.16); border-radius: 50%;
      top: 70px; left: -78px;
      box-shadow: 0 0 0 28px rgba(142,182,155,.025), 0 0 0 58px rgba(142,182,155,.02);
    }
    .visual-kicker { color: var(--muted); font-size: 12px; }
    .visual-title { font-size: 21px; font-weight: 700; margin: 8px 0 24px; }
    .path-list { display: grid; gap: 12px; position: relative; }
    .path-item {
      display: flex; align-items: center; gap: 14px; padding: 13px 15px;
      border-radius: 13px; border: 1px solid rgba(142,182,155,.12);
      background: rgba(5,31,32,.48);
    }
    .path-num {
      width: 30px; height: 30px; flex: 0 0 auto; display: grid; place-items: center;
      border-radius: 9px; background: rgba(142,182,155,.12); color: var(--sage-400);
      font-size: 12px; font-weight: 800;
    }
    .path-item strong { display: block; font-size: 13px; }
    .path-item small { display: block; color: var(--muted); font-size: 11px; }

    .feature-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    .feature {
      padding: 22px; border-top: 1px solid var(--line);
      background: linear-gradient(180deg, rgba(11,43,38,.42), transparent);
    }
    .feature-icon { color: var(--sage-400); font-size: 19px; margin-bottom: 10px; }
    .feature h3 { font-size: 15px; margin: 0 0 5px; }
    .feature p { color: var(--muted); font-size: 12px; margin: 0; }

    .assessment { max-width: 850px; margin: 18px auto 0; }
    .assessment-head {
      display: flex; justify-content: space-between; gap: 16px;
      align-items: end; margin-bottom: 18px;
    }
    .assessment-head h1 { font-size: clamp(27px, 4vw, 42px); margin: 8px 0 0; }
    .counter { color: var(--muted); font-size: 13px; white-space: nowrap; }
    .progress-track { height: 5px; background: rgba(142,182,155,.13); border-radius: 20px; overflow: hidden; margin: 22px 0 32px; }
    .progress-fill { height: 100%; background: linear-gradient(90deg, var(--forest-700), var(--sage-400)); border-radius: inherit; transition: width .4s ease; }
    .question-card {
      border: 1px solid var(--line); border-radius: 22px; padding: clamp(22px, 4vw, 38px);
      background: var(--panel); box-shadow: var(--shadow);
    }
    .stage-pill {
      display: inline-flex; padding: 5px 12px; border-radius: 99px;
      color: var(--sage-400); background: rgba(142,182,155,.10);
      border: 1px solid rgba(142,182,155,.16); font-size: 11px;
    }
    .question-text { font-size: clamp(21px, 3vw, 29px); line-height: 1.65; margin: 17px 0 8px; }
    .question-hint { color: var(--muted); font-size: 13px; margin: 0 0 22px; }
    .options { display: grid; gap: 11px; }
    .option {
      display: flex; align-items: center; gap: 13px; text-align: right;
      width: 100%; border: 1px solid rgba(142,182,155,.16);
      background: rgba(5,31,32,.42); color: var(--mint-100);
      padding: 15px 16px; border-radius: 13px; cursor: pointer;
      transition: border-color .18s, background .18s, transform .18s;
    }
    .option:hover { border-color: rgba(142,182,155,.55); transform: translateX(-2px); }
    .option.selected { border-color: var(--sage-400); background: rgba(35,83,71,.38); }
    .radio-mark {
      width: 18px; height: 18px; flex: 0 0 auto; border-radius: 50%;
      border: 1px solid rgba(142,182,155,.55); display: grid; place-items: center;
    }
    .option.selected .radio-mark { border-color: var(--sage-400); }
    .option.selected .radio-mark::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--sage-400); }
    .question-actions { display: flex; align-items: center; justify-content: space-between; gap: 15px; margin-top: 24px; }
    .subtle { color: var(--muted); font-size: 11px; }
    .error { color: #ffb4a9; background: rgba(130,35,35,.18); border: 1px solid rgba(255,150,130,.22); border-radius: 10px; padding: 10px 14px; margin-top: 15px; font-size: 13px; }

    .results { padding-top: 10px; }
    .result-hero {
      border: 1px solid rgba(142,182,155,.26); border-radius: 24px;
      padding: clamp(24px, 5vw, 42px); background:
        radial-gradient(circle at 10% 20%, rgba(142,182,155,.13), transparent 18rem),
        linear-gradient(135deg, rgba(22,56,50,.94), rgba(11,43,38,.9));
      box-shadow: var(--shadow);
    }
    .result-hero h1 { font-size: clamp(34px, 5vw, 54px); margin: 10px 0; }
    .result-hero p { color: #b9d1c2; max-width: 700px; margin: 0; }
    .score-chip {
      display: inline-flex; align-items: baseline; gap: 5px; margin-top: 24px;
      color: var(--sage-400); font-size: 38px; font-weight: 800; direction: ltr;
    }
    .score-chip small { font-size: 13px; color: var(--muted); font-weight: 500; }
    .metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 16px 0 38px; }
    .metric {
      padding: 18px; border: 1px solid var(--line); border-radius: 15px;
      background: rgba(11,43,38,.58);
    }
    .metric span { display: block; color: var(--muted); font-size: 11px; }
    .metric strong { display: block; font-size: 23px; margin-top: 5px; direction: ltr; text-align: right; }
    .section-title { margin: 38px 0 14px; font-size: 22px; }
    .section-caption { color: var(--muted); font-size: 12px; margin-top: -8px; }
    .ranking { display: grid; gap: 10px; }
    .rank-card {
      border: 1px solid var(--line); border-radius: 15px; padding: 17px 19px;
      background: rgba(11,43,38,.55);
    }
    .rank-top { display: flex; justify-content: space-between; align-items: center; gap: 15px; }
    .rank-name { font-weight: 700; }
    .rank-code { color: var(--muted); font-size: 10px; direction: ltr; display: inline-block; margin-right: 7px; }
    .rank-score { color: var(--sage-400); font-weight: 800; direction: ltr; }
    .bar { height: 5px; border-radius: 10px; background: rgba(142,182,155,.12); margin: 12px 0; overflow: hidden; }
    .bar > i { display: block; height: 100%; border-radius: inherit; background: var(--sage-400); }
    .rank-desc { color: var(--muted); font-size: 12px; margin: 0; }
    details {
      border: 1px solid var(--line); border-radius: 14px;
      background: rgba(11,43,38,.45); margin: 10px 0; overflow: hidden;
    }
    summary { cursor: pointer; padding: 16px 18px; font-weight: 700; }
    details .detail-body { padding: 0 18px 18px; color: #b8d0c1; font-size: 13px; }
    .detail-body h4 { color: var(--sage-400); margin: 14px 0 5px; }
    .detail-body ul { margin: 5px 0 12px; padding-right: 20px; }
    .detail-body li { margin: 4px 0; }
    .notice { color: var(--muted); font-size: 12px; margin: 28px 0; }
    .footer {
      border-top: 1px solid var(--line); padding: 22px 0 30px;
      color: #78988a; font-size: 11px; display: flex; justify-content: space-between; gap: 15px;
    }
    .hidden { display: none !important; }
    .loading { opacity: .65; pointer-events: none; }
    .toast { min-height: 22px; }

    @media (max-width: 760px) {
      .shell { width: min(100% - 28px, 600px); }
      .hero { grid-template-columns: 1fr; gap: 28px; padding: 35px 0 45px; }
      .visual-card { min-height: auto; }
      .feature-grid { grid-template-columns: 1fr; gap: 4px; }
      .feature { padding: 17px 4px; }
      .top-note { font-size: 10px; }
      main { padding-top: 30px; }
      .assessment-head { align-items: start; flex-direction: column; }
      .metrics { grid-template-columns: 1fr; }
      .metric { display: flex; align-items: center; justify-content: space-between; }
      .metric strong { margin: 0; }
      .question-actions { align-items: stretch; flex-direction: column; }
      .question-actions .primary-btn { width: 100%; }
      .footer { flex-direction: column; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important; animation-duration: .01ms !important; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <header class="topbar">
      <a class="brand" href="/" aria-label="TechSpec الصفحة الرئيسية">
        <span class="brand-mark">TS</span>
        <span><span class="brand-name">TECHSPEC</span><span class="brand-sub">TECHNICAL SPECIALIZATION ADVISOR</span></span>
      </a>
      <div class="top-note"><span class="status-dot"></span> نظام خبير قائم على القواعد</div>
    </header>

    <main>
      <section id="landing">
        <div class="hero">
          <div>
            <div class="eyebrow">اكتشف اتجاهك التقني</div>
            <h1>اكتشف المسار التقني الذي <span>يشبه طريقة تفكيرك.</span></h1>
            <p class="hero-copy">
              لا يعتمد TechSpec على سؤال واحد أو اختيار عابر.
              يبدأ من ميولك العامة، ثم يتعمق تدريجيًا في إجاباتك
              ليكشف المجالات التقنية الأقرب إلى اهتماماتك.
            </p>
            <button class="primary-btn" id="startBtn" type="button">
              ابدأ التقييم <span aria-hidden="true">←</span>
            </button>
            <div class="text-note">تقييم تكيفي · 8 تخصصات تقنية · نتائج قابلة للتفسير</div>
          </div>

          <div class="visual-card" aria-label="مراحل التقييم">
            <div class="visual-kicker">رحلتك مع TechSpec</div>
            <div class="visual-title">من الفضول إلى وضوح المسار</div>
            <div class="path-list">
              <div class="path-item"><span class="path-num">01</span><span><strong>استكشف</strong><small>نبدأ بفهم اهتماماتك العامة</small></span></div>
              <div class="path-item"><span class="path-num">02</span><span><strong>تعمّق</strong><small>أسئلة تتكيف مع إجاباتك</small></span></div>
              <div class="path-item"><span class="path-num">03</span><span><strong>افهم النتيجة</strong><small>ترشيحات مدعومة بالأدلة</small></span></div>
            </div>
          </div>
        </div>

        <div class="feature-grid">
          <article class="feature"><div class="feature-icon">◈</div><h3>أسئلة تكيفية</h3><p>يتغير مسار الأسئلة وفق ما تكشفه إجاباتك.</p></article>
          <article class="feature"><div class="feature-icon">⌘</div><h3>استدلال قائم على القواعد</h3><p>يربط النظام الأدلة بقاعدة المعرفة التقنية.</p></article>
          <article class="feature"><div class="feature-icon">⌁</div><h3>تفسير واضح</h3><p>تعرف لماذا ظهرت تخصصات معينة في نتائجك.</p></article>
        </div>
      </section>

      <section id="questionnaire" class="assessment hidden" aria-live="polite">
        <div class="assessment-head">
          <div><div class="eyebrow">رحلة التقييم</div><h1>لنتعرّف على ميولك.</h1></div>
          <div class="counter" id="counter">السؤال 1</div>
        </div>
        <div class="progress-track" role="progressbar" aria-label="تقدم التقييم" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="progressTrack">
          <div class="progress-fill" id="progressFill" style="width:0%"></div>
        </div>
        <div class="question-card">
          <span class="stage-pill" id="stageName"></span>
          <h2 class="question-text" id="questionText"></h2>
          <p class="question-hint">اختر الإجابة الأقرب إلى ما تفضّله فعلًا.</p>
          <div class="options" id="options"></div>
          <div class="toast" id="questionError" role="alert"></div>
          <div class="question-actions">
            <span class="subtle" id="minimumHint"></span>
            <button class="primary-btn" id="continueBtn" type="button" disabled>تأكيد الإجابة <span aria-hidden="true">←</span></button>
          </div>
        </div>
      </section>

      <section id="results" class="results hidden" aria-live="polite"></section>
    </main>

    <footer class="footer">
      <span>TechSpec · Technical Specialization Expert System</span>
      <span>نتائج إرشادية لاستكشاف الميول التقنية</span>
    </footer>
  </div>

  <script>
    const landing = document.getElementById("landing");
    const questionnaire = document.getElementById("questionnaire");
    const resultsSection = document.getElementById("results");
    const startBtn = document.getElementById("startBtn");
    const continueBtn = document.getElementById("continueBtn");
    const optionsBox = document.getElementById("options");
    const questionError = document.getElementById("questionError");
    let currentQuestion = null;
    let selectedOption = null;
    let busy = false;

    function escapeHtml(value) {
      return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      })[char]);
    }

    async function api(url, body = undefined) {
      const response = await fetch(url, {
        method: body === undefined ? "GET" : "POST",
        headers: body === undefined ? {} : {"Content-Type": "application/json"},
        body: body === undefined ? undefined : JSON.stringify(body)
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "حدث خطأ غير متوقع.");
      return data;
    }

    function showView(view) {
      landing.classList.toggle("hidden", view !== "landing");
      questionnaire.classList.toggle("hidden", view !== "questionnaire");
      resultsSection.classList.toggle("hidden", view !== "results");
      window.scrollTo({top: 0, behavior: "smooth"});
    }

    function renderQuestion(state) {
      currentQuestion = state.question;
      selectedOption = null;
      const progress = state.progress;
      document.getElementById("counter").textContent =
        `السؤال ${progress.answered + 1} · ${progress.maximum}`;
      document.getElementById("progressFill").style.width = `${progress.percentage}%`;
      document.getElementById("progressTrack").setAttribute("aria-valuenow", progress.percentage);
      document.getElementById("stageName").textContent = currentQuestion.stage_name;
      document.getElementById("questionText").textContent = currentQuestion.text;
      document.getElementById("minimumHint").textContent =
        `الحد الأدنى للإجابات: ${progress.minimum}`;
      questionError.textContent = "";
      continueBtn.disabled = true;
      optionsBox.innerHTML = "";

      currentQuestion.options.forEach(option => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "option";
        button.setAttribute("aria-pressed", "false");
        button.innerHTML = `<span class="radio-mark" aria-hidden="true"></span><span>${escapeHtml(option.text)}</span>`;
        button.addEventListener("click", () => {
          selectedOption = option.id;
          optionsBox.querySelectorAll(".option").forEach(item => {
            item.classList.remove("selected");
            item.setAttribute("aria-pressed", "false");
          });
          button.classList.add("selected");
          button.setAttribute("aria-pressed", "true");
          continueBtn.disabled = false;
          questionError.textContent = "";
        });
        optionsBox.appendChild(button);
      });
      showView("questionnaire");
    }

    function renderResults(data) {
      const best = data.best;
      const ranking = data.ranking || [];
      const explanations = data.explanations || [];
      const rules = data.matched_rules || [];
      const diagnostics = data.diagnostics || {};

      const rankingHtml = ranking.map(item => `
        <article class="rank-card">
          <div class="rank-top">
            <div><span class="rank-name">${escapeHtml(item.rank)}. ${escapeHtml(item.name)}</span><span class="rank-code">${escapeHtml(item.code)}</span></div>
            <span class="rank-score">${escapeHtml(item.hybrid_score)}%</span>
          </div>
          <div class="bar"><i style="width:${Math.max(0, Math.min(100, Number(item.hybrid_score) || 0))}%"></i></div>
          <p class="rank-desc">${escapeHtml(item.description)}</p>
          <div class="subtle">التوافق ${escapeHtml(item.fit_score)}% · التغطية ${escapeHtml(item.coverage)}% · الإجمالي ${escapeHtml(item.overall_score)}%</div>
        </article>`).join("");

      const explanationHtml = explanations.map(item => {
        const positive = (item.positive_factors || []).map(factor => {
          if (item.is_adaptive_profile) {
            return `<li>${escapeHtml(factor.property)}: قوة الدليل ${escapeHtml(factor.evidence_strength)}/3 (ظهر في ${escapeHtml(factor.evidence_count)} إجابة)</li>`;
          }
          return `<li>${escapeHtml(factor.property)}: الاهتمام ${escapeHtml(factor.interest)}/4</li>`;
        }).join("");
        const negative = (item.negative_factors || []).map(factor =>
          `<li>${escapeHtml(factor.property)}: درجة النفور ${escapeHtml(factor.dislike)}/4</li>`
        ).join("");
        const matched = (item.matched_rules || []).map(rule =>
          `<li>${escapeHtml(rule.description || rule.id || "قاعدة استدلال")}</li>`
        ).join("");
        return `<details ${item.code === best.code ? "open" : ""}>
          <summary>تفسير ترشيح ${escapeHtml(item.name)}</summary>
          <div class="detail-body">
            <h4>العوامل الإيجابية</h4>
            ${positive ? `<ul>${positive}</ul>` : "<p>لا توجد أدلة إيجابية كافية مسجلة لهذا التخصص.</p>"}
            ${negative ? `<h4>العوامل السلبية</h4><ul>${negative}</ul>` : ""}
            <h4>قواعد الاستدلال المتحققة</h4>
            ${matched ? `<ul>${matched}</ul>` : "<p>لم تتحقق قاعدة استدلال لهذا التخصص. قد يظل مرشحًا بناءً على التقييم الكمي للأدلة.</p>"}
          </div></details>`;
      }).join("");

      const diagnosticHtml = Object.entries(diagnostics).map(([name, observations]) =>
        `<h4>${escapeHtml(name)}</h4><ul>${(observations || []).map(item =>
          `<li>السؤال ${escapeHtml(item.question_id)}: ${escapeHtml(item.value)}</li>`
        ).join("")}</ul>`
      ).join("");

      resultsSection.innerHTML = `
        <div class="eyebrow">اكتمل التقييم بنجاح</div>
        <section class="result-hero">
          <div class="subtle">التخصص الأعلى توافقًا معك</div>
          <h1>${escapeHtml(best.name)}</h1>
          <p>${escapeHtml(best.description)}</p>
          <div class="score-chip">${escapeHtml(best.hybrid_score)}% <small>الدرجة الهجينة</small></div>
        </section>
        <div class="metrics">
          <div class="metric"><span>درجة التوافق (Fit Score)</span><strong>${escapeHtml(best.fit_score)}%</strong></div>
          <div class="metric"><span>التغطية (Coverage)</span><strong>${escapeHtml(best.coverage)}%</strong></div>
          <div class="metric"><span>الدرجة الإجمالية (Overall)</span><strong>${escapeHtml(best.overall_score)}%</strong></div>
        </div>
        <h2 class="section-title">ترتيب التخصصات</h2>
        <p class="section-caption">الترتيب مبني على الدرجة الهجينة، ويعرض درجات التوافق والتغطية لكل تخصص.</p>
        <div class="ranking">${rankingHtml}</div>
        <h2 class="section-title">لماذا ظهرت هذه التخصصات؟</h2>
        ${explanationHtml}
        <h2 class="section-title">ملخص محرك الاستدلال</h2>
        <div class="rank-card">
          ${rules.length
            ? `<strong>${rules.length} قاعدة استدلال متحققة</strong><ul>${rules.map(rule => `<li>${escapeHtml(rule.description || rule.id || "قاعدة استدلال")}</li>`).join("")}</ul>`
            : `<p class="rank-desc">لم تتحقق قواعد استدلال في هذه الجلسة. تم ترتيب التخصصات باستخدام التقييم الكمي للأدلة.</p>`}
        </div>
        <h2 class="section-title">ملاحظات تشخيصية</h2>
        <div class="rank-card">${diagnosticHtml || '<p class="rank-desc">لم تُسجل ملاحظات تشخيصية إضافية.</p>'}</div>
        <p class="notice">أجبت عن ${escapeHtml(data.answered_count)} سؤالًا. هذه النتائج إرشادية لمساعدتك على استكشاف المجالات التقنية المناسبة لميولك، وليست حكمًا نهائيًا على قدراتك أو فرص نجاحك.</p>
        <button class="primary-btn" id="restartBtn" type="button">إعادة التقييم <span aria-hidden="true">↻</span></button>
      `;
      document.getElementById("restartBtn").addEventListener("click", resetAssessment);
      showView("results");
    }

    async function loadState() {
      try {
        const state = await api("/api/state");
        if (!state.started) showView("landing");
        else if (state.completed) renderResults(state.results);
        else renderQuestion(state);
      } catch (error) {
        showView("landing");
        questionError.textContent = error.message;
      }
    }

    startBtn.addEventListener("click", async () => {
      if (busy) return;
      busy = true;
      startBtn.disabled = true;
      try {
        const state = await api("/api/start", {});
        if (state.completed) renderResults(state.results);
        else renderQuestion(state);
      } catch (error) {
        alert(error.message);
      } finally {
        busy = false;
        startBtn.disabled = false;
      }
    });

    continueBtn.addEventListener("click", async () => {
      if (!selectedOption || !currentQuestion || busy) return;
      busy = true;
      continueBtn.disabled = true;
      continueBtn.classList.add("loading");
      questionError.textContent = "";
      try {
        const state = await api("/api/answer", {
          question_id: currentQuestion.id,
          option_id: selectedOption
        });
        if (state.completed) renderResults(state.results);
        else renderQuestion(state);
      } catch (error) {
        questionError.textContent = error.message;
        continueBtn.disabled = false;
      } finally {
        busy = false;
        continueBtn.classList.remove("loading");
      }
    });

    async function resetAssessment() {
      try {
        await api("/api/reset", {});
        showView("landing");
      } catch (error) {
        alert(error.message);
      }
    }

    loadState();
  </script>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(
        host=os.environ.get("TECHSPEC_HOST", "127.0.0.1"),
        port=int(os.environ.get("TECHSPEC_PORT", "5000")),
        debug=os.environ.get("TECHSPEC_DEBUG", "true").lower() == "true",
    )
