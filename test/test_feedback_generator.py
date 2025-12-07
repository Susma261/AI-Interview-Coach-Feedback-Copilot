# test/test_feedback_generator.py
import sys
import os

# Ensure the parent directory is on the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.feedback_generator import FeedbackGeneratorAgent
from agents.base_agent import InterviewData, JobDescription
from services.mistral_client import MistralClient



# Sample Input
interview_data = InterviewData(
    candidate_name="Jane Doe",
    interview_date="2025-08-07",
    interviewer_name="John Smith",
    interview_type="Technical",
    transcript="""
        Interviewer: Tell me about a challenging project you worked on.
        Candidate: I migrated a large monolithic application to microservices, which reduced deployment time by 60%.

        Interviewer: How do you handle tight deadlines?
        Candidate: I prioritize tasks using agile methodologies, communicate clearly with stakeholders, and focus on high-impact work first.
    """
)


job_description = JobDescription(
    title="Software Engineer",
    company="TechCorp",
    description="We are looking for a Software Engineer with strong microservices experience.",
    key_skills=["Microservices", "Agile", "Communication", "Cloud"],
    experience_level="Mid-Senior",
    department="Engineering"
)


# Prior agent outputs (mocked for test)
transcript_analysis = {
    "communication_score": 8,
    "technical_depth": 9,
    "problem_solving_approach": "Structured and proactive under pressure.",
    "key_responses": [
        "Migrated monolithic system to microservices",
        "Used agile methods to manage deadlines"
    ],
    "communication_style": "Clear and concise",
    "areas_of_strength": ["Microservices migration", "Time management"],
    "areas_of_concern": ["Could elaborate more on collaboration experience"],
    "overall_impression": "Strong technical knowledge with structured thinking."
}

skills_analysis = {
    "matched_skills": ["Microservices", "Agile", "Communication"],
    "missing_skills": ["Cloud architecture", "Team collaboration"],
    "skills_score": 7
}

bias_analysis = {
    "bias_flags": [],
    "notes": "No apparent bias detected."
}

# Initialize and test FeedbackGeneratorAgent
llm = MistralClient()
agent = FeedbackGeneratorAgent(llm)
output = agent.execute(
    interview_data=interview_data,
    job_description=job_description,
    transcript_analysis=transcript_analysis,
    skills_analysis=skills_analysis,
    bias_analysis=bias_analysis
)

# Display output
print("=== STAR Feedback ===")
for fb in output.get("star_feedback", []):
    print(f"\n→ {fb['situation']} | {fb['task']} | {fb['action']} | {fb['result']}")
    print(f"Score: {fb['score']} | Category: {fb['category']}")

print("\n=== Overall Assessment ===")
print(output.get("overall_assessment", {}))

print("\n=== Candidate Email ===")
print(output.get("candidate_email", {}))

print("\n=== Internal Notes ===")
print(output.get("internal_notes", ""))

print("\n=== Scorecard ===")
print(output.get("scorecard", {}))
