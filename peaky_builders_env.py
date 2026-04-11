"""
Peaky Builders - Construction Site RL Environment
OpenEnv-compliant reinforcement learning environment for construction management.

For Meta PyTorch OpenEnv Hackathon x SST 2026
"""

import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import numpy as np
from enum import Enum


class TaskStatus(str, Enum):
    """Status of construction tasks"""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class Weather(str, Enum):
    """Weather conditions affecting construction"""
    SUNNY = "sunny"
    RAINY = "rainy"
    STORMY = "stormy"


class Priority(str, Enum):
    """Task priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Task:
    """Construction task representation"""
    id: str
    name: str
    status: TaskStatus = TaskStatus.NOT_STARTED
    completion: float = 0.0
    dependencies: List[str] = field(default_factory=list)
    required_workers: int = 5
    estimated_days: int = 10
    materials_needed: Dict[str, int] = field(default_factory=dict)
    quality_score: float = 100.0
    workers_assigned: int = 0
    days_worked: int = 0


@dataclass
class BuildAction:
    """Action space for the environment"""
    task_id: str
    workers_assigned: int
    material_type: str
    quantity: int
    priority: Priority = Priority.MEDIUM


@dataclass
class Incident:
    """Safety or other incidents during construction"""
    day: int
    type: str
    severity: str
    description: str
    cost_impact: float = 0.0


class PeakyBuildersEnv:
    """
    OpenEnv-compliant Construction Site RL Environment
    
    State Space:
        - Project status (completion %, budget, days, quality)
        - Task list with dependencies and progress
        - Available resources (workers, materials, equipment)
        - Weather conditions
        - Incidents log
        
    Action Space:
        - Select task to work on
        - Allocate workers (0-20)
        - Use materials
        - Set priority level
        
    Reward Function:
        - Completion progress: +100 per task completed
        - Budget efficiency: -10 per % over budget
        - Time efficiency: -5 per day over schedule
        - Quality bonus: +20 per quality point above 80
        - Safety penalty: -50 per incident
        - Resource optimization: +15 for efficient usage
    """
    
    def __init__(
        self,
        project_type: str = "residential",
        difficulty: str = "medium",
        budget: float = 500000,
        max_days: int = 100,
        random_events: bool = True
    ):
        """
        Initialize the construction environment
        
        Args:
            project_type: Type of project (residential, commercial, infrastructure)
            difficulty: Difficulty level (easy, medium, hard)
            budget: Total project budget
            max_days: Maximum days allowed
            random_events: Enable random events (weather, incidents)
        """
        self.project_type = project_type
        self.difficulty = difficulty
        self.initial_budget = budget
        self.max_days = max_days
        self.random_events_enabled = random_events
        
        # Difficulty multipliers
        self.difficulty_params = {
            "easy": {"budget_mult": 1.2, "time_mult": 1.3, "event_prob": 0.05},
            "medium": {"budget_mult": 1.0, "time_mult": 1.0, "event_prob": 0.15},
            "hard": {"budget_mult": 0.8, "time_mult": 0.85, "event_prob": 0.25}
        }
        
        self.params = self.difficulty_params.get(difficulty, self.difficulty_params["medium"])
        
        # State variables
        self.state = None
        self.reset()
        
    def reset(self) -> Dict[str, Any]:
        """Reset environment to initial state"""
        
        # Initialize project status
        self.days_elapsed = 0
        self.budget_remaining = self.initial_budget
        self.total_cost = 0
        self.quality_score = 100.0
        self.completion_percentage = 0.0
        
        # Initialize tasks based on project type
        self.tasks = self._create_tasks()
        
        # Initialize resources
        self.workers_available = 20
        self.materials = {
            "concrete": 500,
            "steel": 200,
            "wood": 300,
            "brick": 400,
            "glass": 100
        }
        self.equipment = {
            "excavator": 2,
            "crane": 1,
            "mixer": 3,
            "drill": 5
        }
        
        # Initialize environment conditions
        self.weather = Weather.SUNNY
        self.incidents = []
        
        # Tracking
        self.episode_reward = 0
        self.actions_taken = []
        
        return self._get_observation()
    
    def _create_tasks(self) -> List[Task]:
        """Create task list based on project type"""
        
        if self.project_type == "residential":
            tasks = [
                Task(
                    id="site_prep",
                    name="Site Preparation",
                    estimated_days=5,
                    required_workers=8,
                    materials_needed={"equipment": 2},
                    dependencies=[]
                ),
                Task(
                    id="foundation",
                    name="Foundation",
                    estimated_days=10,
                    required_workers=10,
                    materials_needed={"concrete": 200, "steel": 50},
                    dependencies=["site_prep"]
                ),
                Task(
                    id="framing",
                    name="Framing",
                    estimated_days=15,
                    required_workers=12,
                    materials_needed={"wood": 150, "steel": 30},
                    dependencies=["foundation"]
                ),
                Task(
                    id="roofing",
                    name="Roofing",
                    estimated_days=8,
                    required_workers=6,
                    materials_needed={"wood": 50, "brick": 100},
                    dependencies=["framing"]
                ),
                Task(
                    id="electrical",
                    name="Electrical Work",
                    estimated_days=7,
                    required_workers=4,
                    materials_needed={},
                    dependencies=["framing"]
                ),
                Task(
                    id="plumbing",
                    name="Plumbing",
                    estimated_days=7,
                    required_workers=4,
                    materials_needed={"steel": 20},
                    dependencies=["framing"]
                ),
                Task(
                    id="interior",
                    name="Interior Finishing",
                    estimated_days=12,
                    required_workers=8,
                    materials_needed={"wood": 80, "glass": 50},
                    dependencies=["electrical", "plumbing", "roofing"]
                ),
                Task(
                    id="exterior",
                    name="Exterior Finishing",
                    estimated_days=10,
                    required_workers=6,
                    materials_needed={"brick": 200, "glass": 40},
                    dependencies=["roofing"]
                )
            ]
        elif self.project_type == "commercial":
            tasks = [
                Task(id="site_prep", name="Site Prep", estimated_days=7, required_workers=10, dependencies=[]),
                Task(id="foundation", name="Foundation", estimated_days=15, required_workers=15, materials_needed={"concrete": 400, "steel": 100}, dependencies=["site_prep"]),
                Task(id="structure", name="Steel Structure", estimated_days=20, required_workers=20, materials_needed={"steel": 300}, dependencies=["foundation"]),
                Task(id="facade", name="Facade", estimated_days=15, required_workers=12, materials_needed={"glass": 200, "steel": 50}, dependencies=["structure"]),
                Task(id="mep", name="MEP Systems", estimated_days=18, required_workers=10, dependencies=["structure"]),
                Task(id="interior", name="Interior", estimated_days=20, required_workers=15, materials_needed={"wood": 200, "glass": 100}, dependencies=["mep", "facade"])
            ]
        else:  # infrastructure
            tasks = [
                Task(id="survey", name="Land Survey", estimated_days=5, required_workers=5, dependencies=[]),
                Task(id="earthwork", name="Earthwork", estimated_days=20, required_workers=20, dependencies=["survey"]),
                Task(id="foundation", name="Foundation", estimated_days=25, required_workers=18, materials_needed={"concrete": 600, "steel": 200}, dependencies=["earthwork"]),
                Task(id="structure", name="Main Structure", estimated_days=40, required_workers=25, materials_needed={"concrete": 800, "steel": 400}, dependencies=["foundation"]),
                Task(id="finishing", name="Finishing", estimated_days=15, required_workers=12, dependencies=["structure"])
            ]
        
        return tasks
    
    def step(self, action: BuildAction) -> Tuple[Dict, float, bool, Dict]:
        """
        Execute one step in the environment
        
        Args:
            action: BuildAction specifying task, workers, materials
            
        Returns:
            observation: Current state
            reward: Reward for this action
            done: Whether episode is complete
            info: Additional information
        """
        
        # Record action
        self.actions_taken.append(action)
        
        # Initialize step reward
        step_reward = 0
        info = {"action_result": "success", "messages": []}
        
        # Find the task
        task = next((t for t in self.tasks if t.id == action.task_id), None)
        
        if task is None:
            info["action_result"] = "invalid_task"
            info["messages"].append(f"Task {action.task_id} not found")
            return self._get_observation(), -10, False, info
        
        # Check if task dependencies are met
        if not self._check_dependencies(task):
            info["action_result"] = "blocked"
            info["messages"].append(f"Task {task.id} dependencies not met")
            task.status = TaskStatus.BLOCKED
            return self._get_observation(), -5, False, info
        
        # Check resource availability
        if action.workers_assigned > self.workers_available:
            info["action_result"] = "insufficient_workers"
            info["messages"].append(f"Insufficient workers: need {action.workers_assigned}, have {self.workers_available}")
            return self._get_observation(), -5, False, info
        
        # Check materials
        if action.material_type in task.materials_needed:
            needed = task.materials_needed.get(action.material_type, 0)
            available = self.materials.get(action.material_type, 0)
            if action.quantity > available:
                info["action_result"] = "insufficient_materials"
                info["messages"].append(f"Insufficient {action.material_type}")
                return self._get_observation(), -5, False, info
        
        # Update task status
        if task.status == TaskStatus.NOT_STARTED:
            task.status = TaskStatus.IN_PROGRESS
        
        # Allocate resources
        task.workers_assigned = action.workers_assigned
        self.workers_available -= action.workers_assigned
        
        # Use materials
        if action.material_type in self.materials:
            self.materials[action.material_type] -= action.quantity
            material_cost = action.quantity * self._get_material_cost(action.material_type)
            self.budget_remaining -= material_cost
            self.total_cost += material_cost
        
        # Calculate work done (affected by workers, weather, quality)
        base_progress = (action.workers_assigned / task.required_workers) * 0.1
        
        # Weather impact
        weather_multiplier = {
            Weather.SUNNY: 1.0,
            Weather.RAINY: 0.7,
            Weather.STORMY: 0.3
        }
        progress = base_progress * weather_multiplier[self.weather]
        
        # Quality impact based on rush vs careful work
        if action.workers_assigned > task.required_workers * 1.5:
            # Rushing reduces quality
            quality_impact = -2
            progress *= 1.2
        elif action.workers_assigned < task.required_workers * 0.8:
            # Too few workers, slower but better quality
            quality_impact = +1
            progress *= 0.9
        else:
            quality_impact = 0
        
        task.quality_score = max(0, min(100, task.quality_score + quality_impact))
        task.completion = min(1.0, task.completion + progress)
        task.days_worked += 1
        
        # Task completion
        if task.completion >= 1.0:
            task.status = TaskStatus.COMPLETED
            task.completion = 1.0
            step_reward += 100  # Completion bonus
            
            # Quality bonus
            if task.quality_score >= 90:
                step_reward += 30
            elif task.quality_score >= 80:
                step_reward += 15
            
            # Return workers
            self.workers_available += task.workers_assigned
            task.workers_assigned = 0
            
            info["messages"].append(f"Task {task.name} completed!")
        
        # Advance day
        self.days_elapsed += 1
        
        # Daily costs
        daily_cost = self._calculate_daily_cost(action.workers_assigned)
        self.budget_remaining -= daily_cost
        self.total_cost += daily_cost
        
        # Budget penalty
        if self.budget_remaining < 0:
            step_reward -= abs(self.budget_remaining) * 0.01
        
        # Time penalty
        if self.days_elapsed > self.max_days * 0.8:
            step_reward -= 5
        
        # Random events
        if self.random_events_enabled:
            self._handle_random_events(info)
        
        # Update weather
        self._update_weather()
        
        # Calculate completion percentage
        self._update_completion()
        
        # Check termination conditions
        done = self._check_termination(info)
        
        # Episode end bonuses/penalties
        if done:
            step_reward += self._calculate_final_reward(info)
        
        self.episode_reward += step_reward
        
        return self._get_observation(), step_reward, done, info
    
    def _check_dependencies(self, task: Task) -> bool:
        """Check if task dependencies are satisfied"""
        for dep_id in task.dependencies:
            dep_task = next((t for t in self.tasks if t.id == dep_id), None)
            if dep_task is None or dep_task.status != TaskStatus.COMPLETED:
                return False
        return True
    
    def _get_material_cost(self, material: str) -> float:
        """Get cost per unit of material"""
        costs = {
            "concrete": 150,
            "steel": 500,
            "wood": 80,
            "brick": 50,
            "glass": 200
        }
        return costs.get(material, 100)
    
    def _calculate_daily_cost(self, workers: int) -> float:
        """Calculate daily operational costs"""
        worker_cost = workers * 200  # $200 per worker per day
        overhead = 500  # Daily overhead
        equipment_cost = len([e for e in self.equipment.values() if e > 0]) * 100
        return worker_cost + overhead + equipment_cost
    
    def _update_weather(self):
        """Update weather with some randomness"""
        if random.random() < 0.2:  # 20% chance of weather change
            weathers = list(Weather)
            self.weather = random.choice(weathers)
    
    def _handle_random_events(self, info: Dict):
        """Handle random events during construction"""
        event_prob = self.params["event_prob"]
        
        if random.random() < event_prob:
            event_types = [
                ("material_delay", "Material Delivery Delayed", -5000, "medium"),
                ("equipment_breakdown", "Equipment Breakdown", -3000, "low"),
                ("worker_shortage", "Worker Called In Sick", -1000, "low"),
                ("safety_incident", "Minor Safety Incident", -10000, "high"),
                ("inspection_pass", "Inspection Passed Early", +2000, "low")
            ]
            
            event = random.choice(event_types)
            incident = Incident(
                day=self.days_elapsed,
                type=event[0],
                description=event[1],
                cost_impact=event[2],
                severity=event[3]
            )
            
            self.incidents.append(incident)
            self.budget_remaining += event[2]
            self.total_cost -= event[2]
            
            info["messages"].append(f"Event: {event[1]} (${event[2]:+,})")
            
            # Additional effects
            if event[0] == "worker_shortage":
                self.workers_available = max(10, self.workers_available - 3)
            elif event[0] == "safety_incident":
                self.quality_score = max(0, self.quality_score - 5)
    
    def _update_completion(self):
        """Update overall project completion percentage"""
        total_tasks = len(self.tasks)
        completed_tasks = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        partial_completion = sum(t.completion for t in self.tasks if t.status == TaskStatus.IN_PROGRESS)
        
        self.completion_percentage = ((completed_tasks + partial_completion) / total_tasks) * 100
    
    def _check_termination(self, info: Dict) -> bool:
        """Check if episode should terminate"""
        
        # Success: All tasks completed
        if all(t.status == TaskStatus.COMPLETED for t in self.tasks):
            info["termination_reason"] = "success"
            return True
        
        # Failure: Budget exhausted
        if self.budget_remaining < -50000:
            info["termination_reason"] = "budget_exceeded"
            return True
        
        # Failure: Time exceeded
        if self.days_elapsed >= self.max_days:
            info["termination_reason"] = "time_exceeded"
            return True
        
        # Failure: Too many safety incidents
        critical_incidents = sum(1 for i in self.incidents if i.severity == "high")
        if critical_incidents >= 3:
            info["termination_reason"] = "safety_violations"
            return True
        
        return False
    
    def _calculate_final_reward(self, info: Dict) -> float:
        """Calculate bonus/penalty at episode end"""
        final_reward = 0
        
        if info["termination_reason"] == "success":
            # Success bonuses
            final_reward += 500  # Base completion bonus
            
            # Budget efficiency bonus
            budget_used_pct = (self.total_cost / self.initial_budget) * 100
            if budget_used_pct < 80:
                final_reward += 200
            elif budget_used_pct < 95:
                final_reward += 100
            
            # Time efficiency bonus
            estimated_days = sum(t.estimated_days for t in self.tasks)
            if self.days_elapsed < estimated_days * 0.9:
                final_reward += 150
            elif self.days_elapsed < estimated_days:
                final_reward += 75
            
            # Quality bonus
            avg_quality = np.mean([t.quality_score for t in self.tasks])
            if avg_quality >= 90:
                final_reward += 200
            elif avg_quality >= 80:
                final_reward += 100
            
        else:
            # Failure penalties
            penalties = {
                "budget_exceeded": -300,
                "time_exceeded": -250,
                "safety_violations": -500
            }
            final_reward += penalties.get(info["termination_reason"], -200)
        
        return final_reward
    
    def _get_observation(self) -> Dict[str, Any]:
        """Get current state observation"""
        return {
            "project_status": {
                "completion_percentage": self.completion_percentage,
                "days_elapsed": self.days_elapsed,
                "budget_remaining": self.budget_remaining,
                "budget_used_percentage": (self.total_cost / self.initial_budget) * 100,
                "quality_score": self.quality_score
            },
            "tasks": [
                {
                    "id": t.id,
                    "name": t.name,
                    "status": t.status.value,
                    "completion": t.completion,
                    "dependencies": t.dependencies,
                    "required_workers": t.required_workers,
                    "estimated_days": t.estimated_days,
                    "quality_score": t.quality_score,
                    "workers_assigned": t.workers_assigned,
                    "days_worked": t.days_worked
                }
                for t in self.tasks
            ],
            "resources": {
                "workers_available": self.workers_available,
                "materials": self.materials.copy(),
                "equipment": self.equipment.copy()
            },
            "weather": self.weather.value,
            "incidents": [
                {
                    "day": i.day,
                    "type": i.type,
                    "severity": i.severity,
                    "description": i.description,
                    "cost_impact": i.cost_impact
                }
                for i in self.incidents
            ],
            "max_days": self.max_days,
            "difficulty": self.difficulty,
            "project_type": self.project_type
        }
    
    def state(self) -> Dict[str, Any]:
        """OpenEnv state method"""
        return self._get_observation()
    
    def render(self, mode='human'):
        """Render the environment state"""
        obs = self._get_observation()
        
        print("\n" + "="*80)
        print(f"PEAKY BUILDERS - {self.project_type.upper()} PROJECT")
        print("="*80)
        print(f"Day {self.days_elapsed}/{self.max_days} | "
              f"Completion: {self.completion_percentage:.1f}% | "
              f"Budget: ${self.budget_remaining:,.0f} | "
              f"Weather: {self.weather.value}")
        print("-"*80)
        
        print("\nTASKS:")
        for task in self.tasks:
            status_icon = {
                TaskStatus.NOT_STARTED: "⭕",
                TaskStatus.IN_PROGRESS: "🔄",
                TaskStatus.COMPLETED: "✅",
                TaskStatus.BLOCKED: "🚫"
            }
            print(f"  {status_icon[task.status]} {task.name:20} "
                  f"[{task.completion*100:3.0f}%] "
                  f"Workers: {task.workers_assigned}/{task.required_workers} "
                  f"Quality: {task.quality_score:.0f}")
        
        print(f"\nRESOURCES:")
        print(f"  Workers: {self.workers_available}/20")
        print(f"  Materials: {self.materials}")
        
        if self.incidents:
            print(f"\nRECENT INCIDENTS: {len(self.incidents)}")
            for inc in self.incidents[-3:]:
                print(f"  Day {inc.day}: {inc.description} (${inc.cost_impact:+,})")
        
        print("="*80 + "\n")


# Example usage
if __name__ == "__main__":
    env = PeakyBuildersEnv(difficulty="medium")
    obs = env.reset()
    env.render()
    
    done = False
    total_reward = 0
    
    while not done and total_reward > -1000:
        # Simple random agent
        available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED]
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
        total_reward += reward
        
        if env.days_elapsed % 10 == 0:
            env.render()
    
    print(f"\n🏁 Episode finished!")
    print(f"Total Reward: {total_reward:.2f}")
    print(f"Completion: {env.completion_percentage:.1f}%")
    print(f"Days: {env.days_elapsed}/{env.max_days}")
    print(f"Budget Remaining: ${env.budget_remaining:,.0f}")
