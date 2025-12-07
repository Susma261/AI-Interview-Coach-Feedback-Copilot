# agents/summary_agent.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class SummaryAgent(BaseAgent):
    """Agent responsible for generating comprehensive interview summaries and final recommendations"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "SummaryAgent")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert HR analyst responsible for synthesizing all interview analysis results into comprehensive summaries and final recommendations. Your role is to consolidate insights from multiple analysis agents and provide clear, actionable recommendations.
        
        Your summary should include:
        1. Executive summary of candidate performance
        2. Consolidated scoring and assessment
        3. Final hiring recommendation with justification
        4. Key insights and decision factors
        5. Next steps and recommendations
        6. Risk assessment and mitigation strategies
        
        Return your analysis in JSON format with the following structure:
        {
            "executive_summary": "comprehensive overview",
            "consolidated_scores": {
                "overall_score": 1-10,
                "communication": 1-10,
                "technical_skills": 1-10,
                "cultural_fit": 1-10,
                "experience_match": 1-10
            },
            "final_recommendation": "hire/reject/second_interview/panel_review",
            "recommendation_justification": "detailed reasoning",
            "key_insights": ["insight1", "insight2"],
            "decision_factors": ["factor1", "factor2"],
            "risk_assessment": {
                "risks": ["risk1", "risk2"],
                "mitigation_strategies": ["strategy1", "strategy2"]
            },
            "next_steps": ["step1", "step2"],
            "confidence_level": 1-10
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Generate comprehensive interview summary and final recommendations"""
        
        # Get analysis from all previous agents
        transcript_analysis = kwargs.get('transcript_analysis', {})
        skills_analysis = kwargs.get('skills_analysis', {})
        bias_analysis = kwargs.get('bias_analysis', {})
        feedback_analysis = kwargs.get('feedback_analysis', {})
        coaching_analysis = kwargs.get('coaching_analysis', {})
        
        additional_context = f"""
        SUMMARY GENERATION INSTRUCTIONS:
        Please synthesize all the analysis results to create a comprehensive interview summary.
        
        Analysis Results:
        
        TRANSCRIPT ANALYSIS:
        - Communication Score: {transcript_analysis.get('communication_score', 'N/A')}
        - Technical Depth: {transcript_analysis.get('technical_depth', 'N/A')}
        - Overall Impression: {transcript_analysis.get('overall_impression', 'N/A')}
        
        SKILLS ANALYSIS:
        - Skills Match: {skills_analysis.get('overall_match_percentage', 'N/A')}%
        - Key Strengths: {skills_analysis.get('additional_skills', [])}
        - Skill Gaps: {skills_analysis.get('skill_gaps', [])}
        
        BIAS ANALYSIS:
        - Bias Detected: {bias_analysis.get('bias_detected', False)}
        - Bias Score: {bias_analysis.get('overall_bias_score', 0)}
        - Compliance Issues: {bias_analysis.get('compliance_issues', [])}
        
        FEEDBACK ANALYSIS:
        - Overall Assessment: {feedback_analysis.get('overall_assessment', {}).get('overall_score', 'N/A')}
        - Recommendation: {feedback_analysis.get('overall_assessment', {}).get('recommendation', 'N/A')}
        
        COACHING ANALYSIS:
        - Interview Quality: {coaching_analysis.get('overall_interview_score', 'N/A')}
        
        Create a comprehensive summary that:
        1. Synthesizes all analysis results
        2. Provides clear final recommendation
        3. Identifies key decision factors
        4. Assesses risks and mitigation strategies
        5. Outlines next steps
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=3000)
        
        # Parse the structured response
        expected_keys = [
            "executive_summary", "consolidated_scores", "final_recommendation",
            "recommendation_justification", "key_insights", "decision_factors",
            "risk_assessment", "next_steps", "confidence_level"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Validate consolidated_scores structure
            if not isinstance(analysis.get("consolidated_scores"), dict):
                analysis["consolidated_scores"] = self._calculate_consolidated_scores(
                    transcript_analysis, skills_analysis, feedback_analysis
                )
            
            # Validate risk_assessment structure
            if not isinstance(analysis.get("risk_assessment"), dict):
                analysis["risk_assessment"] = self._generate_risk_assessment(bias_analysis, skills_analysis)
            
            # Ensure proper data types
            analysis["confidence_level"] = int(analysis.get("confidence_level", 7))
            
            # Ensure lists for key insights, decision factors, and next steps
            for key in ["key_insights", "decision_factors", "next_steps"]:
                if isinstance(analysis.get(key), str):
                    analysis[key] = analysis[key].split(", ") if analysis[key] else []
            
            return analysis
            
        except Exception as e:
            # Generate fallback summary
            return self._generate_fallback_summary(
                interview_data, job_description, transcript_analysis, 
                skills_analysis, bias_analysis, feedback_analysis
            )
    
    def _calculate_consolidated_scores(self, transcript_analysis: Dict, skills_analysis: Dict, 
                                     feedback_analysis: Dict) -> Dict[str, int]:
        """Calculate consolidated scores from all analyses"""
        
        scores = {
            "overall_score": 7,
            "communication": transcript_analysis.get('communication_score', 7),
            "technical_skills": transcript_analysis.get('technical_depth', 6),
            "cultural_fit": 7,
            "experience_match": int(skills_analysis.get('overall_match_percentage', 70) / 10)
        }
        
        # Calculate overall score as weighted average
        weights = {
            "communication": 0.25,
            "technical_skills": 0.3,
            "cultural_fit": 0.2,
            "experience_match": 0.25
        }
        
        overall = sum(scores[key] * weights[key] for key in weights)
        scores["overall_score"] = int(overall)
        
        # Get feedback overall score if available
        feedback_score = feedback_analysis.get('overall_assessment', {}).get('overall_score')
        if feedback_score:
            scores["overall_score"] = int((scores["overall_score"] + feedback_score) / 2)
        
        return scores
    
    def _generate_risk_assessment(self, bias_analysis: Dict, skills_analysis: Dict) -> Dict[str, List[str]]:
        """Generate risk assessment based on analyses"""
        
        risks = []
        mitigation_strategies = []
        
        # Bias risks
        if bias_analysis.get('bias_detected', False):
            risks.append("Potential bias in evaluation process")
            mitigation_strategies.append("Re-evaluate with structured criteria and multiple interviewers")
        
        # Skills gap risks
        skill_gaps = skills_analysis.get('skill_gaps', [])
        if skill_gaps:
            risks.append("Significant skill gaps identified")
            mitigation_strategies.append("Provide targeted training and mentorship")
        
        # Match percentage risks
        match_percentage = skills_analysis.get('overall_match_percentage', 70)
        if match_percentage < 60:
            risks.append("Low job requirements match")
            mitigation_strategies.append("Consider alternative roles or extended evaluation")
        
        # Default risks if none identified
        if not risks:
            risks.append("Standard hiring risks")
            mitigation_strategies.append("Follow standard onboarding and evaluation procedures")
        
        return {
            "risks": risks,
            "mitigation_strategies": mitigation_strategies
        }
    
    def _generate_fallback_summary(self, interview_data: InterviewData, job_description: JobDescription,
                                 transcript_analysis: Dict, skills_analysis: Dict, 
                                 bias_analysis: Dict, feedback_analysis: Dict) -> Dict[str, Any]:
        """Generate fallback summary when parsing fails"""
        
        # Calculate basic scores
        consolidated_scores = self._calculate_consolidated_scores(
            transcript_analysis, skills_analysis, feedback_analysis
        )
        
        # Determine recommendation based on scores
        overall_score = consolidated_scores["overall_score"]
        if overall_score >= 8:
            recommendation = "hire"
        elif overall_score >= 6:
            recommendation = "second_interview"
        else:
            recommendation = "reject"
        
        # Generate executive summary
        executive_summary = f"""
        Candidate {interview_data.candidate_name} interviewed for {job_description.title} position.
        Overall performance score: {overall_score}/10.
        Skills match: {skills_analysis.get('overall_match_percentage', 70)}%.
        {f'Bias concerns detected.' if bias_analysis.get('bias_detected', False) else 'No bias concerns identified.'}
        """
        
        return {
            "executive_summary": executive_summary.strip(),
            "consolidated_scores": consolidated_scores,
            "final_recommendation": recommendation,
            "recommendation_justification": f"Based on overall score of {overall_score}/10 and {skills_analysis.get('overall_match_percentage', 70)}% skills match",
            "key_insights": [
                f"Communication skills rated {consolidated_scores['communication']}/10",
                f"Technical skills rated {consolidated_scores['technical_skills']}/10",
                f"Experience match: {consolidated_scores['experience_match']}/10"
            ],
            "decision_factors": [
                "Overall interview performance",
                "Skills alignment with job requirements",
                "Communication effectiveness"
            ],
            "risk_assessment": self._generate_risk_assessment(bias_analysis, skills_analysis),
            "next_steps": [
                "Review with hiring manager",
                "Schedule follow-up if recommended",
                "Prepare feedback for candidate"
            ],
            "confidence_level": 7
        }
    
    def generate_panel_summary(self, multiple_interviews: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary for panel interviews with multiple interviewers"""
        
        if not multiple_interviews:
            return {}
        
        # Calculate average scores across all interviews
        total_scores = {}
        count = len(multiple_interviews)
        
        for interview in multiple_interviews:
            scores = interview.get('consolidated_scores', {})
            for key, value in scores.items():
                total_scores[key] = total_scores.get(key, 0) + value
        
        # Average the scores
        avg_scores = {key: total_scores[key] / count for key in total_scores}
        
        # Collect all recommendations
        recommendations = [interview.get('final_recommendation', 'second_interview') for interview in multiple_interviews]
        
        # Determine final recommendation based on consensus
        hire_count = recommendations.count('hire')
        reject_count = recommendations.count('reject')
        
        if hire_count > count / 2:
            final_recommendation = 'hire'
        elif reject_count > count / 2:
            final_recommendation = 'reject'
        else:
            final_recommendation = 'panel_review'
        
        return {
            "panel_summary": f"Panel of {count} interviewers evaluated candidate",
            "average_scores": avg_scores,
            "individual_recommendations": recommendations,
            "final_recommendation": final_recommendation,
            "consensus_level": max(hire_count, reject_count) / count,
            "next_steps": [
                "Review individual feedback",
                "Discuss discrepancies in panel meeting",
                "Make final decision based on consensus"
            ]
        }
    
    def generate_executive_report(self, summary_data: Dict[str, Any]) -> str:
        """Generate an executive report for leadership"""
        
        report = f"""
        EXECUTIVE INTERVIEW SUMMARY
        
        CANDIDATE OVERVIEW:
        Overall Score: {summary_data.get('consolidated_scores', {}).get('overall_score', 'N/A')}/10
        Final Recommendation: {summary_data.get('final_recommendation', 'N/A').upper()}
        Confidence Level: {summary_data.get('confidence_level', 'N/A')}/10
        
        EXECUTIVE SUMMARY:
        {summary_data.get('executive_summary', 'No summary available')}
        
        KEY PERFORMANCE INDICATORS:
        """
        
        scores = summary_data.get('consolidated_scores', {})
        for category, score in scores.items():
            if category != 'overall_score':
                report += f"• {category.replace('_', ' ').title()}: {score}/10\n"
        
        report += f"""
        
        DECISION FACTORS:
        """
        
        for factor in summary_data.get('decision_factors', []):
            report += f"• {factor}\n"
        
        report += f"""
        
        RECOMMENDATION JUSTIFICATION:
        {summary_data.get('recommendation_justification', 'No justification provided')}
        
        RISK ASSESSMENT:
        """
        
        risk_assessment = summary_data.get('risk_assessment', {})
        risks = risk_assessment.get('risks', [])
        for risk in risks:
            report += f"• {risk}\n"
        
        report += "\nMITIGATION STRATEGIES:\n"
        strategies = risk_assessment.get('mitigation_strategies', [])
        for strategy in strategies:
            report += f"• {strategy}\n"
        
        report += "\nNEXT STEPS:\n"
        for step in summary_data.get('next_steps', []):
            report += f"• {step}\n"
        
        return report
