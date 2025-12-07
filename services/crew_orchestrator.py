# services/crew_orchestrator.py
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import json
from datetime import datetime

from services.mistral_client import MistralClient
from models.data_models import InterviewData, JobDescription, AnalysisResult
from agents.transcript_analyzer import TranscriptAnalyzerAgent
from agents.skill_mapper import SkillsMapperAgent
from agents.bias_detector import BiasDetectorAgent
from agents.feedback_generator import FeedbackGeneratorAgent
from agents.coach_agent import CoachAgent
from agents.summary_agent import SummaryAgent

@dataclass
class CrewTask:
    """Represents a task for the crew to execute"""
    agent_name: str
    task_description: str
    dependencies: List[str]
    priority: int
    status: str = "pending"
    result: Optional[Dict[str, Any]] = None

class InterviewAnalysisCrew:
    """Orchestrates multiple AI agents for comprehensive interview analysis"""
    
    def __init__(self, mistral_api_key: str, include_bias_detection: bool = True, 
                 include_coaching: bool = True, output_format: str = "STAR"):
        self.mistral_client = MistralClient(mistral_api_key)
        self.include_bias_detection = include_bias_detection
        self.include_coaching = include_coaching
        self.output_format = output_format
        
        # Initialize agents
        self.agents = {
            "transcript_analyzer": TranscriptAnalyzerAgent(self.mistral_client),
            "skills_mapper": SkillsMapperAgent(self.mistral_client),
            "bias_detector": BiasDetectorAgent(self.mistral_client),
            "feedback_generator": FeedbackGeneratorAgent(self.mistral_client),
            "coach_agent": CoachAgent(self.mistral_client),
            "summary_agent": SummaryAgent(self.mistral_client)
        }
        
        # Define crew tasks
        self.tasks = self._define_tasks()
        
        # Results storage
        self.results = {}
    
    def _define_tasks(self) -> List[CrewTask]:
        """Define the sequence of tasks for the crew"""
        
        tasks = [
            CrewTask(
                agent_name="transcript_analyzer",
                task_description="Analyze interview transcript for communication, technical depth, and overall performance",
                dependencies=[],
                priority=1
            ),
            CrewTask(
                agent_name="skills_mapper",
                task_description="Map candidate skills to job requirements and assess competency levels",
                dependencies=["transcript_analyzer"],
                priority=2
            )
        ]
        
        if self.include_bias_detection:
            tasks.append(
                CrewTask(
                    agent_name="bias_detector",
                    task_description="Detect potential bias in interview process and evaluation",
                    dependencies=["transcript_analyzer"],
                    priority=2
                )
            )
        
        tasks.append(
            CrewTask(
                agent_name="feedback_generator",
                task_description="Generate structured feedback in STAR format and candidate communication",
                dependencies=["transcript_analyzer", "skills_mapper"],
                priority=3
            )
        )
        
        if self.include_coaching:
            tasks.append(
                CrewTask(
                    agent_name="coach_agent",
                    task_description="Provide interviewer coaching and improvement recommendations",
                    dependencies=["transcript_analyzer", "skills_mapper"] + (["bias_detector"] if self.include_bias_detection else []),
                    priority=4
                )
            )
        
        tasks.append(
            CrewTask(
                agent_name="summary_agent",
                task_description="Generate comprehensive summary and final recommendations",
                dependencies=["transcript_analyzer", "skills_mapper", "feedback_generator"] + 
                            (["bias_detector"] if self.include_bias_detection else []) +
                            (["coach_agent"] if self.include_coaching else []),
                priority=5
            )
        )
        
        return tasks
    
    def analyze_interview(self, interview_data: InterviewData, job_description: JobDescription) -> AnalysisResult:
        """Execute the full interview analysis workflow"""
        
        # Validate inputs
        if not interview_data.transcript.strip():
            raise ValueError("Interview transcript cannot be empty")
        
        if not job_description.description.strip():
            raise ValueError("Job description cannot be empty")
        
        # Execute tasks in priority order
        self.results = {}
        
        for task in sorted(self.tasks, key=lambda x: x.priority):
            try:
                # Check if dependencies are met
                if not self._dependencies_met(task):
                    task.status = "skipped"
                    continue
                
                # Execute the task
                task.status = "running"
                agent = self.agents[task.agent_name]
                
                # Prepare kwargs with previous results
                kwargs = {
                    "transcript_analysis": self.results.get("transcript_analyzer", {}),
                    "skills_analysis": self.results.get("skills_mapper", {}),
                    "bias_analysis": self.results.get("bias_detector", {}),
                    "feedback_analysis": self.results.get("feedback_generator", {}),
                    "coaching_analysis": self.results.get("coach_agent", {})
                }
                
                # Execute agent
                result = agent.execute(interview_data, job_description, **kwargs)
                
                # Store result
                self.results[task.agent_name] = result
                task.result = result
                task.status = "completed"
                
            except Exception as e:
                task.status = "failed"
                task.result = {"error": str(e)}
                # Continue with other tasks even if one fails
                continue
        
        # Generate final analysis result
        return self._compile_analysis_result(interview_data, job_description)
    
    def _dependencies_met(self, task: CrewTask) -> bool:
        """Check if all dependencies for a task are met"""
        
        for dep in task.dependencies:
            if dep not in self.results or not self.results[dep]:
                return False
        
        return True
    
    def _compile_analysis_result(self, interview_data: InterviewData, job_description: JobDescription) -> AnalysisResult:
        """Compile all agent results into a final AnalysisResult"""
        
        # Get results from each agent
        transcript_result = self.results.get("transcript_analyzer", {})
        skills_result = self.results.get("skills_mapper", {})
        bias_result = self.results.get("bias_detector", {})
        feedback_result = self.results.get("feedback_generator", {})
        coaching_result = self.results.get("coach_agent", {})
        summary_result = self.results.get("summary_agent", {})
        
        # Compile STAR feedback
        star_feedback = feedback_result.get("star_feedback", [])
        
        # Compile strengths and weaknesses
        strengths = []
        weaknesses = []
        
        # From transcript analysis
        strengths.extend(transcript_result.get("areas_of_strength", []))
        weaknesses.extend(transcript_result.get("areas_of_concern", []))
        
        # From skills analysis
        strengths.extend(skills_result.get("additional_skills", []))
        weaknesses.extend(skills_result.get("skill_gaps", []))
        
        # From feedback analysis
        overall_assessment = feedback_result.get("overall_assessment", {})
        strengths.extend(overall_assessment.get("strengths", []))
        weaknesses.extend(overall_assessment.get("areas_for_improvement", []))
        
        # Remove duplicates
        strengths = list(set(strengths))
        weaknesses = list(set(weaknesses))
        
        # Calculate scores
        consolidated_scores = summary_result.get("consolidated_scores", {})
        overall_score = consolidated_scores.get("overall_score", 7)
        communication_score = consolidated_scores.get("communication", transcript_result.get("communication_score", 7))
        skills_match_percentage = skills_result.get("overall_match_percentage", 70)
        
        # Bias analysis
        bias_flags = len(bias_result.get("bias_indicators", []))
        bias_analysis = bias_result.get("bias_indicators", [])
        
        # Coaching recommendations
        coaching_recommendations = coaching_result.get("coaching_recommendations", [])
        
        # Candidate feedback
        candidate_feedback_draft = feedback_result.get("candidate_feedback_email", "")
        
        # Create final result
        return AnalysisResult(
            overall_score=overall_score,
            skills_match_percentage=skills_match_percentage,
            communication_score=communication_score,
            star_feedback=star_feedback,
            strengths=strengths,
            weaknesses=weaknesses,
            bias_flags=bias_flags,
            bias_analysis=bias_analysis,
            coaching_recommendations=coaching_recommendations,
            candidate_feedback_draft=candidate_feedback_draft,
            detailed_analysis={
                "transcript_analysis": transcript_result,
                "skills_analysis": skills_result,
                "bias_analysis": bias_result,
                "feedback_analysis": feedback_result,
                "coaching_analysis": coaching_result,
                "summary_analysis": summary_result
            },
            analysis_timestamp=datetime.now().isoformat()
        )
    
    def get_task_status(self) -> Dict[str, Any]:
        """Get the current status of all tasks"""
        
        status = {
            "total_tasks": len(self.tasks),
            "completed": sum(1 for task in self.tasks if task.status == "completed"),
            "failed": sum(1 for task in self.tasks if task.status == "failed"),
            "pending": sum(1 for task in self.tasks if task.status == "pending"),
            "running": sum(1 for task in self.tasks if task.status == "running"),
            "skipped": sum(1 for task in self.tasks if task.status == "skipped"),
            "tasks": [
                {
                    "agent": task.agent_name,
                    "description": task.task_description,
                    "status": task.status,
                    "priority": task.priority,
                    "has_result": task.result is not None
                }
                for task in self.tasks
            ]
        }
        
        return status
    
    def get_agent_result(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get the result from a specific agent"""
        
        return self.results.get(agent_name)
    
    def validate_setup(self) -> Dict[str, Any]:
        """Validate that the crew is properly configured"""
        
        validation_result = {
            "valid": True,
            "issues": [],
            "warnings": []
        }
        
        # Check API key
        if not self.mistral_client.validate_api_key():
            validation_result["valid"] = False
            validation_result["issues"].append("Invalid or expired Mistral API key")
        
        # Check agents
        for agent_name, agent in self.agents.items():
            if not hasattr(agent, 'execute'):
                validation_result["valid"] = False
                validation_result["issues"].append(f"Agent {agent_name} missing execute method")
        
        # Check task dependencies
        agent_names = set(self.agents.keys())
        for task in self.tasks:
            if task.agent_name not in agent_names:
                validation_result["valid"] = False
                validation_result["issues"].append(f"Task references unknown agent: {task.agent_name}")
            
            for dep in task.dependencies:
                if dep not in agent_names:
                    validation_result["valid"] = False
                    validation_result["issues"].append(f"Task {task.agent_name} has unknown dependency: {dep}")
        
        # Warnings for optional features
        if not self.include_bias_detection:
            validation_result["warnings"].append("Bias detection is disabled")
        
        if not self.include_coaching:
            validation_result["warnings"].append("Interviewer coaching is disabled")
        
        return validation_result
    
    def generate_workflow_report(self) -> str:
        """Generate a report of the workflow execution"""
        
        report = f"""
        INTERVIEW ANALYSIS WORKFLOW REPORT
        
        Configuration:
        - Bias Detection: {'Enabled' if self.include_bias_detection else 'Disabled'}
        - Coaching: {'Enabled' if self.include_coaching else 'Disabled'}
        - Output Format: {self.output_format}
        
        Task Execution Summary:
        """
        
        for task in sorted(self.tasks, key=lambda x: x.priority):
            status_icon = {
                "completed": "✅",
                "failed": "❌",
                "pending": "⏳",
                "running": "🔄",
                "skipped": "⏭️"
            }.get(task.status, "❓")
            
            report += f"""
        {status_icon} {task.agent_name} (Priority {task.priority})
           Description: {task.task_description}
           Status: {task.status}
           Dependencies: {', '.join(task.dependencies) if task.dependencies else 'None'}
        """
        
        # Add results summary
        report += "\n\nResults Summary:\n"
        
        for agent_name, result in self.results.items():
            if "error" in result:
                report += f"❌ {agent_name}: {result['error']}\n"
            else:
                report += f"✅ {agent_name}: Analysis completed successfully\n"
        
        return report
