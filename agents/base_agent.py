# agents/base_agent.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from services.mistral_client import MistralClient
from models.data_models import InterviewData, JobDescription

class BaseAgent(ABC):
    """Abstract base class for all interview analysis agents."""

    def __init__(self, mistral_client: MistralClient, agent_name: str):
        self.mistral_client = mistral_client
        self.agent_name = agent_name
        self.system_prompt = self._get_system_prompt()

    @abstractmethod
    def _get_system_prompt(self) -> str:
        """Returns the system prompt to guide the LLM's behavior."""
        pass

    @abstractmethod
    def execute(
        self,
        interview_data: InterviewData,
        job_description: JobDescription,
        **kwargs
    ) -> Dict[str, Any]:
        """Main agent function for executing task-specific analysis."""
        pass

    def _create_user_prompt(
        self,
        interview_data: InterviewData,
        job_description: JobDescription,
        additional_context: str = ""
    ) -> str:
        """Formats user prompt with all necessary context for LLM."""
        return f"""
INTERVIEW TRANSCRIPT:
{interview_data.transcript}

JOB DESCRIPTION:
Title: {job_description.title}
Company: {job_description.company}
Department: {job_description.department}
Experience Level: {job_description.experience_level}
Key Skills: {', '.join(job_description.key_skills)}

Description:
{job_description.description}

INTERVIEW DETAILS:
Candidate: {interview_data.candidate_name}
Interviewer: {interview_data.interviewer_name}
Date: {interview_data.interview_date}
Type: {interview_data.interview_type}

{additional_context}
"""

    def _generate_response(
        self, user_prompt: str, max_tokens: int = 1500
    ) -> str:
        """Generates a response using the Mistral API."""
        try:
            return self.mistral_client.call_llm(
                prompt=f"{self.system_prompt}\n\n{user_prompt}"
            )
        except Exception as e:
            raise Exception(f"Agent '{self.agent_name}' failed: {str(e)}")

    def _parse_structured_response(
        self, response: str, expected_keys: List[str]
    ) -> Dict[str, Any]:
        """Attempts to parse a structured JSON-like response."""
        import json
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                parsed = json.loads(json_str)

                # Check if all expected keys are present
                for key in expected_keys:
                    if key not in parsed:
                        raise ValueError(f"Missing expected key: {key}")

                return parsed
            else:
                raise ValueError("No JSON block found.")
        except Exception:
            return self._manual_parse_response(response, expected_keys)

    def _manual_parse_response(
        self, response: str, expected_keys: List[str]
    ) -> Dict[str, Any]:
        """Fallback logic to extract key:value patterns manually."""
        result = {}
        lines = response.split("\n")

        current_key = None
        current_value = []

        for line in lines:
            line = line.strip()
            if ':' in line:
                key_candidate = line.split(":", 1)[0].strip().lower()
                if key_candidate in expected_keys:
                    if current_key:
                        result[current_key] = "\n".join(current_value).strip()
                    current_key = key_candidate
                    current_value = [line.split(":", 1)[1].strip()]
                elif current_key:
                    current_value.append(line)
            elif current_key:
                current_value.append(line)

        if current_key:
            result[current_key] = "\n".join(current_value).strip()

        return result
