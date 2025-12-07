# agents/coach_agent.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class CoachAgent(BaseAgent):
    """Agent responsible for providing interviewer coaching and recommendations"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "CoachAgent")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert interview coach and HR trainer. Your role is to analyze interview transcripts and provide coaching recommendations to help interviewers improve their techniques and ensure better candidate evaluations.
        
        Your coaching should focus on:
        1. Interview technique improvements
        2. Question quality and effectiveness
        3. Bias mitigation strategies
        4. Better candidate assessment methods
        5. Role-specific interview guidance
        6. Communication and engagement tips
        
        Return your analysis in JSON format with the following structure:
        {
            "coaching_recommendations": [
                {
                    "category": "technique/questions/assessment/communication",
                    "current_issue": "what the interviewer did",
                    "improvement": "what they should do instead",
                    "impact": "expected positive outcome",
                    "priority": "high/medium/low"
                }
            ],
            "question_analysis": {
                "effective_questions": ["question1", "question2"],
                "missed_opportunities": ["area1", "area2"],
                "suggested_questions": ["question1", "question2"]
            },
            "overall_interview_score": 1-10,
            "interviewer_strengths": ["strength1", "strength2"],
            "development_areas": ["area1", "area2"],
            "role_specific_guidance": "guidance for this specific role type"
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Generate coaching recommendations for the interviewer"""
        
        # Get analysis from previous agents if available
        transcript_analysis = kwargs.get('transcript_analysis', {})
        skills_analysis = kwargs.get('skills_analysis', {})
        bias_analysis = kwargs.get('bias_analysis', {})
        
        additional_context = f"""
        INTERVIEWER COACHING INSTRUCTIONS:
        Please analyze this interview from the interviewer's perspective and provide coaching recommendations.
        
        Context from Analysis:
        - Communication Score: {transcript_analysis.get('communication_score', 'N/A')}
        - Skills Match: {skills_analysis.get('overall_match_percentage', 'N/A')}%
        - Bias Detected: {bias_analysis.get('bias_detected', False)}
        - Role Type: {job_description.title}
        - Experience Level: {job_description.experience_level}
        
        Focus on:
        1. How well the interviewer conducted the interview
        2. Quality and effectiveness of questions asked
        3. Opportunities to gather better information
        4. Bias mitigation and fair evaluation
        5. Role-specific interview techniques
        6. Areas for interviewer improvement
        
        Provide specific, actionable coaching recommendations with clear priorities.
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=2500)
        
        # Parse the structured response
        expected_keys = [
            "coaching_recommendations", "question_analysis", "overall_interview_score",
            "interviewer_strengths", "development_areas", "role_specific_guidance"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Validate coaching_recommendations structure
            if not isinstance(analysis.get("coaching_recommendations"), list):
                analysis["coaching_recommendations"] = self._parse_coaching_recommendations(analysis.get("coaching_recommendations", ""))
            
            # Validate question_analysis structure
            if not isinstance(analysis.get("question_analysis"), dict):
                analysis["question_analysis"] = self._parse_question_analysis(analysis.get("question_analysis", ""))
            
            # Ensure proper data types
            analysis["overall_interview_score"] = int(analysis.get("overall_interview_score", 7))
            
            # Ensure lists for strengths and development areas
            if isinstance(analysis.get("interviewer_strengths"), str):
                analysis["interviewer_strengths"] = analysis["interviewer_strengths"].split(", ")
            
            if isinstance(analysis.get("development_areas"), str):
                analysis["development_areas"] = analysis["development_areas"].split(", ")
            
            return analysis
            
        except Exception as e:
            # Generate fallback coaching analysis
            return self._generate_fallback_coaching(interview_data, job_description, bias_analysis)
    
    def _parse_coaching_recommendations(self, recommendations_text: str) -> List[Dict[str, Any]]:
        """Parse coaching recommendations from text format"""
        recommendations = []
        
        if isinstance(recommendations_text, str):
            # Simple parsing for coaching recommendations
            sections = recommendations_text.split('\n\n')
            
            for section in sections:
                if section.strip():
                    rec = {
                        "category": "technique",
                        "current_issue": "General improvement needed",
                        "improvement": "Apply best practices",
                        "impact": "Better candidate evaluation",
                        "priority": "medium"
                    }
                    
                    lines = section.split('\n')
                    for line in lines:
                        line = line.strip()
                        if 'category:' in line.lower():
                            rec['category'] = line.split(':', 1)[1].strip()
                        elif 'current_issue:' in line.lower() or 'issue:' in line.lower():
                            rec['current_issue'] = line.split(':', 1)[1].strip()
                        elif 'improvement:' in line.lower():
                            rec['improvement'] = line.split(':', 1)[1].strip()
                        elif 'impact:' in line.lower():
                            rec['impact'] = line.split(':', 1)[1].strip()
                        elif 'priority:' in line.lower():
                            rec['priority'] = line.split(':', 1)[1].strip()
                    
                    recommendations.append(rec)
        
        # Ensure we have at least some recommendations
        if not recommendations:
            recommendations = [
                {
                    "category": "technique",
                    "current_issue": "Could improve question depth and follow-up",
                    "improvement": "Ask more probing questions and seek specific examples",
                    "impact": "Better understanding of candidate capabilities",
                    "priority": "medium"
                },
                {
                    "category": "assessment",
                    "current_issue": "Evaluation could be more structured",
                    "improvement": "Use consistent scoring criteria and take detailed notes",
                    "impact": "More objective and fair candidate evaluation",
                    "priority": "high"
                }
            ]
        
        return recommendations
    
    def _parse_question_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """Parse question analysis from text format"""
        analysis = {
            "effective_questions": ["Questions about experience were good"],
            "missed_opportunities": ["Could have explored problem-solving approach more"],
            "suggested_questions": ["Can you walk me through your problem-solving process?"]
        }
        
        if isinstance(analysis_text, str):
            lines = analysis_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if 'effective_questions:' in line.lower():
                    questions_text = line.split(':', 1)[1].strip()
                    analysis['effective_questions'] = questions_text.split(', ')
                elif 'missed_opportunities:' in line.lower():
                    opportunities_text = line.split(':', 1)[1].strip()
                    analysis['missed_opportunities'] = opportunities_text.split(', ')
                elif 'suggested_questions:' in line.lower():
                    suggestions_text = line.split(':', 1)[1].strip()
                    analysis['suggested_questions'] = suggestions_text.split(', ')
        
        return analysis
    
    def _generate_fallback_coaching(self, interview_data: InterviewData, job_description: JobDescription, 
                                  bias_analysis: Dict) -> Dict[str, Any]:
        """Generate fallback coaching when parsing fails"""
        
        recommendations = [
            {
                "category": "technique",
                "current_issue": "Interview structure could be improved",
                "improvement": "Follow a structured interview format with consistent questions",
                "impact": "More comprehensive candidate evaluation",
                "priority": "medium"
            }
        ]
        
        # Add bias-specific coaching if bias was detected
        if bias_analysis.get('bias_detected', False):
            recommendations.append({
                "category": "bias",
                "current_issue": "Potential bias indicators were detected",
                "improvement": "Focus on job-relevant questions and avoid personal assumptions",
                "impact": "Fair and compliant interview process",
                "priority": "high"
            })
        
        return {
            "coaching_recommendations": recommendations,
            "question_analysis": {
                "effective_questions": ["Asked about relevant experience"],
                "missed_opportunities": ["Could explore technical skills more deeply"],
                "suggested_questions": [
                    "Can you describe a challenging project you worked on?",
                    "How do you approach problem-solving in your work?"
                ]
            },
            "overall_interview_score": 7,
            "interviewer_strengths": ["Professional demeanor", "Clear communication"],
            "development_areas": ["Question depth", "Structured evaluation"],
            "role_specific_guidance": f"For {job_description.title} roles, focus more on {', '.join(job_description.key_skills[:3])} and practical problem-solving scenarios."
        }
    
    def generate_role_specific_questions(self, job_description: JobDescription) -> List[Dict[str, Any]]:
        """Generate role-specific interview questions"""
        
        prompt = f"""
        Generate 10 effective interview questions for a {job_description.title} position at {job_description.company}.
        
        Job Details:
        - Title: {job_description.title}
        - Department: {job_description.department}
        - Experience Level: {job_description.experience_level}
        - Key Skills: {', '.join(job_description.key_skills)}
        - Description: {job_description.description[:500]}...
        
        Create questions that:
        1. Assess technical competency
        2. Evaluate problem-solving skills
        3. Determine cultural fit
        4. Gauge experience level
        5. Test communication skills
        
        For each question, provide:
        - The question itself
        - What it evaluates
        - Expected response indicators
        - Follow-up questions
        """
        
        response = self._generate_response(prompt, max_tokens=2000)
        
        # Parse the questions
        questions = []
        lines = response.split('\n')
        
        current_question = {}
        for line in lines:
            line = line.strip()
            if line.startswith('Q:') or line.startswith('Question:'):
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line.split(':', 1)[1].strip()}
            elif line.startswith('Evaluates:') or line.startswith('Assesses:'):
                current_question['evaluates'] = line.split(':', 1)[1].strip()
            elif line.startswith('Expected:') or line.startswith('Look for:'):
                current_question['expected'] = line.split(':', 1)[1].strip()
            elif line.startswith('Follow-up:'):
                current_question['follow_up'] = line.split(':', 1)[1].strip()
        
        if current_question:
            questions.append(current_question)
        
        return questions if questions else [
            {
                'question': 'Tell me about a challenging project you worked on recently.',
                'evaluates': 'Problem-solving and communication skills',
                'expected': 'Structured response with specific examples',
                'follow_up': 'What would you do differently next time?'
            }
        ]
    
    def generate_coaching_report(self, coaching_data: Dict[str, Any]) -> str:
        """Generate a detailed coaching report"""
        
        report = f"""
        INTERVIEWER COACHING REPORT
        
        OVERALL INTERVIEW SCORE: {coaching_data['overall_interview_score']}/10
        
        STRENGTHS:
        """
        
        for strength in coaching_data.get('interviewer_strengths', []):
            report += f"• {strength}\n"
        
        report += "\nDEVELOPMENT AREAS:\n"
        for area in coaching_data.get('development_areas', []):
            report += f"• {area}\n"
        
        report += "\nCOACHING RECOMMENDATIONS:\n"
        for rec in coaching_data.get('coaching_recommendations', []):
            report += f"""
        • {rec['category'].upper()} ({rec['priority']} priority)
          Current Issue: {rec['current_issue']}
          Improvement: {rec['improvement']}
          Expected Impact: {rec['impact']}
        """
        
        question_analysis = coaching_data.get('question_analysis', {})
        if question_analysis:
            report += "\nQUESTION ANALYSIS:\n"
            
            report += "Effective Questions:\n"
            for q in question_analysis.get('effective_questions', []):
                report += f"• {q}\n"
            
            report += "\nMissed Opportunities:\n"
            for opp in question_analysis.get('missed_opportunities', []):
                report += f"• {opp}\n"
            
            report += "\nSuggested Questions:\n"
            for suggestion in question_analysis.get('suggested_questions', []):
                report += f"• {suggestion}\n"
        
        if coaching_data.get('role_specific_guidance'):
            report += f"\nROLE-SPECIFIC GUIDANCE:\n{coaching_data['role_specific_guidance']}"
        
        return report
