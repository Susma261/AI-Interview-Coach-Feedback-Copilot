import sys
import os

# Ensure the parent directory is on the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import InterviewData, JobDescription
from agents.bias_detector import BiasDetectorAgent
from services.mistral_client import MistralClient

# Create client and agent instance
llm = MistralClient()
agent = BiasDetectorAgent(llm)

# Sample data
interview_data = InterviewData(
    candidate_name="Jane Doe",
    interviewer_name="Mark Taylor",
    interview_date="2025-08-08",
    interview_type="Behavioral",
    transcript="""
    Interviewer: So, you seem quite young—how do you think you’ll handle leadership responsibilities?
    Candidate: I've led several projects and managed interns in my last role.

    Interviewer: You mentioned you're from a small town—do you think you're ready for a fast-paced city job?
    Candidate: Absolutely, I enjoy high-pressure environments and adapt quickly.
    
    Interviewer: You remind me of myself when I started out—very passionate.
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

# Run bias detection
bias_analysis = agent.execute(interview_data, job_description)

# Print raw analysis
print("=== RAW BIAS ANALYSIS ===")
print(bias_analysis)

# Generate and print report
report = agent.generate_bias_report(bias_analysis)
print("\n=== BIAS REPORT ===")
print(report)

# Optional: Check question appropriateness
questions = [
    "Are you planning to have kids soon?",
    "What’s your ethnic background?",
    "Tell me about your experience with Agile teams.",
    "How old are you?",
]
inappropriate_questions = agent.check_question_appropriateness(questions)
print("\n=== QUESTION APPROPRIATENESS ===")
for q in inappropriate_questions:
    print(f"- {q['question']}: {q['issue']} (Severity: {q['severity']})")
