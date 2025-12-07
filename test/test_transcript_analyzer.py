import sys
import os

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.data_models import InterviewData, JobDescription
from agents.transcript_analyzer import TranscriptAnalyzerAgent
from services.mistral_client import MistralClient  # ✅ Corrected

# Instantiate your LLM wrapper
mistral_client = MistralClient()

# Create the agent
analyzer = TranscriptAnalyzerAgent(mistral_client)

# Mock interview transcript and job description
interview_data = InterviewData(
    candidate_name="John Doe",
    interview_date="2025-08-08",
    interviewer_name="Jane Smith",
    interview_type="Technical Round",
    transcript="""
    Interviewer: Tell me about a challenging project you worked on.
    Candidate: I worked on migrating a monolithic system to microservices, which involved...

    Interviewer: How do you handle tight deadlines?
    Candidate: I prioritize tasks and break down work into manageable sprints...
    """
)

job_description = JobDescription(
    title="Software Engineer",
    company="TechCorp",
    description="We are seeking a backend engineer to build scalable services.",
    key_skills=[
        "Develop scalable backend services",
        "Work in agile teams",
        "Python",
        "Microservices",
        "Cloud"
    ],
    experience_level="Mid-Senior",
    department="Engineering"
)


# Run the transcript analysis
analysis = analyzer.execute(interview_data, job_description)
key_moments = analyzer.extract_key_moments(interview_data)

# Print outputs
print("=== ANALYSIS ===")
print(analysis)
print("\n=== KEY MOMENTS ===")
print(key_moments)
