import streamlit as st
import random
from evaluator import score_answer, gemini_evaluate

# -------------------------------
# Question pool
# -------------------------------
ALL_QUESTIONS = [
    {"id": 1, "level": "basic", "q": "How would you calculate the total sales for Q1 using Excel?"},
    {"id": 2, "level": "basic", "q": "Explain the difference between relative and absolute cell references."},
    {"id": 3, "level": "intermediate", "q": "How would you lookup a customer's email in a large table given their ID?"},
    {"id": 4, "level": "intermediate", "q": "Describe how you would sum sales by region and product (multiple conditions)."},
    {"id": 5, "level": "advanced", "q": "Given messy transaction data you receive as CSVs every week, how would you build a repeatable pipeline in Excel?"},
    {"id": 6, "level": "advanced", "q": "Explain when you would use a PivotTable vs Power Query vs formulas."},
    {"id": 7, "level": "basic", "q": "How do you use conditional formatting to highlight top 10 values in Excel?"},
    {"id": 8, "level": "intermediate", "q": "Explain the difference between COUNTIF and SUMIF functions."},
    {"id": 9, "level": "advanced", "q": "How would you create a dynamic dashboard combining PivotTables and charts?"},
]

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(page_title="Excel Mock Interviewer", layout="wide")

# -------------------------------
# Custom CSS
# -------------------------------
st.markdown("""
<style>
/* Hide Streamlit menu + Deploy */
[data-testid="stToolbar"] {display: none !important;}
[data-testid="stDecoration"] {display: none !important;}
a[data-testid="stToolbarButton"] {display: none !important;}

/* General Button Styling */
div.stButton > button {
    border-radius: 12px;
    padding: 14px 0;
    font-size: 16px;
    font-weight: 600;
    transition: all 0.3s ease-in-out;
    border: none;
    color: white;
    width: 100%;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.4);
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0px 6px 16px rgba(0,0,0,0.6);
    cursor: pointer;
}

/* Start Button */
.start-btn > button { background: linear-gradient(135deg, #ff7e5f, #feb47b); }
.start-btn > button:hover { background: linear-gradient(135deg, #ff6a3d, #ffb347); }

/* Reset Button */
.reset-btn > button { background: linear-gradient(135deg, #d9534f, #c9302c); }
.reset-btn > button:hover { background: linear-gradient(135deg, #c9302c, #a71d2a); }

/* Submit Button */
div.stButton:has(button:contains("Submit Answer")) > button {
    background: linear-gradient(135deg, #28a745, #218838);
}
div.stButton:has(button:contains("Submit Answer")) > button:hover {
    background: linear-gradient(135deg, #218838, #1e7e34);
}

/* Centered New Interview Button */
.center-btn { text-align:center; margin-top:25px; }
.center-btn > button {
    background: linear-gradient(135deg, #007bff, #0056b3) !important;
    color:white !important;
    width: 60% !important;
    font-size:17px !important;
}
.center-btn > button:hover {
    background: linear-gradient(135deg, #0056b3, #004494) !important;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# Title
# -------------------------------
st.markdown("""
<h1 style='text-align:center; color:#4B8BBE;'>AI-Powered Excel Mock Interviewer</h1>
<p style='text-align:center; color:#ccc;'>Practice answering Excel interview questions with instant feedback</p>
<hr style='border:1px solid #333'>
""", unsafe_allow_html=True)

# -------------------------------
# Session State
# -------------------------------
for key in ['current', 'transcript', 'scores', 'questions']:
    if key not in st.session_state:
        st.session_state[key] = [] if key != 'current' else 0

# -------------------------------
# Instructions
# -------------------------------
with st.expander("📘 Interview Instructions", expanded=True):
    st.write("""
    - Answer each question in detail.  
    - Your answers will be evaluated and scored automatically.  
    - Scores are on a 0-100 scale and feedback is provided.  
    - Once completed, you will receive a performance summary.  
    - Use the feedback to improve your Excel interview skills.  
    """)

# -------------------------------
# Start / Reset Buttons
# -------------------------------
col1, col2 = st.columns(2)

with col1:
    with st.container():
        st.markdown('<div class="start-btn">', unsafe_allow_html=True)
        if st.button("🚀 Start Interview", use_container_width=True):
            st.session_state.current = 0
            st.session_state.transcript = []
            st.session_state.scores = []
            st.session_state.questions = random.sample(ALL_QUESTIONS, k=6)
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

with col2:
    with st.container():
        st.markdown('<div class="reset-btn">', unsafe_allow_html=True)
        if st.button("🧹 Reset Transcript", use_container_width=True):
            st.session_state.current = 0
            st.session_state.transcript = []
            st.session_state.scores = []
            st.session_state.questions = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# Current Question
# -------------------------------
if st.session_state.questions and st.session_state.current < len(st.session_state.questions):
    qobj = st.session_state.questions[st.session_state.current]

    # Question Card
    st.markdown(f"""
    <div style="
        background:linear-gradient(135deg,#1e1e2f,#2a2a40);
        padding:20px;
        border-radius:15px;
        margin-bottom:20px;
        box-shadow:0px 4px 15px rgba(0,0,0,0.4);
        color:#e8e8e8;
    ">
        <h4>Question {st.session_state.current+1} of {len(st.session_state.questions)}</h4>
        <p style="font-size:18px;">{qobj['q']}</p>
        <span style="font-size:14px; color:#aaa;">Level: {qobj['level'].title()}</span>
    </div>
    """, unsafe_allow_html=True)

    # Progress bar
    st.progress((st.session_state.current) / len(st.session_state.questions))

    # Answer input
    st.markdown("🔥 **Your Answer**")
    answer = st.text_area("", key=f"ans_{st.session_state.current}", height=160)

    # Submit Button
    if st.button("✅ Submit Answer", use_container_width=True) and answer.strip():
        score, explanation = score_answer(answer, level=qobj['level'])
        ai_eval = gemini_evaluate(answer, qobj['q'])

        if ai_eval and 'score' in ai_eval:
            final_score = int((score * 0.5) + (int(ai_eval['score']) * 0.5))
            rationale = ai_eval.get('rationale', '') + "\n" + explanation
            recommendations = ai_eval.get('recommendations', [])
        else:
            final_score = score
            rationale = explanation
            recommendations = []

        st.session_state.transcript.append({
            'question_id': qobj['id'],
            'question': qobj['q'],
            'level': qobj['level'],
            'answer': answer,
            'score': final_score,
            'rationale': rationale,
            'recommendations': recommendations
        })

        st.session_state.scores.append(final_score)
        st.session_state.current += 1
        st.rerun()

# -------------------------------
# Summary
# -------------------------------
elif st.session_state.questions and st.session_state.scores:
    st.markdown("<h2 style='text-align:center;'>📊 Interview Complete — Performance Summary</h2>", unsafe_allow_html=True)

    avg = sum(st.session_state.scores) / len(st.session_state.scores)
    st.markdown(f"<h2 style='text-align:center; color:#4B8BBE;'>{avg:.1f}/100</h2>", unsafe_allow_html=True)

    for t in st.session_state.transcript:
        score_class = (
            "background:#28a745;color:white;"
            if t['score'] >= 80 else
            "background:#ffc107;color:black;"
            if t['score'] >= 50 else
            "background:#dc3545;color:white;"
        )

        # Answer Card (same size as Question card)
        st.markdown(f"""
        <div style="
            background:#1b1b2f;
            padding:20px;
            margin-bottom:20px;
            border-radius:15px;
            border-left:8px solid #4B8BBE;
            box-shadow:0px 4px 15px rgba(0,0,0,0.4);
            color:#e8e8e8;
            font-size:16px;
            line-height:1.5;
        ">
            <b>Q:</b> {t['question']}<br><br>
            <b>A:</b> {t['answer']}<br><br>
            <span style="padding:6px 12px;border-radius:8px; font-weight:bold;{score_class}">
                {t['score']}/100
            </span><br><br>
            <b>Notes:</b> {t['rationale']}
        </div>
        """, unsafe_allow_html=True)

    # Final feedback
    if avg >= 80:
        st.success("🌟 Strong Excel skills — ready for advanced tasks.")
    elif avg >= 50:
        st.info("⚡ Moderate skills — can handle day-to-day tasks but would benefit from upskilling.")
    else:
        st.warning("📌 Needs improvement — recommend training on formulas, lookup functions, and data cleaning.")

    # Centered Restart button
    st.markdown('<div class="center-btn">', unsafe_allow_html=True)
    if st.button("🔄 Start a New Interview", use_container_width=True):
        st.session_state.current = 0
        st.session_state.transcript = []
        st.session_state.scores = []
        st.session_state.questions = random.sample(ALL_QUESTIONS, k=6)
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
