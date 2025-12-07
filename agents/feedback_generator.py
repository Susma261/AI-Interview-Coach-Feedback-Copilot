# agents/feedback_generator.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class FeedbackGeneratorAgent(BaseAgent):
    """Agent responsible for generating structured feedback in STAR format"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "FeedbackGenerator")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert HR professional specializing in generating structured interview feedback. Your role is to create comprehensive feedback using the STAR format (Situation, Task, Action, Result) and generate professional communication for candidates.
        
        Your feedback should include:
        1. STAR-formatted feedback for key interview moments
        2. Overall performance assessment
        3. Specific strengths and areas for improvement
        4. Professional candidate feedback email
        5. Scoring and recommendations
        
        Return your analysis in JSON format with the following structure:
        {
            "star_feedback": [
                {
                    "situation": "context description",
                    "task": "what was required",
                    "action": "what the candidate did",
                    "result": "outcome and assessment",
                    "score": 1-10,
                    "category": "technical/behavioral/communication"
                }
            ],
            "overall_assessment": {
                "strengths": ["strength1", "strength2"],
                "areas_for_improvement": ["area1", "area2"],
                "overall_score": 1-10,
                "recommendation": "hire/reject/second_interview"
            },
            "candidate_feedback_email": "professional email content",
            "internal_notes": "confidential notes for hiring team"
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Generate structured feedback for the interview"""
        
        # Get analysis from previous agents if available
        transcript_analysis = kwargs.get('transcript_analysis', {})
        skills_analysis = kwargs.get('skills_analysis', {})
        bias_analysis = kwargs.get('bias_analysis', {})
        
        additional_context = f"""
        FEEDBACK GENERATION INSTRUCTIONS:
        Please generate comprehensive feedback for this interview using the STAR format.
        
        Previous Analysis Context:
        - Communication Score: {transcript_analysis.get('communication_score', 'N/A')}
        - Technical Depth: {transcript_analysis.get('technical_depth', 'N/A')}
        - Skills Match: {skills_analysis.get('overall_match_percentage', 'N/A')}%
        - Bias Detected: {bias_analysis.get('bias_detected', False)}
        
        Create 3-5 STAR-formatted feedback entries for the most significant moments in the interview.
        
        For each STAR entry:
        - Situation: Describe the context/question
        - Task: What was expected from the candidate
        - Action: What the candidate actually did/said
        - Result: Outcome and your assessment
        - Score: 1-10 rating
        - Category: technical/behavioral/communication
        
        Generate a professional email suitable for sending to the candidate.
        Include overall assessment with hire/reject/second interview recommendation.
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=3000)
        
        # Parse the structured response
        expected_keys = [
            "star_feedback", "overall_assessment", "candidate_feedback_email", "internal_notes"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Validate and structure the star_feedback
            if not isinstance(analysis.get("star_feedback"), list):
                analysis["star_feedback"] = self._parse_star_feedback(analysis.get("star_feedback", ""))
            
            # Validate overall_assessment structure
            if not isinstance(analysis.get("overall_assessment"), dict):
                analysis["overall_assessment"] = self._parse_overall_assessment(analysis.get("overall_assessment", ""))
            
            # Ensure email content exists
            if not analysis.get("candidate_feedback_email"):
                analysis["candidate_feedback_email"] = self._generate_fallback_email(interview_data, job_description)
            
            return analysis
            
        except Exception as e:
            # Generate fallback feedback
            return self._generate_fallback_feedback(interview_data, job_description, transcript_analysis, skills_analysis)
    
    def _parse_star_feedback(self, star_text: str) -> List[Dict[str, Any]]:
        """Parse STAR feedback from text format"""
        feedback_entries = []
        
        if isinstance(star_text, str):
            # Simple parsing for STAR format
            entries = star_text.split('\n\n')
            
            for entry in entries:
                if entry.strip():
                    star_entry = {
                        "situation": "Interview question response",
                        "task": "Demonstrate competency",
                        "action": "Provided thoughtful response",
                        "result": "Adequate demonstration",
                        "score": 7,
                        "category": "behavioral"
                    }
                    
                    lines = entry.split('\n')
                    for line in lines:
                        line = line.strip()
                        if 'situation:' in line.lower():
                            star_entry['situation'] = line.split(':', 1)[1].strip()
                        elif 'task:' in line.lower():
                            star_entry['task'] = line.split(':', 1)[1].strip()
                        elif 'action:' in line.lower():
                            star_entry['action'] = line.split(':', 1)[1].strip()
                        elif 'result:' in line.lower():
                            star_entry['result'] = line.split(':', 1)[1].strip()
                        elif 'score:' in line.lower():
                            try:
                                star_entry['score'] = int(line.split(':', 1)[1].strip().split('/')[0])
                            except:
                                star_entry['score'] = 7
                        elif 'category:' in line.lower():
                            star_entry['category'] = line.split(':', 1)[1].strip()
                    
                    feedback_entries.append(star_entry)
        
        # Ensure we have at least some feedback
        if not feedback_entries:
            feedback_entries = [
                {
                    "situation": "Technical discussion about candidate's experience",
                    "task": "Demonstrate technical competency and problem-solving skills",
                    "action": "Candidate provided examples and explained their approach",
                    "result": "Showed adequate technical understanding with room for growth",
                    "score": 7,
                    "category": "technical"
                },
                {
                    "situation": "Behavioral questions about teamwork and collaboration",
                    "task": "Demonstrate soft skills and cultural fit",
                    "action": "Candidate shared relevant examples and experiences",
                    "result": "Displayed good communication and professional attitude",
                    "score": 8,
                    "category": "behavioral"
                }
            ]
        
        return feedback_entries
    
    def _parse_overall_assessment(self, assessment_text: str) -> Dict[str, Any]:
        """Parse overall assessment from text format"""
        assessment = {
            "strengths": ["Good communication skills", "Relevant experience"],
            "areas_for_improvement": ["Technical depth", "Specific examples"],
            "overall_score": 7,
            "recommendation": "second_interview"
        }
        
        if isinstance(assessment_text, str):
            lines = assessment_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if 'strengths:' in line.lower():
                    strengths_text = line.split(':', 1)[1].strip()
                    assessment['strengths'] = strengths_text.split(', ')
                elif 'areas_for_improvement:' in line.lower() or 'improvement:' in line.lower():
                    improvement_text = line.split(':', 1)[1].strip()
                    assessment['areas_for_improvement'] = improvement_text.split(', ')
                elif 'overall_score:' in line.lower():
                    try:
                        assessment['overall_score'] = int(line.split(':', 1)[1].strip().split('/')[0])
                    except:
                        assessment['overall_score'] = 7
                elif 'recommendation:' in line.lower():
                    rec_text = line.split(':', 1)[1].strip().lower()
                    if 'hire' in rec_text and 'reject' not in rec_text:
                        assessment['recommendation'] = 'hire'
                    elif 'reject' in rec_text:
                        assessment['recommendation'] = 'reject'
                    else:
                        assessment['recommendation'] = 'second_interview'
        
        return assessment
    
    def _generate_fallback_email(self, interview_data: InterviewData, job_description: JobDescription) -> str:
        """Generate a fallback email when parsing fails"""
        
        return f"""
        Subject: Thank you for your interview - {job_description.title} position
        
        Dear {interview_data.candidate_name},
        
        Thank you for taking the time to interview for the {job_description.title} position at {job_description.company}. We enjoyed learning more about your background and experience.
        
        Your responses demonstrated good communication skills and relevant experience. We were particularly impressed with your professional approach and enthusiasm for the role.
        
        We are currently reviewing all candidates and will be in touch with next steps within the next week.
        
        Thank you again for your interest in joining our team.
        
        Best regards,
        {interview_data.interviewer_name}
        {job_description.company}
        """
    
    def _generate_fallback_feedback(self, interview_data: InterviewData, job_description: JobDescription, 
                                  transcript_analysis: Dict, skills_analysis: Dict) -> Dict[str, Any]:
        """Generate fallback feedback when parsing fails"""
        
        return {
            "star_feedback": [
                {
                    "situation": "Discussion of candidate's relevant experience",
                    "task": "Demonstrate alignment with job requirements",
                    "action": "Candidate provided examples and explained their background",
                    "result": "Showed adequate fit with room for growth",
                    "score": transcript_analysis.get('communication_score', 7),
                    "category": "behavioral"
                },
                {
                    "situation": "Technical questions about job-specific skills",
                    "task": "Demonstrate technical competency",
                    "action": "Candidate answered questions with varying depth",
                    "result": "Displayed foundational knowledge with some gaps",
                    "score": transcript_analysis.get('technical_depth', 6),
                    "category": "technical"
                }
            ],
            "overall_assessment": {
                "strengths": transcript_analysis.get('areas_of_strength', ['Good communication', 'Professional attitude']),
                "areas_for_improvement": transcript_analysis.get('areas_of_concern', ['Technical depth', 'Specific examples']),
                "overall_score": (transcript_analysis.get('communication_score', 7) + transcript_analysis.get('technical_depth', 6)) // 2,
                "recommendation": "second_interview"
            },
            "candidate_feedback_email": self._generate_fallback_email(interview_data, job_description),
            "internal_notes": f"Candidate showed {skills_analysis.get('overall_match_percentage', 75)}% match with job requirements. Consider for next round."
        }
    
    def generate_scorecard(self, feedback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a structured scorecard from feedback data"""
        
        star_feedback = feedback_data.get('star_feedback', [])
        overall_assessment = feedback_data.get('overall_assessment', {})
        
        # Calculate category scores
        category_scores = {}
        for entry in star_feedback:
            category = entry.get('category', 'general')
            score = entry.get('score', 7)
            
            if category not in category_scores:
                category_scores[category] = []
            category_scores[category].append(score)
        
        # Average scores by category
        for category in category_scores:
            category_scores[category] = sum(category_scores[category]) / len(category_scores[category])
        
        scorecard = {
            "overall_score": overall_assessment.get('overall_score', 7),
            "category_scores": category_scores,
            "strengths": overall_assessment.get('strengths', []),
            "areas_for_improvement": overall_assessment.get('areas_for_improvement', []),
            "recommendation": overall_assessment.get('recommendation', 'second_interview'),
            "detailed_feedback": star_feedback
        }
        
        return scorecard
