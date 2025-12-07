# agents/bias_detector.py
import json
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.data_models import InterviewData, JobDescription

class BiasDetectorAgent(BaseAgent):
    """Agent responsible for detecting potential bias in interview processes"""
    
    def __init__(self, mistral_client):
        super().__init__(mistral_client, "BiasDetector")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert in HR compliance and unconscious bias detection. Your role is to analyze interview transcripts and identify potential bias indicators that could affect fair hiring practices.
        
        Types of bias to detect:
        1. Demographic bias (age, gender, race, nationality)
        2. Affinity bias (similarity to interviewer)
        3. Confirmation bias (seeking information that confirms preconceptions)
        4. Halo/Horn effect (overall impression affecting individual judgments)
        5. Attribution bias (attributing success/failure to internal vs external factors)
        6. Stereotyping or assumptions
        7. Inappropriate questions or comments
        8. Inconsistent evaluation criteria
        
        Return your analysis in JSON format with the following structure:
        {
            "bias_detected": true/false,
            "bias_indicators": [
                {
                    "type": "bias_type",
                    "description": "detailed description",
                    "evidence": "transcript evidence",
                    "severity": "low/medium/high",
                    "recommendation": "how to address"
                }
            ],
            "overall_bias_score": 0-10,
            "compliance_issues": ["issue1", "issue2"],
            "recommendations": ["rec1", "rec2"],
            "interviewer_feedback": "feedback for interviewer"
        }
        """
    
    def execute(self, interview_data: InterviewData, job_description: JobDescription, **kwargs) -> Dict[str, Any]:
        """Detect potential bias in the interview process"""
        
        additional_context = """
        BIAS DETECTION INSTRUCTIONS:
        Please analyze this interview transcript for any potential bias indicators.
        
        Focus on:
        1. Questions that may be inappropriate or discriminatory
        2. Comments that show bias or stereotyping
        3. Inconsistent evaluation criteria
        4. Evidence of preconceptions or assumptions
        5. Unequal treatment or questioning styles
        6. Focus on irrelevant personal characteristics
        7. Leading questions or statements
        
        For each bias indicator found:
        - Classify the type of bias
        - Provide specific evidence from the transcript
        - Assess severity level
        - Recommend corrective action
        
        Be thorough but fair in your assessment.
        """
        
        user_prompt = self._create_user_prompt(interview_data, job_description, additional_context)
        response = self._generate_response(user_prompt, max_tokens=2000)
        
        # Parse the structured response
        expected_keys = [
            "bias_detected", "bias_indicators", "overall_bias_score",
            "compliance_issues", "recommendations", "interviewer_feedback"
        ]
        
        try:
            analysis = self._parse_structured_response(response, expected_keys)
            
            # Ensure proper data types
            analysis["bias_detected"] = bool(analysis.get("bias_detected", False))
            analysis["overall_bias_score"] = int(analysis.get("overall_bias_score", 0))
            
            # Validate bias_indicators structure
            if not isinstance(analysis.get("bias_indicators"), list):
                analysis["bias_indicators"] = self._parse_bias_indicators(analysis.get("bias_indicators", ""))
            
            # Ensure lists for compliance issues and recommendations
            if isinstance(analysis.get("compliance_issues"), str):
                analysis["compliance_issues"] = analysis["compliance_issues"].split(", ") if analysis["compliance_issues"] else []
            
            if isinstance(analysis.get("recommendations"), str):
                analysis["recommendations"] = analysis["recommendations"].split(", ") if analysis["recommendations"] else []
            
            return analysis
            
        except Exception as e:
            # Generate fallback analysis
            return self._generate_fallback_bias_analysis(response)
    
    def _parse_bias_indicators(self, indicators_text: str) -> List[Dict[str, Any]]:
        """Parse bias indicators from text format"""
        indicators = []
        
        if isinstance(indicators_text, str) and indicators_text.strip():
            # Simple parsing for text-based indicators
            lines = indicators_text.split('\n')
            current_indicator = {}
            
            for line in lines:
                line = line.strip()
                if line:
                    if 'type:' in line.lower():
                        if current_indicator:
                            indicators.append(current_indicator)
                        current_indicator = {'type': line.split(':', 1)[1].strip()}
                    elif 'description:' in line.lower():
                        current_indicator['description'] = line.split(':', 1)[1].strip()
                    elif 'evidence:' in line.lower():
                        current_indicator['evidence'] = line.split(':', 1)[1].strip()
                    elif 'severity:' in line.lower():
                        current_indicator['severity'] = line.split(':', 1)[1].strip()
                    elif 'recommendation:' in line.lower():
                        current_indicator['recommendation'] = line.split(':', 1)[1].strip()
            
            if current_indicator:
                indicators.append(current_indicator)
        
        return indicators
    
    def _generate_fallback_bias_analysis(self, response: str) -> Dict[str, Any]:
        """Generate a basic bias analysis when parsing fails"""
        
        # Simple heuristic: check for common bias keywords in response
        bias_keywords = ['bias', 'discrimination', 'inappropriate', 'unfair', 'stereotype']
        has_bias = any(keyword in response.lower() for keyword in bias_keywords)
        
        return {
            "bias_detected": has_bias,
            "bias_indicators": [] if not has_bias else [
                {
                    "type": "Potential bias",
                    "description": "Potential bias indicators detected in analysis",
                    "evidence": "See detailed analysis",
                    "severity": "low",
                    "recommendation": "Review interview practices"
                }
            ],
            "overall_bias_score": 2 if has_bias else 0,
            "compliance_issues": [],
            "recommendations": [
                "Review interview best practices",
                "Ensure consistent evaluation criteria",
                "Focus on job-relevant qualifications"
            ],
            "interviewer_feedback": "Continue following structured interview guidelines"
        }
    
    def generate_bias_report(self, bias_analysis: Dict[str, Any]) -> str:
        """Generate a detailed bias detection report"""
        
        report = f"""
        BIAS DETECTION REPORT
        
        BIAS DETECTED: {'Yes' if bias_analysis['bias_detected'] else 'No'}
        OVERALL BIAS SCORE: {bias_analysis['overall_bias_score']}/10
        
        """
        
        if bias_analysis.get('bias_indicators'):
            report += "BIAS INDICATORS FOUND:\n"
            for indicator in bias_analysis['bias_indicators']:
                report += f"""
        • Type: {indicator['type']}
          Severity: {indicator['severity']}
          Description: {indicator['description']}
          Evidence: {indicator['evidence']}
          Recommendation: {indicator['recommendation']}
        """
        else:
            report += "No bias indicators detected in this interview.\n"
        
        if bias_analysis.get('compliance_issues'):
            report += "\n\nCOMPLIANCE ISSUES:\n"
            for issue in bias_analysis['compliance_issues']:
                report += f"• {issue}\n"
        
        if bias_analysis.get('recommendations'):
            report += "\n\nRECOMMENDATIONS:\n"
            for rec in bias_analysis['recommendations']:
                report += f"• {rec}\n"
        
        if bias_analysis.get('interviewer_feedback'):
            report += f"\n\nINTERVIEWER FEEDBACK:\n{bias_analysis['interviewer_feedback']}"
        
        return report
    
    def check_question_appropriateness(self, questions: List[str]) -> List[Dict[str, Any]]:
        """Check if interview questions are appropriate and legal"""
        
        inappropriate_questions = []
        
        for question in questions:
            prompt = f"""
            Analyze this interview question for appropriateness and legal compliance:
            
            Question: "{question}"
            
            Determine if this question is:
            1. Appropriate for a job interview
            2. Legally compliant
            3. Job-relevant
            
            If inappropriate, explain why and suggest an alternative.
            """
            
            response = self._generate_response(prompt, max_tokens=500)
            
            if 'inappropriate' in response.lower() or 'illegal' in response.lower():
                inappropriate_questions.append({
                    'question': question,
                    'issue': response,
                    'severity': 'high' if 'illegal' in response.lower() else 'medium'
                })
        
        return inappropriate_questions
