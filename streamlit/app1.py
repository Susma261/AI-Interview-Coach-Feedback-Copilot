
# app_ui.py
import os
import json
from datetime import datetime
from dataclasses import asdict

import streamlit as st
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# === external project imports (yours) ===
from services.crew_orchestrator import InterviewAnalysisCrew
from utils.file_processor import FileProcessor
from utils.report_generator import ReportGenerator
from models.data_models import InterviewData, JobDescription, AnalysisResult

load_dotenv()

# -------------------------------------------------
# Page setup
# -------------------------------------------------
st.set_page_config(
    page_title="AI Interview Coach & Feedback Copilot",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------
# CSS / small design system
# -------------------------------------------------
CSS = """
<style>
:root{
  --primary:#6C63FF;
  --bg:#0e1117; /* auto-works for dark mode */
  --muted:#7a7f8a;
  --ok:#22c55e; --warn:#f59e0b; --bad:#ef4444;
  --chip:#f1f5f9;
  --card:#ffffff10;
}
div.stButton>button[kind="primary"]{
  border-radius:10px; padding:0.6rem 1rem; font-weight:600;
}
.stepper{display:flex; gap:10px; margin:6px 0 14px;}
.step{
  flex:1; padding:10px 12px; border-radius:12px;
  border:1px solid rgba(125,125,125,.25); position:relative;
  background:rgba(255,255,255,.02);
}
.step .label{font-weight:600; font-size:0.9rem}
.step .sub{font-size:0.75rem; opacity:.8}
.step.active{outline:2px solid var(--primary)}
.badge{
  display:inline-flex; align-items:center; gap:6px;
  border-radius:999px; padding:4px 10px; font-size:0.8rem; font-weight:600;
  background:var(--chip);
}
.kpi-card {
        background: var(--card, #ffffff10);
        padding: 1rem;
        border-radius: 1rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .kpi-title {
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        color: var(--primary, #6C63FF);
    }
    .kpi-value {
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .kpi-help {
        font-size: 0.8rem;
        color: var(--muted, #7a7f8a);
    }

.hr{height:1px; background:rgba(125,125,125,.2); margin:12px 0;}
.star-card{
  border:1px solid rgba(125,125,125,.2); border-radius:16px; padding:16px;
  background:rgba(255,255,255,.03);
}
.pill{display:inline-block; padding:4px 10px; border-radius:999px; font-size:0.78rem; margin-right:6px; margin-bottom:6px; background:var(--chip);}
.sticky-actions{
  position: sticky; top:0; z-index:999;
  background: linear-gradient(180deg, rgba(13,17,23,0.95), rgba(13,17,23,0.75));
  padding:10px 12px; border-radius:12px; border:1px solid rgba(125,125,125,.2);
  backdrop-filter: blur(6px);
}
.small{font-size:0.82rem; color:var(--muted);}
/* STAR Feedback Card */
.star-card {
  background: var(--card, #ffffff10);
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 1rem;
  padding: 1rem;
  margin-top: 0.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

/* Grid layout for Task + Action */
.star-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 0.5rem;
}

/* Score badge */
.badge {
  display: inline-block;
  padding: 0.3rem 0.6rem;
  border-radius: 0.75rem;
  font-size: 0.85rem;
  font-weight: 600;
  background: #6C63FF; /* default purple */
  color: white;
  margin-bottom: 0.75rem;
}

/* Result section */
.star-result {
  margin-top: 0.5rem;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# -------------------------------------------------
# Session state
# -------------------------------------------------
if "step" not in st.session_state: st.session_state.step = 1
if "interview_data" not in st.session_state: st.session_state.interview_data = None
if "job_desc" not in st.session_state: st.session_state.job_desc = None
if "result" not in st.session_state: st.session_state.result = None
if "demo_loaded" not in st.session_state: st.session_state.demo_loaded = False
if "run_real" not in st.session_state: st.session_state.run_real = False

# -------------------------------------------------
# Helpers
# -------------------------------------------------
def stepper(current:int):
    items = [
        ("Inputs", "Upload transcript + JD"),
        ("Analyze", "Run agents"),
        ("Results", "Feedback + exports")
    ]
    cols = st.columns(3)
    for i,(title,sub) in enumerate(items, start=1):
        with cols[i-1]:
            st.markdown(f"""
            <div class="step {'active' if i==current else ''}">
              <div class="label">{i}. {title}</div>
              <div class="sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

def kpi_card(title, value, help_text=""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-help">{help_text}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def env_badge():
    api = os.getenv("MISTRAL_API_KEY")
    color = "#16a34a" if api else "#ef4444"
    status = "API Ready" if api else "No API key in env"
    st.markdown(f"<span class='badge' style='background:{color}1a;color:{color}'>🔐 {status}</span>", unsafe_allow_html=True)

def load_demo_texts():
    transcript = """Interviewer: Tell me about a challenging project...
Candidate: We faced API latency spikes at peak traffic...
... (demo trimmed) ...
Result: 60% response-time improvement and stable peak load."""
    jd = """Senior Software Engineer
- Build scalable services
- Optimize DB queries
- Mentor juniors
Requirements: Python, JS, PostgreSQL, MongoDB, APIs, System Design"""
    skills = "Python, JavaScript, PostgreSQL, MongoDB, API Design, System Architecture, Problem Solving, Team Leadership"
    return transcript, jd, skills

def ensure_inputs(transcript_text, jd_text):
    if not transcript_text:
        st.error("Please add a transcript (upload or paste).")
        return False
    if not jd_text:
        st.error("Please add a job description.")
        return False
    return True

# -------------------------------------------------
# Sidebar (settings only — no API key prompt)
# -------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    env_badge()
    st.divider()

    st.subheader("Analysis Options")
    include_bias = st.checkbox("Include Bias Detection", value=True)
    include_coaching = st.checkbox("Include Coaching Tips", value=True)
    output_format = st.selectbox("Output Format", ["STAR", "Detailed", "Summary"], index=0)

    st.subheader("Exports")
    want_pdf = st.checkbox("Enable PDF", value=True)
    want_json = st.checkbox("Enable JSON", value=False)

    st.caption("Tip: API key must come from your environment (.env / deployment secrets).")

# -------------------------------------------------
# Header + Stepper
# -------------------------------------------------
col_logo, col_title = st.columns([0.1, 0.9])
with col_logo: st.markdown("### 🎯")
with col_title:
    st.markdown("## AI Interview Coach & Feedback Copilot")
    st.write("Make interviews fair, consistent, and fast with AI analysis.")
stepper(st.session_state.step)

# -------------------------------------------------
# STEP 1 — Inputs
# -------------------------------------------------
if st.session_state.step == 1:
    st.markdown("#### Step 1 · Provide Inputs")

    c1, c2 = st.columns([1,1])
    with c1:
        st.subheader("📄 Interview Transcript")
        up = st.file_uploader("Upload transcript (txt, docx, pdf)", type=["txt","docx","pdf"])
        txt = st.text_area("Or paste transcript", height=180, placeholder="Paste the interview transcript here...")

        demo_col1, demo_col2 = st.columns([0.5,0.5])
        with demo_col1:
            if st.button("📝 Load Demo Data"):
                t, j, s = load_demo_texts()
                st.session_state.demo_loaded = True
                st.session_state.demo_transcript = t
                st.session_state.demo_jd = j
                st.session_state.demo_skills = s
                st.rerun()
        with demo_col2:
            if st.session_state.demo_loaded:
                st.success("Demo text loaded. You can tweak it before running.")

        if st.session_state.demo_loaded and not txt and not up:
            txt = st.session_state.demo_transcript

    with c2:
        st.subheader("💼 Job Description")
        title = st.text_input("Job Title", value="Senior Software Engineer" if st.session_state.demo_loaded else "")
        company = st.text_input("Company", value="TechCorp" if st.session_state.demo_loaded else "")
        jd_text = st.text_area("Job Description", height=180,
                               value=st.session_state.demo_jd if st.session_state.demo_loaded else "")
        skills_str = st.text_area("Key Skills (comma-separated)",
                                  value=st.session_state.demo_skills if st.session_state.demo_loaded else "",
                                  height=80)
        exp_level = st.selectbox("Experience Level", ["Entry","Mid","Senior","Lead","Principal"], index=2)
        dept = st.text_input("Department", value="Engineering")

    st.markdown('<div class="hr"></div>', unsafe_allow_html=True)
    btn_col1, btn_col2, _ = st.columns([0.2,0.2,0.6])
    with btn_col1:
        if st.button("➡️ Continue", type="primary"):
            # build text from file or textarea
            file_text = None
            if up:
                file_text = FileProcessor().process_file(up)
            transcript_text = file_text or txt

            if not ensure_inputs(transcript_text, jd_text):
                st.stop()

            # persist to state (uses your dataclasses)
            st.session_state.interview_data = InterviewData(
                transcript=transcript_text,
                candidate_name="",
                interview_date=datetime.now().date().isoformat(),
                interviewer_name="",
                interview_type="Technical"
            )
            st.session_state.job_desc = JobDescription(
                title=title, company=company, description=jd_text,
                key_skills=[s.strip() for s in skills_str.split(",") if s.strip()] if skills_str else [],
                experience_level=exp_level, department=dept
            )
            st.session_state.step = 2
            st.rerun()
    with btn_col2:
        st.button("Reset", on_click=lambda: st.session_state.clear() or st.rerun())

# -------------------------------------------------
# STEP 2 — Analyze
# -------------------------------------------------
elif st.session_state.step == 2:
    st.markdown("#### Step 2 · Run Analysis")
    st.write("Review options on the left. Choose **Real Analysis** or **Quick Demo**.")

    badges = []
    if include_bias: badges.append("Bias Detection")
    if include_coaching: badges.append("Coaching")
    st.markdown("Active modules: " + " ".join([f"<span class='pill'>✅ {b}</span>" for b in badges]) or "<span class='pill'>Core Analysis</span>", unsafe_allow_html=True)

    b1, b2, b3 = st.columns([0.22,0.22,0.56])
    with b1:
        if st.button("🔍 Real Analysis", type="primary"):
            if not os.getenv("MISTRAL_API_KEY"):
                st.error("Missing MISTRAL_API_KEY in environment. Add it to .env or deployment secrets.")
                st.stop()
            st.session_state.run_real = True
            st.rerun()
    with b2:
        if st.button("🎉 Quick Demo"):
            # fabricate a demo AnalysisResult compatible with your dataclass
            demo = AnalysisResult(
                overall_score=8,
                skills_match_percentage=85,
                communication_score=9,
                star_feedback=[
                    {"situation":"Tight deadline project","task":"Deliver under pressure","action":"Prioritized, communicated, re-scoped","result":"On-time delivery","score":8,"category":"behavioral"},
                    {"situation":"DB optimization","task":"Query tuning","action":"Indexes + EXPLAIN plans","result":"60% faster","score":7,"category":"technical"},
                    {"situation":"Team conflict","task":"Resolve architecture dispute","action":"Facilitated pros/cons + prototypes","result":"Consensus build","score":9,"category":"communication"},
                ],
                strengths=["Clear communication","Problem-solving","Database fundamentals","Team collaboration"],
                weaknesses=["Deeper systems knowledge","Scaling exposure","More concrete metrics"],
                bias_flags=0,
                bias_analysis=[],
                coaching_recommendations=[
                    {"category":"technique","current_issue":"Light on specifics","improvement":"Add follow-ups on trade-offs","impact":"Assess depth","priority":"medium"},
                    {"category":"assessment","current_issue":"Unstructured scoring","improvement":"Use rubrics by competency","impact":"More objective","priority":"high"},
                ],
                candidate_feedback_draft="Subject: Thank you for your interview\n\nDear Candidate,\n...\nBest,\nTeam",
                detailed_analysis={},
                analysis_timestamp=datetime.now().isoformat()
            )
            st.session_state.result = demo
            st.session_state.step = 3
            st.rerun()
    with b3:
        st.info("Real Analysis uses your CrewAI agents with Mistral. Demo shows the UI instantly with sample data.")

    # Run real analysis now (after rerun flag)
    if st.session_state.get("run_real"):
        crew = InterviewAnalysisCrew(
            mistral_api_key=os.getenv("MISTRAL_API_KEY"),
            include_bias_detection=include_bias,
            include_coaching=include_coaching,
            output_format=output_format
        )

        # pretty progress UI
        ph_status = st.empty()
        p = st.progress(0, text="Initializing agents...")
        steps = [
            ("Analyzing transcript...", 20),
            ("Mapping skills...", 40),
            ("Detecting bias..." if include_bias else "Skipping bias...", 55 if include_bias else 50),
            ("Generating feedback...", 75),
            ("Preparing coaching..." if include_coaching else "Skipping coaching...", 88 if include_coaching else 82),
            ("Summarizing results...", 95),
        ]
        try:
            for msg, val in steps:
                ph_status.info(msg)
                p.progress(val)
            result = crew.analyze_interview(st.session_state.interview_data, st.session_state.job_desc)
            p.progress(100)
            ph_status.success("Analysis complete.")
            st.session_state.result = result
            st.session_state.step = 3
            st.session_state.run_real = False
            st.rerun()
        except Exception as e:
            ph_status.error(f"Analysis failed: {e}")
            st.stop()

# -------------------------------------------------
# STEP 3 — Results
# -------------------------------------------------
elif st.session_state.step == 3:
    st.markdown("#### Step 3 · Results")

    # Sticky export/action bar
    with st.container():
        st.markdown('<div class="sticky-actions">', unsafe_allow_html=True)
        cA, cB, cC, cD, cE = st.columns([0.16,0.16,0.16,0.16,0.36])
        with cA:
            if st.button("⬅️ Back to Analyze"):
                st.session_state.step = 2; st.rerun()
        with cB:
            if st.button("🔄 New Analysis"):
                keep_opts = {"step":1}
                st.session_state.clear()
                st.session_state.update(keep_opts)
                st.rerun()
        with cC:
            if want_pdf and st.button("📄 PDF Report"):
                pdf_bytes = ReportGenerator().generate_pdf_report(
                    st.session_state.result,
                    st.session_state.interview_data,
                    st.session_state.job_desc
                )
                st.download_button("Download PDF", data=pdf_bytes,
                                   file_name=f"interview_{datetime.now():%Y%m%d_%H%M%S}.pdf",
                                   mime="application/pdf", key="dl_pdf")
        with cD:
            if st.button("📊 Excel Report"):
                xlsx = ReportGenerator().generate_excel_report(
                    st.session_state.result,
                    st.session_state.interview_data,
                    st.session_state.job_desc
                )
                st.download_button("Download Excel", data=xlsx,
                                   file_name=f"interview_{datetime.now():%Y%m%d_%H%M%S}.xlsx",
                                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                   key="dl_xlsx")
        with cE:
            if want_json:
                j = json.dumps(asdict(st.session_state.result), indent=2, default=str)
                st.download_button("⬇️ Export JSON", data=j,
                                   file_name=f"interview_{datetime.now():%Y%m%d_%H%M%S}.json",
                                   mime="application/json", key="dl_json")
        st.markdown('</div>', unsafe_allow_html=True)

    result: AnalysisResult = st.session_state.result

    # KPI row
    k1, k2, k3, k4 = st.columns(4)
    with k1: kpi_card("Overall Score", f"{result.overall_score}/10", help_text="Composite interview performance")
    with k2: kpi_card("Skills Match", f"{result.skills_match_percentage}%", help_text="Match vs JD skills")
    with k3: kpi_card("Communication", f"{result.communication_score}/10", help_text="Clarity & structure")
    with k4:
        flag_emoji = "🟢" if (result.bias_flags or 0)==0 else "🔴"
        kpi_card("Bias Flags", f"{flag_emoji} {result.bias_flags}", help_text="Lower is better")

    st.markdown('<div class="hr"></div>', unsafe_allow_html=True)

        # STAR Feedback
    st.subheader("📝 STAR Feedback")
    if getattr(result, "star_feedback", None):
        for idx, fb in enumerate(result.star_feedback, start=1):
            situation = fb.get('situation', 'Situation not provided')
            category = fb.get('category', 'general').title()
            score = fb.get('score', '—')
            task = fb.get('task', '—')
            action = fb.get('action', '—')
            result_text = fb.get('result', '—')

            st.markdown(
                f"""
                <div class="star-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                    <strong>{idx}. {situation}</strong><br>
                    <span class="small">Category: {category}</span>
                    </div>
                    <div class="badge">⭐ Score: {score}/10</div>
                </div>

                <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-top:1rem;">
                    <div>
                    <strong>Task</strong><br>
                    {task}
                    </div>
                    <div>
                    <strong>Action</strong><br>
                    {action}
                    </div>
                </div>

                <div style="margin-top:1rem;">
                    <strong>Result</strong><br>
                    {result_text}
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.info("No STAR items returned.")


    # Skills analysis
    st.subheader("🎯 Skills Analysis")
    cc1, cc2 = st.columns(2)
    with cc1:
        st.markdown("**Strengths**")
        if result.strengths:
            for s in result.strengths: st.markdown(f"<span class='pill'>✅ {s}</span>", unsafe_allow_html=True)
        else:
            st.caption("None")
    with cc2:
        st.markdown("**Areas to Improve**")
        if result.weaknesses:
            for w in result.weaknesses: st.markdown(f"<span class='pill'>⚠️ {w}</span>", unsafe_allow_html=True)
        else:
            st.caption("None")

    # Bias detection
    if getattr(result, "bias_analysis", None) is not None:
        st.subheader("🛡️ Bias Check")
        if (result.bias_flags or 0) == 0:
            st.success("No bias indicators detected.")
        else:
            st.warning(f"{result.bias_flags} potential bias indicator(s) found:")
            for b in result.bias_analysis or []:
                st.markdown(f"- **{b.get('type','Unknown')}** — {b.get('description','')}")
                if b.get("recommendation"): st.caption(f"Recommendation: {b['recommendation']}")

    # Coaching
    if getattr(result, "coaching_recommendations", None):
        st.subheader("🎓 Interviewer Coaching")
        for rec in result.coaching_recommendations:
            with st.expander(f"{rec.get('category','General').title()} — priority: {rec.get('priority','—')}", expanded=False):
                st.write(rec.get("improvement", rec.get("recommendation","")))
                if rec.get("impact"): st.caption(f"Impact: {rec['impact']}")

    # Candidate email
    if getattr(result, "candidate_feedback_draft", None):
        st.subheader("✉️ Candidate Feedback Draft")
        st.text_area("Email", value=result.candidate_feedback_draft, height=200)

    st.caption(f"Generated: {getattr(result, 'analysis_timestamp', datetime.now().isoformat())}")
