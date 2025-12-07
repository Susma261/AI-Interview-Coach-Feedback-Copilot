import sys
import os

# Ensure proper import paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import InterviewData, JobDescription
from agents.skill_mapper import SkillsMapperAgent
from services.mistral_client import MistralClient

# Instantiate client and agent
llm = MistralClient()
agent = SkillsMapperAgent(llm)

# Sample test data
interview_data = InterviewData(
    candidate_name="John Doe",
    interviewer_name="Jane Smith",
    interview_date="2025-08-08",
    interview_type="Technical",
    transcript="""
    Interviewer: What technologies have you used in your last project?
    Candidate: I worked on backend systems using Python and Flask, deployed on Kubernetes with Docker.
    
    Interviewer: Any experience with CI/CD or cloud infrastructure?
    Candidate: Yes, I used GitHub Actions for CI/CD and deployed using AWS ECS.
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
# Execute agent
skills_analysis = agent.execute(interview_data, job_description)

# Optional: Generate and print report
report = agent.generate_skills_report(skills_analysis)

# Print output
print("=== SKILLS ANALYSIS ===")
print(skills_analysis)

print("\n=== SKILLS REPORT ===")
print(report)
