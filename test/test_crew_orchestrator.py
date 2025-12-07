import sys
import os

# Allow imports from project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.data_models import InterviewData, JobDescription
from services.crew_orchestrator import InterviewAnalysisCrew
from services.mistral_client import MistralClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Dummy input data
interview_data = InterviewData(
    transcript="""
    Interviewer: Can you tell me about a challenging project you've worked on?
    Candidate: Yes, I worked on migrating our legacy system to a modern microservices architecture...
    """,
    candidate_name="Alice Smith",
    interview_date="2025-08-01",
    interviewer_name="Bob Johnson",
    interview_type="Technical",
    duration_minutes=45,
    recording_quality="Good",
    additional_notes="Candidate was confident and structured in answers."
)

job_description = JobDescription(
    title="Senior Software Engineer",
    company="TechNova",
    description="Responsible for building scalable backend systems using Python and cloud services.",
    key_skills=["Python", "Microservices", "AWS", "Docker", "CI/CD"],
    experience_level="Senior",
    department="Engineering",
    location="Remote",
    salary_range="$120k-$150k",
    benefits=["Health insurance", "401k", "Remote work"],
    reporting_structure="Reports to Engineering Manager"
)

from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")
crew = InterviewAnalysisCrew(api_key)

# 🚀 Run analysis
try:
    result = crew.analyze_interview(interview_data, job_description)
    print("✅ Analysis Completed")
    print("Overall Score:", result.overall_score)
    print("Skills Match %:", result.skills_match_percentage)
    print("Communication Score:", result.communication_score)
    print("Strengths:", result.strengths)
    print("Weaknesses:", result.weaknesses)
    print("Bias Flags:", result.bias_flags)
    print("STAR Feedback:", result.star_feedback)
    print("Feedback Draft:", result.candidate_feedback_draft)
except Exception as e:
    print("❌ Analysis Failed:", e)

# 📝 Optional: print task status or report
print("\nTask Status Summary:")
print(crew.get_task_status())

print("\nWorkflow Report:")
print(crew.generate_workflow_report())
