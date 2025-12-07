#app.py
import os
import sys
import streamlit as st
from dotenv import load_dotenv

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.mistral_client import MistralClient
from models.data_models import InterviewData, JobDescription
from agents.transcript_analyzer import TranscriptAnalyzerAgent
from agents.skill_mapper import SkillsMapperAgent
from agents.bias_detector import BiasDetectorAgent
from agents.feedback_generator import FeedbackGeneratorAgent
from agents.coach_agent import CoachAgent
from agents.summary_agent import SummaryAgent
from utils.file_processor import FileProcessor
from utils.report_generator import ReportGenerator  # Your existing report generator
from models.data_models import AnalysisResult

# Load environment variables
load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

st.set_page_config(
    page_title="AI Interview Coach",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Interview Coach")
st.markdown("Upload an interview transcript, configure settings, and receive AI-powered analysis.")

# Sidebar: Metadata input
st.sidebar.header("Interview Metadata")
candidate_name = st.sidebar.text_input("Candidate Name", value="John Doe")
interview_date = st.sidebar.date_input("Interview Date")
interviewer_name = st.sidebar.text_input("Interviewer Name", value="Jane Smith")
interview_type = st.sidebar.selectbox("Interview Type", ["Technical", "HR", "Managerial", "Other"])

# Sidebar: Job description inputs
st.sidebar.header("Job Description")
job_title = st.sidebar.text_input("Job Title", value="Software Engineer")
job_company = st.sidebar.text_input("Company", value="TechCorp")  # Added company input
job_description_text = st.sidebar.text_area("Job Description", value="Describe the role here...")
job_key_skills = st.sidebar.text_area("Key Skills (comma separated)", value="Python, Machine Learning, Communication Skills")
job_experience_level = st.sidebar.selectbox("Experience Level", ["Entry", "Mid", "Senior"])
job_department = st.sidebar.text_input("Department", value="Engineering")

# File upload
uploaded_file = st.file_uploader("📄 Upload Interview Transcript (TXT, DOCX, PDF)", type=["txt", "docx", "pdf"])

if uploaded_file:
    processor = FileProcessor()
    try:
        transcript_text = processor.process_file(uploaded_file)
    except Exception as e:
        st.error(f"File processing failed: {e}")
        transcript_text = ""
else:
    transcript_text = ""

# Process button
if st.button("🚀 Analyze Interview") and transcript_text:
    # Create data models
    interview_data = InterviewData(
        candidate_name=candidate_name,
        interview_date=str(interview_date),
        interviewer_name=interviewer_name,
        interview_type=interview_type,
        transcript=transcript_text
    )

    job_description = JobDescription(
        title=job_title,
        company=job_company,
        description=job_description_text,
        key_skills=[skill.strip() for skill in job_key_skills.split(",") if skill.strip()],
        experience_level=job_experience_level,
        department=job_department
    )

    # Initialize AI client
    mistral_client = MistralClient(api_key=MISTRAL_API_KEY)

    # Initialize agents
    transcript_analyzer = TranscriptAnalyzerAgent(mistral_client)
    skills_mapper = SkillsMapperAgent(mistral_client)
    bias_detector = BiasDetectorAgent(mistral_client)
    feedback_generator = FeedbackGeneratorAgent(mistral_client)
    coach_agent = CoachAgent(mistral_client)
    summary_agent = SummaryAgent(mistral_client)

    with st.spinner("Analyzing transcript..."):

        # Run pipeline
        transcript_analysis = transcript_analyzer.execute(interview_data, job_description)
        skills_analysis = skills_mapper.execute(interview_data, job_description)  # renamed from skills_map
        bias_analysis = bias_detector.execute(interview_data, job_description)   # renamed from bias_warnings

        # Prepare combined analysis_outputs dictionary for coach_agent (or however it expects)
        analysis_outputs = {
            "transcript_analysis": transcript_analysis,
            "skills_analysis": skills_analysis,
            "bias_analysis": bias_analysis
        }

        feedback = feedback_generator.execute(
            interview_data=interview_data,
            job_description=job_description,
            transcript_analysis=transcript_analysis,
            skills_analysis=skills_analysis,
            bias_analysis=bias_analysis
        )

        # Convert dict to AnalysisResult dataclass object
        analysis_result = AnalysisResult.from_dict(feedback)

        # Initialize report generator
        report_gen = ReportGenerator()

        # Generate PDF report bytes (you can also generate Excel or text reports similarly)
        pdf_report_bytes = report_gen.generate_pdf_report(analysis_result, interview_data, job_description)

        # Streamlit expects strings, so decode bytes to string
        try:
            pdf_report_text = pdf_report_bytes.decode('utf-8')
        except Exception:
            # fallback if decoding fails, just show a message
            pdf_report_text = "PDF report generated (binary content not displayable here)."

        # Display in Streamlit markdown (for text-based fallback or summary)
        st.markdown(pdf_report_text)

        # Optionally, provide download button for the PDF file
        st.download_button(
            label="Download PDF Report",
            data=pdf_report_bytes,
            file_name=f"{interview_data.candidate_name}_Interview_Report.pdf",
            mime="application/pdf"
        )
        coaching_tips = coach_agent.execute(
            interview_data=interview_data,
            job_description=job_description,
            analysis_outputs=analysis_outputs
        )
        summary = summary_agent.execute(
            interview_data=interview_data,
            job_description=job_description,
            transcript_analysis=analysis_outputs["transcript_analysis"],
            skills_analysis=analysis_outputs["skills_analysis"],
            bias_analysis=analysis_outputs["bias_analysis"],
            feedback_analysis=feedback,
            coaching_analysis=coaching_tips
        )

    # Generate reports using your utils/report_generator.py
    report_gen = ReportGenerator()
    star_report = report_gen.generate_star_report(feedback)
    detailed_report = report_gen.generate_detailed_report(feedback, coaching_tips)
    summary_report = report_gen.generate_summary_report(summary)

    # Display reports
    tab1, tab2, tab3 = st.tabs(["⭐ STAR Report", "📋 Detailed Report", "📝 Summary"])
    with tab1:
        st.markdown(star_report)
    with tab2:
        st.markdown(detailed_report)
    with tab3:
        st.markdown(summary_report)

else:
    st.info("Please upload a transcript and click 'Analyze Interview'.")