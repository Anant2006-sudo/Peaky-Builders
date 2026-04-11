"""
Graders for Peaky Builders Environment
Evaluation system for agent performance
"""

from typing import Dict, List, Any
from dataclasses import dataclass


@dataclass
class GradeResult:
    """Result of a grading evaluation"""
    score: float  # 0-100
    passed: bool
    feedback: str
    details: Dict[str, Any]


class TaskCompletionGrader:
    """Evaluates task completion"""
    
    def __init__(self, required_completion: float = 100.0):
        self.required_completion = required_completion
    
    def grade(self, env) -> GradeResult:
        """Grade task completion"""
        completed_tasks = sum(1 for t in env.tasks if t.completion >= 1.0)
        total_tasks = len(env.tasks)
        completion_rate = (completed_tasks / total_tasks) * 100
        
        passed = completion_rate >= self.required_completion
        
        if passed:
            feedback = f"✅ Excellent! All {total_tasks} tasks completed."
        else:
            feedback = f"❌ Only {completed_tasks}/{total_tasks} tasks completed ({completion_rate:.1f}%)."
        
        return GradeResult(
            score=completion_rate,
            passed=passed,
            feedback=feedback,
            details={
                "completed_tasks": completed_tasks,
                "total_tasks": total_tasks,
                "completion_rate": completion_rate
            }
        )


class BudgetEfficiencyGrader:
    """Evaluates budget management"""
    
    def __init__(self, max_budget_overrun: float = 10.0):
        self.max_budget_overrun = max_budget_overrun
    
    def grade(self, env) -> GradeResult:
        """Grade budget efficiency"""
        budget_used_pct = (env.total_cost / env.initial_budget) * 100
        overrun = max(0, budget_used_pct - 100)
        
        # Score based on budget usage
        if budget_used_pct <= 80:
            score = 100
            tier = "Excellent"
        elif budget_used_pct <= 95:
            score = 90
            tier = "Good"
        elif budget_used_pct <= 100:
            score = 80
            tier = "Acceptable"
        elif budget_used_pct <= 110:
            score = 60
            tier = "Over Budget"
        else:
            score = max(0, 100 - (budget_used_pct - 100) * 2)
            tier = "Significantly Over Budget"
        
        passed = overrun <= self.max_budget_overrun
        
        feedback = f"{tier}: Used {budget_used_pct:.1f}% of budget (${env.total_cost:,.0f} / ${env.initial_budget:,.0f})"
        
        return GradeResult(
            score=score,
            passed=passed,
            feedback=feedback,
            details={
                "budget_used_pct": budget_used_pct,
                "total_cost": env.total_cost,
                "initial_budget": env.initial_budget,
                "overrun_pct": overrun
            }
        )


class TimeEfficiencyGrader:
    """Evaluates time management"""
    
    def __init__(self, max_delay_pct: float = 20.0):
        self.max_delay_pct = max_delay_pct
    
    def grade(self, env) -> GradeResult:
        """Grade time efficiency"""
        estimated_days = sum(t.estimated_days for t in env.tasks)
        actual_days = env.days_elapsed
        time_used_pct = (actual_days / estimated_days) * 100
        
        # Score based on time usage
        if time_used_pct <= 90:
            score = 100
            tier = "Ahead of Schedule"
        elif time_used_pct <= 100:
            score = 90
            tier = "On Schedule"
        elif time_used_pct <= 110:
            score = 75
            tier = "Slightly Delayed"
        elif time_used_pct <= 120:
            score = 60
            tier = "Delayed"
        else:
            score = max(0, 100 - (time_used_pct - 100))
            tier = "Significantly Delayed"
        
        delay_pct = max(0, time_used_pct - 100)
        passed = delay_pct <= self.max_delay_pct
        
        feedback = f"{tier}: Took {actual_days} days (estimated {estimated_days} days, {time_used_pct:.1f}%)"
        
        return GradeResult(
            score=score,
            passed=passed,
            feedback=feedback,
            details={
                "actual_days": actual_days,
                "estimated_days": estimated_days,
                "time_used_pct": time_used_pct,
                "delay_pct": delay_pct
            }
        )


class QualityGrader:
    """Evaluates work quality"""
    
    def __init__(self, min_quality: float = 80.0):
        self.min_quality = min_quality
    
    def grade(self, env) -> GradeResult:
        """Grade quality"""
        quality_scores = [t.quality_score for t in env.tasks]
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # Score is the average quality
        score = avg_quality
        passed = avg_quality >= self.min_quality
        
        if avg_quality >= 95:
            tier = "Exceptional"
        elif avg_quality >= 90:
            tier = "Excellent"
        elif avg_quality >= 85:
            tier = "Very Good"
        elif avg_quality >= 80:
            tier = "Good"
        elif avg_quality >= 70:
            tier = "Acceptable"
        else:
            tier = "Poor"
        
        feedback = f"{tier}: Average quality score {avg_quality:.1f}/100"
        
        return GradeResult(
            score=score,
            passed=passed,
            feedback=feedback,
            details={
                "average_quality": avg_quality,
                "min_quality": min(quality_scores) if quality_scores else 0,
                "max_quality": max(quality_scores) if quality_scores else 0,
                "quality_scores": quality_scores
            }
        )


class SafetyGrader:
    """Evaluates safety record"""
    
    def __init__(self, max_incidents: int = 2):
        self.max_incidents = max_incidents
    
    def grade(self, env) -> GradeResult:
        """Grade safety"""
        total_incidents = len(env.incidents)
        critical_incidents = sum(1 for i in env.incidents if i.severity == "high")
        
        # Score based on incidents
        if total_incidents == 0:
            score = 100
            tier = "Perfect Safety Record"
        elif critical_incidents == 0 and total_incidents <= 2:
            score = 90
            tier = "Excellent Safety Record"
        elif critical_incidents == 0 and total_incidents <= 4:
            score = 80
            tier = "Good Safety Record"
        elif critical_incidents <= 1:
            score = 70
            tier = "Acceptable Safety Record"
        else:
            score = max(0, 100 - (critical_incidents * 20 + total_incidents * 5))
            tier = "Poor Safety Record"
        
        passed = total_incidents <= self.max_incidents and critical_incidents == 0
        
        feedback = f"{tier}: {total_incidents} incidents ({critical_incidents} critical)"
        
        return GradeResult(
            score=score,
            passed=passed,
            feedback=feedback,
            details={
                "total_incidents": total_incidents,
                "critical_incidents": critical_incidents,
                "incidents": [
                    {
                        "day": i.day,
                        "type": i.type,
                        "severity": i.severity,
                        "description": i.description
                    }
                    for i in env.incidents
                ]
            }
        )


class ResourceUtilizationGrader:
    """Evaluates resource efficiency"""
    
    def __init__(self, min_utilization: float = 70.0):
        self.min_utilization = min_utilization
    
    def grade(self, env) -> GradeResult:
        """Grade resource utilization"""
        # Calculate worker utilization
        total_worker_days = sum(t.workers_assigned * t.days_worked for t in env.tasks)
        max_worker_days = 20 * env.days_elapsed  # 20 workers * days
        worker_utilization = (total_worker_days / max_worker_days * 100) if max_worker_days > 0 else 0
        
        # Materials usage (simplified)
        initial_materials = {"concrete": 500, "steel": 200, "wood": 300, "brick": 400, "glass": 100}
        total_initial = sum(initial_materials.values())
        total_remaining = sum(env.materials.values())
        material_utilization = ((total_initial - total_remaining) / total_initial * 100) if total_initial > 0 else 0
        
        # Average utilization
        avg_utilization = (worker_utilization + material_utilization) / 2
        
        score = min(100, avg_utilization)
        passed = avg_utilization >= self.min_utilization
        
        if avg_utilization >= 85:
            tier = "Excellent Utilization"
        elif avg_utilization >= 75:
            tier = "Good Utilization"
        elif avg_utilization >= 65:
            tier = "Acceptable Utilization"
        else:
            tier = "Poor Utilization"
        
        feedback = f"{tier}: {avg_utilization:.1f}% overall (Workers: {worker_utilization:.1f}%, Materials: {material_utilization:.1f}%)"
        
        return GradeResult(
            score=score,
            passed=passed,
            feedback=feedback,
            details={
                "worker_utilization": worker_utilization,
                "material_utilization": material_utilization,
                "average_utilization": avg_utilization
            }
        )


class CompositeGrader:
    """Combines multiple graders for overall evaluation"""
    
    def __init__(self):
        self.graders = {
            "Task Completion": TaskCompletionGrader(),
            "Budget Efficiency": BudgetEfficiencyGrader(),
            "Time Efficiency": TimeEfficiencyGrader(),
            "Quality": QualityGrader(),
            "Safety": SafetyGrader(),
            "Resource Utilization": ResourceUtilizationGrader()
        }
    
    def grade(self, env) -> Dict[str, GradeResult]:
        """Run all graders and return results"""
        results = {}
        
        for name, grader in self.graders.items():
            results[name] = grader.grade(env)
        
        return results
    
    def calculate_overall_score(self, results: Dict[str, GradeResult]) -> float:
        """Calculate weighted overall score"""
        weights = {
            "Task Completion": 0.30,
            "Budget Efficiency": 0.20,
            "Time Efficiency": 0.15,
            "Quality": 0.20,
            "Safety": 0.10,
            "Resource Utilization": 0.05
        }
        
        overall = sum(results[name].score * weights[name] for name in weights)
        return overall
    
    def generate_report(self, env) -> str:
        """Generate comprehensive grading report"""
        results = self.grade(env)
        overall = self.calculate_overall_score(results)
        
        report = "="*80 + "\n"
        report += "PEAKY BUILDERS - PERFORMANCE EVALUATION REPORT\n"
        report += "="*80 + "\n\n"
        
        report += f"Overall Score: {overall:.1f}/100\n\n"
        
        report += "-"*80 + "\n"
        report += "DETAILED GRADES:\n"
        report += "-"*80 + "\n\n"
        
        for name, result in results.items():
            status = "✅ PASS" if result.passed else "❌ FAIL"
            report += f"{name}:\n"
            report += f"  Score: {result.score:.1f}/100 [{status}]\n"
            report += f"  {result.feedback}\n\n"
        
        report += "-"*80 + "\n"
        report += "PROJECT SUMMARY:\n"
        report += "-"*80 + "\n"
        report += f"  Completion: {env.completion_percentage:.1f}%\n"
        report += f"  Days Elapsed: {env.days_elapsed}\n"
        report += f"  Budget Used: ${env.total_cost:,.0f} / ${env.initial_budget:,.0f}\n"
        report += f"  Total Reward: {env.episode_reward:.2f}\n"
        report += f"  Incidents: {len(env.incidents)}\n"
        
        report += "\n" + "="*80 + "\n"
        
        return report


# Example usage
if __name__ == "__main__":
    from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority
    import random
    
    # Create and run environment
    env = PeakyBuildersEnv(difficulty="medium")
    env.reset()
    
    # Run random agent for 20 steps
    for _ in range(20):
        available_tasks = [t for t in env.tasks if t.status.value != "completed"]
        if not available_tasks:
            break
        
        task = random.choice(available_tasks)
        action = BuildAction(
            task_id=task.id,
            workers_assigned=min(task.required_workers, env.workers_available),
            material_type=list(task.materials_needed.keys())[0] if task.materials_needed else "concrete",
            quantity=10,
            priority=Priority.MEDIUM
        )
        
        obs, reward, done, info = env.step(action)
        if done:
            break
    
    # Grade the episode
    grader = CompositeGrader()
    report = grader.generate_report(env)
    print(report)
