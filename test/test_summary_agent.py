import sys
import os
from pprint import pprint

# Allow imports from project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.summary_agent import SummaryAgent
from services.mistral_client import MistralClient
from models.data_models import InterviewData, JobDescription

# Initialize LLM client and agent
llm_client = MistralClient()
summary_agent = SummaryAgent(llm_client)

# Sample interview data
interview_data = InterviewData(
    candidate_name="Jane Doe",
    interviewer_name="John Smith",
    interview_date="2025-08-01",
    interview_type="Technical",
    transcript="Interviewer: Tell me about your experience with microservices..."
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

# Mock outputs from other agents
mock_analysis_outputs = {
    "transcript_analysis": {
        "communication_score": 8,
        "technical_depth": 9,
        "overall_impression": "Candidate clearly explained complex topics and demonstrated technical confidence."
    },
    "skills_analysis": {
        "overall_match_percentage": 80,
        "additional_skills": ["Cloud Deployment", "System Design"],
        "skill_gaps": ["CI/CD Automation"]
    },
    "bias_analysis": {
        "bias_detected": False,
        "overall_bias_score": 2,
        "compliance_issues": []
    },
    "feedback_analysis": {
        "overall_assessment": {
            "overall_score": 8,
            "recommendation": "hire"
        }
    },
    "coaching_analysis": {
        "overall_interview_score": 7
    }
}

# Run SummaryAgent
summary = summary_agent.execute(
    interview_data=interview_data,
    job_description=job_description,
    transcript_analysis=mock_analysis_outputs["transcript_analysis"],
    skills_analysis=mock_analysis_outputs["skills_analysis"],
    bias_analysis=mock_analysis_outputs["bias_analysis"],
    feedback_analysis=mock_analysis_outputs["feedback_analysis"],
    coaching_analysis=mock_analysis_outputs["coaching_analysis"]
)

# Output the summary
print("=== SUMMARY REPORT ===")
pprint(summary)

# Optionally, generate executive report
print("\n=== EXECUTIVE REPORT ===")
exec_report = summary_agent.generate_executive_report(summary)
print(exec_report)
