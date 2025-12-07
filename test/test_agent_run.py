import sys
import os

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.mistral_client import MistralClient
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription
from datetime import date

# Dummy agent for testing BaseAgent
class DummyFeedbackAgent(BaseAgent):
    def _get_system_prompt(self) -> str:
        return "You are a helpful assistant for summarizing interviews."

    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs):
        user_prompt = self._create_user_prompt(interview_data, job_description)
        response = self._generate_response(user_prompt)
        return {"raw_response": response}

# Sample test data
interview_data = InterviewData(
    transcript="The candidate demonstrated deep understanding of backend systems, microservices, and container orchestration.",
    candidate_name="John Doe",
    interviewer_name="Jane Smith",
    interview_date=date.today(),
    interview_type="Technical"
)

job_description = JobDescription(
    title="Backend Developer",
    company="TechCorp",
    department="Engineering",
    experience_level="Mid-Senior",
    key_skills=["Python", "Docker", "Kubernetes"],
    description="Looking for an experienced backend developer with knowledge in building scalable APIs and containerized systems."
)

# Run test
if __name__ == "__main__":
    mistral_client = MistralClient()
    agent = DummyFeedbackAgent(mistral_client, agent_name="DummyFeedbackAgent")
    
    try:
        result = agent.execute(interview_data, job_description)
        print("\n✅ Agent executed successfully:\n")
        print(result["raw_response"])
    except Exception as e:
        print("\n❌ Test failed with error:\n")
        print(e)
