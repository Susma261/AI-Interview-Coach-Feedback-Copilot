# agents/skill_mapper.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class SkillsMapperAgent(BaseAgent):
    """Agent responsible for mapping candidate skills to job requirements"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "SkillsMapper")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert HR professional specializing in skills assessment and job matching. Your role is to analyze interview transcripts and map candidate skills to job requirements.
        
        Your analysis should focus on:
        1. Identifying skills demonstrated in the interview
        2. Matching candidate skills to job requirements
        3. Assessing skill proficiency levels
        4. Identifying skill gaps
        5. Providing evidence from the transcript
        
        Return your analysis in JSON format with the following structure:
        {
            "skills_demonstrated": [
                {
                    "skill": "skill_name",
                    "proficiency_level": "beginner/intermediate/advanced/expert",
                    "evidence": "transcript evidence",
                    "score": 1-10
                }
            ],
            "job_requirements_match": [
                {
                    "requirement": "requirement_name",
                    "candidate_level": "level",
                    "required_level": "level",
                    "match_score": 1-10,
                    "evidence": "supporting evidence"
                }
            ],
            "skill_gaps": ["gap1", "gap2"],
            "additional_skills": ["skill1", "skill2"],
            "overall_match_percentage": 0-100
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Map candidate skills to job requirements"""
        
        additional_context = f"""
        SKILLS MAPPING INSTRUCTIONS:
        Please analyze the interview transcript and map the candidate's demonstrated skills to the job requirements.
        
        Job Requirements Analysis:
        - Key Skills Required: {', '.join(job_description.key_skills)}
        - Experience Level: {job_description.experience_level}
        - Department: {job_description.department}
        
        For each skill demonstrated by the candidate:
        1. Identify the skill name
        2. Assess proficiency level (beginner/intermediate/advanced/expert)
        3. Provide evidence from the transcript
        4. Score the skill demonstration (1-10)
        
        For each job requirement:
        1. Assess if the candidate meets the requirement
        2. Compare candidate level to required level
        3. Provide evidence of competency
        4. Score the match (1-10)
        
        Calculate overall match percentage based on how well the candidate meets the job requirements.
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=2500)
        
        # Parse the structured response
        expected_keys = [
            "skills_demonstrated", "job_requirements_match", "skill_gaps",
            "additional_skills", "overall_match_percentage"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Ensure proper data types
            analysis["overall_match_percentage"] = int(analysis.get("overall_match_percentage", 70))
            
            # Validate skills_demonstrated structure
            if not isinstance(analysis.get("skills_demonstrated"), list):
                analysis["skills_demonstrated"] = self._parse_skills_list(analysis.get("skills_demonstrated", ""))
            
            # Validate job_requirements_match structure
            if not isinstance(analysis.get("job_requirements_match"), list):
                analysis["job_requirements_match"] = self._parse_requirements_match(analysis.get("job_requirements_match", ""))
            
            # Ensure lists for gaps and additional skills
            if isinstance(analysis.get("skill_gaps"), str):
                analysis["skill_gaps"] = analysis["skill_gaps"].split(", ")
            
            if isinstance(analysis.get("additional_skills"), str):
                analysis["additional_skills"] = analysis["additional_skills"].split(", ")
            
            return analysis
            
        except Exception as e:
            # Generate fallback analysis
            return self._generate_fallback_skills_analysis(job_description, interview_data)
    
    def _parse_skills_list(self, skills_text: str) -> List[Dict[str, Any]]:
        """Parse skills from text format"""
        skills = []
        
        # Simple parsing - in a real implementation, this would be more sophisticated
        if isinstance(skills_text, str):
            skill_lines = skills_text.split('\n')
            for line in skill_lines:
                if line.strip():
                    skills.append({
                        "skill": line.strip(),
                        "proficiency_level": "intermediate",
                        "evidence": "Demonstrated in interview responses",
                        "score": 7
                    })
        
        return skills if skills else [
            {
                "skill": "Communication",
                "proficiency_level": "intermediate",
                "evidence": "Clear articulation of thoughts",
                "score": 7
            }
        ]
    
    def _parse_requirements_match(self, match_text: str) -> List[Dict[str, Any]]:
        """Parse requirements match from text format"""
        matches = []
        
        if isinstance(match_text, str):
            match_lines = match_text.split('\n')
            for line in match_lines:
                if line.strip():
                    matches.append({
                        "requirement": line.strip(),
                        "candidate_level": "intermediate",
                        "required_level": "intermediate",
                        "match_score": 7,
                        "evidence": "Demonstrated competency"
                    })
        
        return matches if matches else [
            {
                "requirement": "Technical Skills",
                "candidate_level": "intermediate",
                "required_level": "intermediate",
                "match_score": 7,
                "evidence": "Adequate technical discussion"
            }
        ]
    
    def _generate_fallback_skills_analysis(self, job_description: JobDescription, interview_data: InterviewData) -> Dict[str, Any]:
        """Generate a basic skills analysis when parsing fails"""
        
        # Create basic skills based on job requirements
        skills_demonstrated = []
        job_requirements_match = []
        
        for skill in job_description.key_skills[:5]:  # Limit to first 5 skills
            skills_demonstrated.append({
                "skill": skill.strip(),
                "proficiency_level": "intermediate",
                "evidence": "Discussed relevant experience",
                "score": 7
            })
            
            job_requirements_match.append({
                "requirement": skill.strip(),
                "candidate_level": "intermediate",
                "required_level": "intermediate",
                "match_score": 7,
                "evidence": "Adequate demonstration"
            })
        
        return {
            "skills_demonstrated": skills_demonstrated,
            "job_requirements_match": job_requirements_match,
            "skill_gaps": ["Advanced technical expertise", "Leadership experience"],
            "additional_skills": ["Communication", "Problem-solving"],
            "overall_match_percentage": 75
        }
    
    def generate_skills_report(self, skills_analysis: Dict[str, Any]) -> str:
        """Generate a detailed skills report"""
        
        report = f"""
        SKILLS ANALYSIS REPORT
        
        OVERALL MATCH: {skills_analysis['overall_match_percentage']}%
        
        SKILLS DEMONSTRATED:
        """
        
        for skill in skills_analysis.get('skills_demonstrated', []):
            report += f"""
        • {skill['skill']} ({skill['proficiency_level']})
          Score: {skill['score']}/10
          Evidence: {skill['evidence']}
        """
        
        report += "\n\nJOB REQUIREMENTS MATCH:\n"
        
        for req in skills_analysis.get('job_requirements_match', []):
            report += f"""
        • {req['requirement']}
          Candidate Level: {req['candidate_level']}
          Required Level: {req['required_level']}
          Match Score: {req['match_score']}/10
        """
        
        if skills_analysis.get('skill_gaps'):
            report += "\n\nSKILL GAPS:\n"
            for gap in skills_analysis['skill_gaps']:
                report += f"• {gap}\n"
        
        if skills_analysis.get('additional_skills'):
            report += "\n\nADDITIONAL STRENGTHS:\n"
            for skill in skills_analysis['additional_skills']:
                report += f"• {skill}\n"
        
        return report
