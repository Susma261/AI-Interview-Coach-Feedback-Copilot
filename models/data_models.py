# models/data_models.py
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

@dataclass
class InterviewData:
    """Data model for interview information"""
    transcript: str
    candidate_name: str
    interview_date: str
    interviewer_name: str
    interview_type: str
    duration_minutes: Optional[int] = None
    recording_quality: Optional[str] = None
    additional_notes: Optional[str] = None

@dataclass
class JobDescription:
    """Data model for job description information"""
    title: str
    company: str
    description: str
    key_skills: List[str]
    experience_level: str
    department: str
    location: Optional[str] = None
    salary_range: Optional[str] = None
    benefits: Optional[List[str]] = None
    reporting_structure: Optional[str] = None

@dataclass
class SkillAssessment:
    """Data model for individual skill assessment"""
    skill_name: str
    proficiency_level: str  # beginner, intermediate, advanced, expert
    evidence: str
    score: int  # 1-10
    job_relevance: str  # high, medium, low
    improvement_suggestions: Optional[str] = None

@dataclass
class BiasIndicator:
    """Data model for bias detection results"""
    bias_type: str
    description: str
    evidence: str
    severity: str  # low, medium, high
    recommendation: str
    compliance_risk: bool = False

@dataclass
class STARFeedback:
    """Data model for STAR format feedback"""
    situation: str
    task: str
    action: str
    result: str
    score: int  # 1-10
    category: str  # technical, behavioral, communication
    improvement_suggestions: Optional[str] = None

@dataclass
class CoachingRecommendation:
    """Data model for interviewer coaching recommendations"""
    category: str  # technique, questions, assessment, communication
    current_issue: str
    improvement: str
    impact: str
    priority: str  # high, medium, low
    resources: Optional[List[str]] = None

@dataclass
class AnalysisResult:
    """Comprehensive analysis result from all agents"""
    overall_score: int
    skills_match_percentage: int
    communication_score: int
    star_feedback: List[Dict[str, Any]]
    strengths: List[str]
    weaknesses: List[str]
    bias_flags: int
    bias_analysis: List[Dict[str, Any]]
    coaching_recommendations: List[Dict[str, Any]]
    candidate_feedback_draft: str
    detailed_analysis: Dict[str, Any]
    analysis_timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": self.overall_score,
            "skills_match_percentage": self.skills_match_percentage,
            "communication_score": self.communication_score,
            "star_feedback": self.star_feedback,
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
            "bias_flags": self.bias_flags,
            "bias_analysis": self.bias_analysis,
            "coaching_recommendations": self.coaching_recommendations,
            "candidate_feedback_draft": self.candidate_feedback_draft,
            "detailed_analysis": self.detailed_analysis,
            "analysis_timestamp": self.analysis_timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AnalysisResult':
        return cls(
            overall_score=data.get("overall_score", 0),
            skills_match_percentage=data.get("skills_match_percentage", 0),
            communication_score=data.get("communication_score", 0),
            star_feedback=data.get("star_feedback", []),
            strengths=data.get("strengths", []),
            weaknesses=data.get("weaknesses", []),
            bias_flags=data.get("bias_flags", 0),
            bias_analysis=data.get("bias_analysis", []),
            coaching_recommendations=data.get("coaching_recommendations", []),
            candidate_feedback_draft=data.get("candidate_feedback_draft", ""),
            detailed_analysis=data.get("detailed_analysis", {}),
            analysis_timestamp=data.get("analysis_timestamp", datetime.now().isoformat())
        )

@dataclass
class InterviewSession:
    """Data model for complete interview session"""
    session_id: str
    interview_data: InterviewData
    job_description: JobDescription
    analysis_result: Optional[AnalysisResult] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    status: str = "pending"  # pending, analyzing, completed, failed

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "interview_data": {
                "transcript": self.interview_data.transcript,
                "candidate_name": self.interview_data.candidate_name,
                "interview_date": self.interview_data.interview_date,
                "interviewer_name": self.interview_data.interviewer_name,
                "interview_type": self.interview_data.interview_type,
                "duration_minutes": self.interview_data.duration_minutes,
                "recording_quality": self.interview_data.recording_quality,
                "additional_notes": self.interview_data.additional_notes
            },
            "job_description": {
                "title": self.job_description.title,
                "company": self.job_description.company,
                "description": self.job_description.description,
                "key_skills": self.job_description.key_skills,
                "experience_level": self.job_description.experience_level,
                "department": self.job_description.department,
                "location": self.job_description.location,
                "salary_range": self.job_description.salary_range,
                "benefits": self.job_description.benefits,
                "reporting_structure": self.job_description.reporting_structure
            },
            "analysis_result": self.analysis_result.to_dict() if self.analysis_result else None,
            "created_at": self.created_at,
            "status": self.status
        }

@dataclass
class ComparisonReport:
    """Data model for comparing multiple candidates"""
    job_description: JobDescription
    candidates: List[AnalysisResult]
    comparison_metrics: Dict[str, Any]
    ranking: List[str]
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def generate_comparison_summary(self) -> str:
        summary = f"""
CANDIDATE COMPARISON REPORT
Position: {self.job_description.title}
Company: {self.job_description.company}

Candidates Evaluated: {len(self.candidates)}

TOP CANDIDATES:
"""
        for i, candidate_name in enumerate(self.ranking[:3], 1):
            candidate = next((c for c in self.candidates if c.candidate_name == candidate_name), None)
            if candidate:
                summary += f"""
{i}. {candidate_name}
   Overall Score: {candidate.overall_score}/10
   Skills Match: {candidate.skills_match_percentage}%
   Communication: {candidate.communication_score}/10
"""
        return summary

@dataclass
class PanelInterviewData:
    """Data model for panel interviews"""
    candidate_name: str
    job_description: JobDescription
    individual_interviews: List[InterviewData]
    panel_summary: Optional[Dict[str, Any]] = None
    consensus_recommendation: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def calculate_consensus(self) -> Dict[str, Any]:
        if not self.individual_interviews:
            return {}

        # Placeholder logic
        return {
            "total_interviewers": len(self.individual_interviews),
            "consensus_level": 0.8,
            "recommendation": "hire",
            "conflicting_areas": []
        }

@dataclass
class SystemMetrics:
    """Data model for performance monitoring"""
    total_interviews_analyzed: int
    average_processing_time: float
    accuracy_metrics: Dict[str, float]
    bias_detection_stats: Dict[str, Any]
    user_satisfaction_scores: List[float]
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def calculate_overall_performance(self) -> Dict[str, Any]:
        return {
            "interviews_processed": self.total_interviews_analyzed,
            "average_processing_time": self.average_processing_time,
            "accuracy_score": (
                sum(self.accuracy_metrics.values()) / len(self.accuracy_metrics)
                if self.accuracy_metrics else 0
            ),
            "bias_detection_rate": self.bias_detection_stats.get("detection_rate", 0),
            "user_satisfaction": (
                sum(self.user_satisfaction_scores) / len(self.user_satisfaction_scores)
                if self.user_satisfaction_scores else 0
            )
        }
