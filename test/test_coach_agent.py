import sys
import os
from pprint import pprint

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import InterviewData, JobDescription
from agents.coach_agent import CoachAgent
from services.mistral_client import MistralClient

# Initialize Mistral client
llm_client = MistralClient()

# Instantiate CoachAgent
coach_agent = CoachAgent(llm_client)

# Sample interview data
interview_data = InterviewData(
    candidate_name="Jane Smith",
    interviewer_name="John Doe",
    interview_date="2025-08-01",
    interview_type="Technical",
    transcript="""
    Interviewer: Can you tell me about a challenging project?
    Candidate: I migrated a legacy system to microservices architecture...
    
    Interviewer: Why should we hire you?
    Candidate: I believe my background in cloud and backend systems...
    """
)

# Sample job description

job_description = JobDescription(
    title="Software Engineer",
    company="TechCorp",
    description="We are looking for a Software Engineer with strong microservices experience.",
    key_skills=["Microservices", "Agile", "Communication", "Cloud"],
    experience_level="Mid-Senior",
    department="Engineering"
)

# Mocked outputs from other agents
analysis_outputs = {
    "transcript_analysis": {
        "communication_score": 7,
        "technical_depth": 8,
        "overall_impression": "Candidate gave technically sound responses but interviewer missed asking follow-up questions."
    },
    "skills_mapping": {
        "matched_skills": ["Python", "Microservices"],
        "missing_skills": ["Cloud"]
    },
    "bias_report": {
        "bias_flags": ["Repeated interruption", "No questions on collaboration"],
        "bias_summary": "The interviewer interrupted the candidate multiple times and skipped collaboration topics."
    },
    "star_feedback": {
        "strengths": ["Clear explanation of microservices migration"],
        "weaknesses": ["Lacked elaboration on teamwork"],
        "feedback_summary": "Candidate showed strong technical knowledge but more team-oriented questions were needed."
    }
}

# Run the coaching recommendation
coaching_recommendation = coach_agent.execute(
    interview_data=interview_data,
    job_description=job_description,
    analysis_outputs=analysis_outputs
)

# Print the recommendation
print("=== COACHING RECOMMENDATION ===")
pprint(coaching_recommendation)
