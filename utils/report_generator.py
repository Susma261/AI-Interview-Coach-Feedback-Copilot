#utils/report_generator.py
import io
import json
import csv
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd
from models.data_models import AnalysisResult, InterviewData, JobDescription

class ReportGenerator:
    """Utility class for generating various report formats from analysis results"""
    
    def __init__(self):
        # Initialize any needed configuration
        pass
    
    def generate_pdf_report(self, analysis_result: AnalysisResult, 
                          interview_data: InterviewData, 
                          job_description: JobDescription) -> bytes:
        """
        Generate a comprehensive PDF report
        
        Args:
            analysis_result: Analysis results from the AI agents
            interview_data: Original interview data
            job_description: Job description information
            
        Returns:
            bytes: PDF file content
        """
        try:
            # Try to import reportlab for PDF generation
            try:
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.lib import colors
            except ImportError:
                return self._generate_text_report_as_bytes(analysis_result, interview_data, job_description)
            
            # Create PDF buffer
            buffer = io.BytesIO()
            
            # Create PDF document
            doc = SimpleDocTemplate(buffer, pagesize=letter, 
                                  rightMargin=72, leftMargin=72,
                                  topMargin=72, bottomMargin=18)
            
            # Container for PDF elements
            elements = []
            
            # Get styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            # Title
            title = Paragraph("AI Interview Analysis Report", title_style)
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            # Interview Information
            interview_info = f"""
            <b>Candidate:</b> {interview_data.candidate_name}<br/>
            <b>Position:</b> {job_description.title}<br/>
            <b>Company:</b> {job_description.company}<br/>
            <b>Interview Date:</b> {interview_data.interview_date}<br/>
            <b>Interviewer:</b> {interview_data.interviewer_name}<br/>
            <b>Interview Type:</b> {interview_data.interview_type}<br/>
            <b>Analysis Date:</b> {analysis_result.analysis_timestamp}
            """
            
            elements.append(Paragraph(interview_info, styles['Normal']))
            elements.append(Spacer(1, 12))
            
            # Executive Summary
            elements.append(Paragraph("Executive Summary", styles['Heading2']))
            
            summary_data = [
                ['Overall Score', f"{analysis_result.overall_score}/10"],
                ['Skills Match', f"{analysis_result.skills_match_percentage}%"],
                ['Communication Score', f"{analysis_result.communication_score}/10"],
                ['Bias Flags', str(analysis_result.bias_flags)]
            ]
            
            summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(summary_table)
            elements.append(Spacer(1, 12))
            
            # Strengths and Weaknesses
            elements.append(Paragraph("Key Findings", styles['Heading2']))
            
            strengths_text = "<b>Strengths:</b><br/>" + "<br/>".join(f"• {s}" for s in analysis_result.strengths)
            elements.append(Paragraph(strengths_text, styles['Normal']))
            elements.append(Spacer(1, 6))
            
            weaknesses_text = "<b>Areas for Improvement:</b><br/>" + "<br/>".join(f"• {w}" for w in analysis_result.weaknesses)
            elements.append(Paragraph(weaknesses_text, styles['Normal']))
            elements.append(Spacer(1, 12))
            
            # STAR Feedback
            if analysis_result.star_feedback:
                elements.append(Paragraph("STAR Format Feedback", styles['Heading2']))
                
                for i, feedback in enumerate(analysis_result.star_feedback[:3], 1):  # Limit to first 3
                    star_text = f"""
                    <b>Feedback {i} - Score: {feedback.get('score', 'N/A')}/10</b><br/>
                    <b>Situation:</b> {feedback.get('situation', 'N/A')}<br/>
                    <b>Task:</b> {feedback.get('task', 'N/A')}<br/>
                    <b>Action:</b> {feedback.get('action', 'N/A')}<br/>
                    <b>Result:</b> {feedback.get('result', 'N/A')}
                    """
                    elements.append(Paragraph(star_text, styles['Normal']))
                    elements.append(Spacer(1, 8))
            
            # Coaching Recommendations
            if analysis_result.coaching_recommendations:
                elements.append(Paragraph("Coaching Recommendations", styles['Heading2']))
                
                for i, rec in enumerate(analysis_result.coaching_recommendations[:3], 1):
                    coaching_text = f"""
                    <b>Recommendation {i} ({rec.get('priority', 'medium')} priority):</b><br/>
                    <b>Category:</b> {rec.get('category', 'N/A')}<br/>
                    <b>Improvement:</b> {rec.get('improvement', 'N/A')}<br/>
                    <b>Expected Impact:</b> {rec.get('impact', 'N/A')}
                    """
                    elements.append(Paragraph(coaching_text, styles['Normal']))
                    elements.append(Spacer(1, 8))
            
            # Bias Analysis
            if analysis_result.bias_flags > 0:
                elements.append(Paragraph("Bias Analysis", styles['Heading2']))
                bias_text = f"<b>Warning:</b> {analysis_result.bias_flags} potential bias indicators detected. Review recommended."
                elements.append(Paragraph(bias_text, styles['Normal']))
                elements.append(Spacer(1, 12))
            
            # Build PDF
            doc.build(elements)
            
            # Get PDF bytes
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            return pdf_bytes
            
        except Exception as e:
            # Fallback to text report
            return self._generate_text_report_as_bytes(analysis_result, interview_data, job_description)
    
    def generate_excel_report(self, analysis_result: AnalysisResult,
                            interview_data: InterviewData,
                            job_description: JobDescription) -> bytes:
        """
        Generate an Excel report with multiple sheets
        
        Args:
            analysis_result: Analysis results from the AI agents
            interview_data: Original interview data
            job_description: Job description information
            
        Returns:
            bytes: Excel file content
        """
        try:
            # Create Excel buffer
            buffer = io.BytesIO()
            
            # Create Excel writer
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                
                # Summary Sheet
                summary_data = {
                    'Metric': ['Overall Score', 'Skills Match', 'Communication Score', 'Bias Flags'],
                    'Value': [
                        f"{analysis_result.overall_score}/10",
                        f"{analysis_result.skills_match_percentage}%",
                        f"{analysis_result.communication_score}/10",
                        str(analysis_result.bias_flags)
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                # Interview Details Sheet
                interview_details = {
                    'Field': ['Candidate Name', 'Position', 'Company', 'Interview Date', 'Interviewer', 'Type'],
                    'Value': [
                        interview_data.candidate_name,
                        job_description.title,
                        job_description.company,
                        interview_data.interview_date,
                        interview_data.interviewer_name,
                        interview_data.interview_type
                    ]
                }
                details_df = pd.DataFrame(interview_details)
                details_df.to_excel(writer, sheet_name='Interview Details', index=False)
                
                # Strengths and Weaknesses Sheet
                max_len = max(len(analysis_result.strengths), len(analysis_result.weaknesses))
                strengths_padded = analysis_result.strengths + [''] * (max_len - len(analysis_result.strengths))
                weaknesses_padded = analysis_result.weaknesses + [''] * (max_len - len(analysis_result.weaknesses))
                
                sw_data = {
                    'Strengths': strengths_padded,
                    'Areas for Improvement': weaknesses_padded
                }
                sw_df = pd.DataFrame(sw_data)
                sw_df.to_excel(writer, sheet_name='Strengths & Weaknesses', index=False)
                
                # STAR Feedback Sheet
                if analysis_result.star_feedback:
                    star_data = []
                    for i, feedback in enumerate(analysis_result.star_feedback, 1):
                        star_data.append({
                            'Feedback #': i,
                            'Score': feedback.get('score', 'N/A'),
                            'Category': feedback.get('category', 'N/A'),
                            'Situation': feedback.get('situation', 'N/A'),
                            'Task': feedback.get('task', 'N/A'),
                            'Action': feedback.get('action', 'N/A'),
                            'Result': feedback.get('result', 'N/A')
                        })
                    star_df = pd.DataFrame(star_data)
                    star_df.to_excel(writer, sheet_name='STAR Feedback', index=False)
                
                # Coaching Recommendations Sheet
                if analysis_result.coaching_recommendations:
                    coaching_data = []
                    for i, rec in enumerate(analysis_result.coaching_recommendations, 1):
                        coaching_data.append({
                            'Recommendation #': i,
                            'Category': rec.get('category', 'N/A'),
                            'Priority': rec.get('priority', 'N/A'),
                            'Current Issue': rec.get('current_issue', 'N/A'),
                            'Improvement': rec.get('improvement', 'N/A'),
                            'Expected Impact': rec.get('impact', 'N/A')
                        })
                    coaching_df = pd.DataFrame(coaching_data)
                    coaching_df.to_excel(writer, sheet_name='Coaching', index=False)
            
            # Get Excel bytes
            excel_bytes = buffer.getvalue()
            buffer.close()
            
            return excel_bytes
            
        except Exception as e:
            # Fallback to CSV
            return self._generate_csv_fallback(analysis_result, interview_data, job_description)
    
    def generate_skills_csv(self, analysis_result: AnalysisResult) -> bytes:
        """
        Generate CSV export for skills analysis
        
        Args:
            analysis_result: Analysis results from the AI agents
            
        Returns:
            bytes: CSV file content
        """
        try:
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            
            # Header
            writer.writerow(['Skill Category', 'Assessment', 'Score', 'Evidence'])
            
            # Skills data from detailed analysis
            skills_analysis = analysis_result.detailed_analysis.get('skills_analysis', {})
            skills_demonstrated = skills_analysis.get('skills_demonstrated', [])
            
            for skill in skills_demonstrated:
                writer.writerow([
                    skill.get('skill', 'N/A'),
                    skill.get('proficiency_level', 'N/A'),
                    skill.get('score', 'N/A'),
                    skill.get('evidence', 'N/A')
                ])
            
            # If no skills data, add summary information
            if not skills_demonstrated:
                writer.writerow(['Overall Performance', 'Summary', analysis_result.overall_score, 'AI Analysis'])
                writer.writerow(['Skills Match', 'Percentage', analysis_result.skills_match_percentage, 'Job Alignment'])
                writer.writerow(['Communication', 'Score', analysis_result.communication_score, 'Interview Assessment'])
            
            # Get CSV bytes
            csv_content = buffer.getvalue()
            buffer.close()
            
            return csv_content.encode('utf-8')
            
        except Exception as e:
            # Minimal fallback
            fallback_csv = f"Metric,Value\nOverall Score,{analysis_result.overall_score}\nSkills Match,{analysis_result.skills_match_percentage}%\nCommunication,{analysis_result.communication_score}\n"
            return fallback_csv.encode('utf-8')
    
    def _generate_text_report_as_bytes(self, analysis_result: AnalysisResult,
                                     interview_data: InterviewData,
                                     job_description: JobDescription) -> bytes:
        """Generate a text-based report as fallback"""
        
        report = f"""
AI INTERVIEW ANALYSIS REPORT
{'=' * 50}

INTERVIEW INFORMATION
Candidate: {interview_data.candidate_name}
Position: {job_description.title}
Company: {job_description.company}
Interview Date: {interview_data.interview_date}
Interviewer: {interview_data.interviewer_name}
Interview Type: {interview_data.interview_type}
Analysis Date: {analysis_result.analysis_timestamp}

EXECUTIVE SUMMARY
{'=' * 50}
Overall Score: {analysis_result.overall_score}/10
Skills Match: {analysis_result.skills_match_percentage}%
Communication Score: {analysis_result.communication_score}/10
Bias Flags: {analysis_result.bias_flags}

STRENGTHS
{'=' * 50}
"""
        
        for strength in analysis_result.strengths:
            report += f"• {strength}\n"
        
        report += f"""
AREAS FOR IMPROVEMENT
{'=' * 50}
"""
        
        for weakness in analysis_result.weaknesses:
            report += f"• {weakness}\n"
        
        if analysis_result.star_feedback:
            report += f"""
STAR FORMAT FEEDBACK
{'=' * 50}
"""
            
            for i, feedback in enumerate(analysis_result.star_feedback, 1):
                report += f"""
Feedback {i} - Score: {feedback.get('score', 'N/A')}/10
Situation: {feedback.get('situation', 'N/A')}
Task: {feedback.get('task', 'N/A')}
Action: {feedback.get('action', 'N/A')}
Result: {feedback.get('result', 'N/A')}

"""
        
        if analysis_result.coaching_recommendations:
            report += f"""
COACHING RECOMMENDATIONS
{'=' * 50}
"""
            
            for i, rec in enumerate(analysis_result.coaching_recommendations, 1):
                report += f"""
Recommendation {i} ({rec.get('priority', 'medium')} priority):
Category: {rec.get('category', 'N/A')}
Improvement: {rec.get('improvement', 'N/A')}
Expected Impact: {rec.get('impact', 'N/A')}

"""
        
        if analysis_result.bias_flags > 0:
            report += f"""
BIAS ANALYSIS
{'=' * 50}
WARNING: {analysis_result.bias_flags} potential bias indicators detected.
Please review the interview process for compliance.

"""
        
        if analysis_result.candidate_feedback_draft:
            report += f"""
CANDIDATE FEEDBACK DRAFT
{'=' * 50}
{analysis_result.candidate_feedback_draft}
"""
        
        return report.encode('utf-8')
    
    def _generate_csv_fallback(self, analysis_result: AnalysisResult,
                             interview_data: InterviewData,
                             job_description: JobDescription) -> bytes:
        """Generate CSV as fallback for Excel"""
        
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        # Header
        writer.writerow(['Report Type', 'AI Interview Analysis'])
        writer.writerow(['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])  # Empty row
        
        # Basic info
        writer.writerow(['Field', 'Value'])
        writer.writerow(['Candidate', interview_data.candidate_name])
        writer.writerow(['Position', job_description.title])
        writer.writerow(['Company', job_description.company])
        writer.writerow(['Overall Score', f"{analysis_result.overall_score}/10"])
        writer.writerow(['Skills Match', f"{analysis_result.skills_match_percentage}%"])
        writer.writerow(['Communication', f"{analysis_result.communication_score}/10"])
        writer.writerow(['Bias Flags', analysis_result.bias_flags])
        
        csv_content = buffer.getvalue()
        buffer.close()
        
        return csv_content.encode('utf-8')
    
    def generate_comparison_report(self, candidates: List[AnalysisResult]) -> Dict[str, Any]:
        """
        Generate a comparison report for multiple candidates
        
        Args:
            candidates: List of analysis results for different candidates
            
        Returns:
            dict: Comparison report data
        """
        if not candidates:
            return {"error": "No candidates provided for comparison"}
        
        comparison_data = {
            "total_candidates": len(candidates),
            "comparison_metrics": {},
            "ranking": [],
            "summary_statistics": {}
        }
        
        # Calculate comparison metrics
        scores = [c.overall_score for c in candidates]
        skills_matches = [c.skills_match_percentage for c in candidates]
        communication_scores = [c.communication_score for c in candidates]
        
        comparison_data["summary_statistics"] = {
            "average_overall_score": sum(scores) / len(scores),
            "average_skills_match": sum(skills_matches) / len(skills_matches),
            "average_communication": sum(communication_scores) / len(communication_scores),
            "score_range": max(scores) - min(scores)
        }
        
        # Rank candidates by overall score
        ranked_candidates = sorted(candidates, key=lambda x: x.overall_score, reverse=True)
        comparison_data["ranking"] = [
            {
                "rank": i + 1,
                "overall_score": candidate.overall_score,
                "skills_match": candidate.skills_match_percentage,
                "communication": candidate.communication_score
            }
            for i, candidate in enumerate(ranked_candidates)
        ]
        
        return comparison_data
    
    def export_analysis_data(self, analysis_result: AnalysisResult, format_type: str = "json") -> bytes:
        """
        Export raw analysis data in various formats
        
        Args:
            analysis_result: Analysis results to export
            format_type: Export format (json, csv)
            
        Returns:
            bytes: Exported data
        """
        if format_type.lower() == "json":
            json_data = analysis_result.to_dict()
            return json.dumps(json_data, indent=2, default=str).encode('utf-8')
        
        elif format_type.lower() == "csv":
            return self.generate_skills_csv(analysis_result)
        
        else:
            raise ValueError(f"Unsupported export format: {format_type}")
    
    def generate_summary_dashboard_data(self, analysis_results: List[AnalysisResult]) -> Dict[str, Any]:
        """
        Generate data for a summary dashboard
        
        Args:
            analysis_results: List of analysis results
            
        Returns:
            dict: Dashboard data
        """
        if not analysis_results:
            return {"error": "No analysis results provided"}
        
        dashboard_data = {
            "total_interviews": len(analysis_results),
            "metrics": {
                "average_score": sum(r.overall_score for r in analysis_results) / len(analysis_results),
                "average_skills_match": sum(r.skills_match_percentage for r in analysis_results) / len(analysis_results),
                "average_communication": sum(r.communication_score for r in analysis_results) / len(analysis_results),
                "total_bias_flags": sum(r.bias_flags for r in analysis_results)
            },
            "score_distribution": {
                "excellent": len([r for r in analysis_results if r.overall_score >= 9]),
                "good": len([r for r in analysis_results if 7 <= r.overall_score < 9]),
                "average": len([r for r in analysis_results if 5 <= r.overall_score < 7]),
                "below_average": len([r for r in analysis_results if r.overall_score < 5])
            },
            "bias_analysis": {
                "interviews_with_bias": len([r for r in analysis_results if r.bias_flags > 0]),
                "bias_free_interviews": len([r for r in analysis_results if r.bias_flags == 0]),
                "bias_rate": len([r for r in analysis_results if r.bias_flags > 0]) / len(analysis_results) * 100
            }
        }
        
        return dashboard_data
def generate_star_report(self, analysis_result: AnalysisResult) -> str:
    """Generate STAR format feedback report as a plain text string"""
    if not analysis_result.star_feedback:
        return "No STAR feedback available."
    
    report = "STAR FORMAT FEEDBACK\n" + "=" * 50 + "\n"
    for i, feedback in enumerate(analysis_result.star_feedback, 1):
        report += (
            f"Feedback {i} - Score: {feedback.get('score', 'N/A')}/10\n"
            f"Situation: {feedback.get('situation', 'N/A')}\n"
            f"Task: {feedback.get('task', 'N/A')}\n"
            f"Action: {feedback.get('action', 'N/A')}\n"
            f"Result: {feedback.get('result', 'N/A')}\n\n"
        )
    return report

def generate_detailed_report(self, analysis_result: AnalysisResult, coaching_tips: List[Dict[str, Any]]) -> str:
    """Generate a detailed report including coaching tips"""
    report = "DETAILED INTERVIEW ANALYSIS REPORT\n" + "=" * 50 + "\n\n"
    
    report += "STRENGTHS:\n"
    for s in analysis_result.strengths:
        report += f"• {s}\n"
    report += "\nAREAS FOR IMPROVEMENT:\n"
    for w in analysis_result.weaknesses:
        report += f"• {w}\n"
    
    if analysis_result.star_feedback:
        report += "\n" + self.generate_star_report(analysis_result) + "\n"
    
    if coaching_tips:
        report += "COACHING RECOMMENDATIONS:\n"
        for i, tip in enumerate(coaching_tips, 1):
            report += (
                f"Recommendation {i} ({tip.get('priority', 'medium')} priority):\n"
                f"Category: {tip.get('category', 'N/A')}\n"
                f"Improvement: {tip.get('improvement', 'N/A')}\n"
                f"Expected Impact: {tip.get('impact', 'N/A')}\n\n"
            )
    
    if analysis_result.bias_flags > 0:
        report += f"BIAS ANALYSIS WARNING: {analysis_result.bias_flags} potential bias indicators detected.\n"
    
    return report

def generate_summary_report(self, summary: Dict[str, Any]) -> str:
    """Generate a summary report from a summary dictionary"""
    report = "SUMMARY REPORT\n" + "=" * 50 + "\n"
    for key, value in summary.items():
        report += f"{key.replace('_', ' ').title()}: {value}\n"
    return report
