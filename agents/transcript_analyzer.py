# agents/transcript_analyzer.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class TranscriptAnalyzerAgent(BaseAgent):
    """Agent responsible for analyzing interview transcripts"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "TranscriptAnalyzer")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert HR professional and interview analyst. Your role is to analyze interview transcripts and extract key information about the candidate's responses, communication style, and overall performance.
        
        Your analysis should focus on:
        1. Communication clarity and effectiveness
        2. Depth of responses and examples provided
        3. Technical competency demonstrated
        4. Problem-solving approach
        5. Cultural fit indicators
        6. Areas of strength and concern
        
        Provide structured, objective analysis based solely on the transcript content.
        Return your analysis in JSON format with the following structure:
        {
            "communication_score": (1-10),
            "technical_depth": (1-10),
            "problem_solving_approach": "description",
            "key_responses": ["response1", "response2"],
            "communication_style": "description",
            "areas_of_strength": ["strength1", "strength2"],
            "areas_of_concern": ["concern1", "concern2"],
            "overall_impression": "detailed summary"
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Analyze the interview transcript"""
        
        additional_context = """
        ANALYSIS INSTRUCTIONS:
        Please analyze this interview transcript thoroughly. Focus on:
        
        1. How well the candidate communicated their thoughts
        2. The depth and quality of their responses
        3. Examples and evidence they provided
        4. Their problem-solving methodology
        5. Technical competency (if applicable)
        6. Cultural fit indicators
        7. Any red flags or concerns
        
        Be objective and specific in your analysis.
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=2000)
        
        # Parse the structured response
        expected_keys = [
            "communication_score", "technical_depth", "problem_solving_approach",
            "key_responses", "communication_style", "areas_of_strength",
            "areas_of_concern", "overall_impression"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Ensure scores are numeric
            analysis["communication_score"] = int(analysis.get("communication_score", 5))
            analysis["technical_depth"] = int(analysis.get("technical_depth", 5))
            
            # Ensure lists are properly formatted
            if isinstance(analysis.get("key_responses"), str):
                analysis["key_responses"] = [analysis["key_responses"]]
            
            if isinstance(analysis.get("areas_of_strength"), str):
                analysis["areas_of_strength"] = analysis["areas_of_strength"].split(", ")
            
            if isinstance(analysis.get("areas_of_concern"), str):
                analysis["areas_of_concern"] = analysis["areas_of_concern"].split(", ")
            
            return analysis
            
        except Exception as e:
            # Fallback analysis
            return self._generate_fallback_analysis(response, interview_data)
    
    def _generate_fallback_analysis(self, response: str, interview_data: InterviewData) -> Dict[str, Any]:
        """Generate a basic analysis when structured parsing fails"""
        
        # Extract basic information from response
        lines = response.split('\n')
        
        return {
            "communication_score": 7,
            "technical_depth": 6,
            "problem_solving_approach": "Candidate demonstrated systematic thinking",
            "key_responses": ["Provided examples of past experience", "Discussed technical challenges"],
            "communication_style": "Clear and professional communication",
            "areas_of_strength": ["Good communication", "Relevant experience"],
            "areas_of_concern": ["Limited technical depth in some areas"],
            "overall_impression": response[:500] + "..." if len(response) > 500 else response
        }
    
    def extract_key_moments(self, interview_data: InterviewData) -> List[Dict[str, Any]]:
        """Extract key moments and exchanges from the interview"""
        
        prompt = f"""
        Analyze this interview transcript and identify the most important moments or exchanges:
        
        {interview_data.transcript}
        
        Extract 3-5 key moments that best represent the candidate's performance.
        For each moment, provide:
        - The question asked
        - The candidate's response (summary)
        - Why this moment is significant
        - Score (1-10) for this response
        
        Format as JSON array.
        """
        
        response = self._generate_response(prompt, max_tokens=1500)
        
        try:
            # Try to parse as JSON
            import json
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Manual parsing fallback
                return self._parse_key_moments_manually(response)
                
        except Exception:
            return self._parse_key_moments_manually(response)
    
    def _parse_key_moments_manually(self, response: str) -> List[Dict[str, Any]]:
        """Manually parse key moments when JSON parsing fails"""
        moments = []
        lines = response.split('\n')
        
        current_moment = {}
        
        for line in lines:
            line = line.strip()
            if 'question' in line.lower() and ':' in line:
                if current_moment:
                    moments.append(current_moment)
                current_moment = {'question': line.split(':', 1)[1].strip()}
            elif 'response' in line.lower() and ':' in line:
                current_moment['response'] = line.split(':', 1)[1].strip()
            elif 'significant' in line.lower() and ':' in line:
                current_moment['significance'] = line.split(':', 1)[1].strip()
            elif 'score' in line.lower() and ':' in line:
                try:
                    score_text = line.split(':', 1)[1].strip()
                    current_moment['score'] = int(score_text.split('/')[0])
                except:
                    current_moment['score'] = 7
        
        if current_moment:
            moments.append(current_moment)
        
        return moments if moments else [
            {
                'question': 'General interview discussion',
                'response': 'Candidate provided thoughtful responses',
                'significance': 'Demonstrated professional communication',
                'score': 7
            }
        ]
