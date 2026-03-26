from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from enum import Enum


class IssueSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ReviewComment(BaseModel):
    line: int = Field(..., description="Line number the comment refers to")
    severity: IssueSeverity
    message: str = Field(..., description="Explanation of the issue")
    suggestion: Optional[str] = Field(None, description="Suggested fix")


class Action(BaseModel):
    """Agent action: submit a code review."""
    comments: List[ReviewComment] = Field(
        default_factory=list,
        description="List of review comments on specific lines"
    )
    overall_verdict: Literal["approve", "request_changes", "comment"] = Field(
        ..., description="Overall review decision"
    )
    summary: str = Field(..., description="Short summary of the review")


class Observation(BaseModel):
    """What the agent sees each step."""
    code_snippet: str = Field(..., description="The code to review")
    language: str = Field(..., description="Programming language")
    task_description: str = Field(..., description="What the code is supposed to do")
    context: Optional[str] = Field(None, description="Additional context about the codebase")
    step: int = Field(..., description="Current step number")
    max_steps: int = Field(..., description="Maximum allowed steps")
    feedback: Optional[str] = Field(None, description="Feedback from the previous action")


class Reward(BaseModel):
    """Reward signal with breakdown."""
    value: float = Field(..., ge=0.0, le=1.0, description="Reward in [0, 1]")
    bugs_found: float = Field(default=0.0, description="Score for finding real bugs")
    false_positives: float = Field(default=0.0, description="Penalty for false positives")
    severity_accuracy: float = Field(default=0.0, description="Score for correct severity labels")
    verdict_correct: float = Field(default=0.0, description="Score for correct overall verdict")
    explanation: str = Field(default="", description="Human-readable reward breakdown")
