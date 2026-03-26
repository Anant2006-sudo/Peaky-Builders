"""
CodeReviewEnv — OpenEnv-compliant environment for AI-powered code review.

The agent receives a code snippet and must identify bugs, security issues,
and style problems. It is rewarded for accurate, well-labelled findings.
"""

import json
import random
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

from env.models import Action, Observation, Reward, IssueSeverity


class CodeReviewEnv:
    """
    A real-world code review environment following the OpenEnv spec.

    step(action)  -> (Observation, Reward, done, info)
    reset()       -> Observation
    state()       -> dict  (current full state)
    """

    def __init__(self, task_name: str = "easy", seed: Optional[int] = None):
        self.task_name = task_name
        self.seed = seed
        self._rng = random.Random(seed)

        # Load task definition
        task_path = Path(__file__).parent.parent / "tasks" / f"{task_name}.json"
        with open(task_path) as f:
            self._task = json.load(f)

        self._step_count = 0
        self._max_steps = self._task.get("max_steps", 3)
        self._done = False
        self._last_feedback = None
        self._episode_rewards: list[float] = []

    # ------------------------------------------------------------------ #
    #  OpenEnv interface                                                   #
    # ------------------------------------------------------------------ #

    def reset(self) -> Observation:
        """Reset the environment and return the initial observation."""
        self._step_count = 0
        self._done = False
        self._last_feedback = None
        self._episode_rewards = []
        return self._make_observation()

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Dict[str, Any]]:
        """
        Process an agent action.

        Returns:
            observation: next observation (same snippet, with feedback)
            reward:      Reward pydantic model with value in [0, 1]
            done:        whether the episode is finished
            info:        extra diagnostic info
        """
        if self._done:
            raise RuntimeError("Episode is done. Call reset() first.")

        reward = self._grade(action)
        self._episode_rewards.append(reward.value)
        self._step_count += 1

        # Episode ends after one review submission (or max steps reached)
        self._done = True

        self._last_feedback = reward.explanation
        obs = self._make_observation()

        info = {
            "step": self._step_count,
            "task": self.task_name,
            "bugs_found_score": reward.bugs_found,
            "false_positive_penalty": reward.false_positives,
            "severity_score": reward.severity_accuracy,
            "verdict_score": reward.verdict_correct,
            "cumulative_reward": sum(self._episode_rewards),
        }

        return obs, reward, self._done, info

    def state(self) -> Dict[str, Any]:
        """Return the full current state of the environment."""
        return {
            "task_name": self.task_name,
            "step": self._step_count,
            "max_steps": self._max_steps,
            "done": self._done,
            "episode_rewards": list(self._episode_rewards),
            "task_description": self._task["description"],
            "language": self._task["language"],
        }

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                    #
    # ------------------------------------------------------------------ #

    def _make_observation(self) -> Observation:
        return Observation(
            code_snippet=self._task["code"],
            language=self._task["language"],
            task_description=self._task["description"],
            context=self._task.get("context"),
            step=self._step_count,
            max_steps=self._max_steps,
            feedback=self._last_feedback,
        )

    def _grade(self, action: Action) -> Reward:
        """
        Grade the agent's review against the ground-truth bug list.
        Partial credit is given throughout.
        """
        ground_truth = self._task["ground_truth"]
        gt_bugs: list[dict] = ground_truth["bugs"]  # list of {line, severity, keywords}
        expected_verdict: str = ground_truth["verdict"]

        # -- 1. Bug detection score ----------------------------------------
        found_lines = {c.line for c in action.comments}
        gt_lines = {b["line"] for b in gt_bugs}

        true_positives = found_lines & gt_lines
        false_positives = found_lines - gt_lines

        bugs_found_score = len(true_positives) / max(len(gt_lines), 1)
        fp_penalty = min(len(false_positives) * 0.1, 0.3)  # cap penalty at 0.3

        # -- 2. Severity accuracy ------------------------------------------
        severity_scores = []
        comment_by_line = {c.line: c for c in action.comments}
        for bug in gt_bugs:
            if bug["line"] in comment_by_line:
                agent_sev = comment_by_line[bug["line"]].severity
                expected_sev = IssueSeverity(bug["severity"])
                if agent_sev == expected_sev:
                    severity_scores.append(1.0)
                elif _severity_distance(agent_sev, expected_sev) == 1:
                    severity_scores.append(0.5)
                else:
                    severity_scores.append(0.0)

        severity_accuracy = sum(severity_scores) / max(len(gt_bugs), 1)

        # -- 3. Verdict correctness ----------------------------------------
        verdict_correct = 1.0 if action.overall_verdict == expected_verdict else 0.0

        # -- 4. Keyword quality bonus (light signal for meaningful messages) --
        keyword_bonus = 0.0
        for bug in gt_bugs:
            c = comment_by_line.get(bug["line"])
            if c:
                msg_lower = (c.message + " " + (c.suggestion or "")).lower()
                hits = sum(1 for kw in bug.get("keywords", []) if kw.lower() in msg_lower)
                keyword_bonus += hits / max(len(bug.get("keywords", [])), 1)
        keyword_bonus = (keyword_bonus / max(len(gt_bugs), 1)) * 0.1  # max 10% bonus

        # -- 5. Combine into final reward -----------------------------------
        raw = (
            bugs_found_score * 0.40
            + (bugs_found_score - fp_penalty) * 0.15
            + severity_accuracy * 0.25
            + verdict_correct * 0.20
            + keyword_bonus
        )
        final = max(0.0, min(1.0, raw))

        explanation = (
            f"Bugs found: {len(true_positives)}/{len(gt_lines)} (+{bugs_found_score:.2f}), "
            f"False positives: {len(false_positives)} (-{fp_penalty:.2f}), "
            f"Severity accuracy: {severity_accuracy:.2f}, "
            f"Verdict: {'correct' if verdict_correct else 'wrong'} ({expected_verdict}), "
            f"Keyword bonus: +{keyword_bonus:.2f} → total: {final:.3f}"
        )

        return Reward(
            value=final,
            bugs_found=bugs_found_score,
            false_positives=-fp_penalty,
            severity_accuracy=severity_accuracy,
            verdict_correct=verdict_correct,
            explanation=explanation,
        )


# ------------------------------------------------------------------ #
#  Severity distance helper                                           #
# ------------------------------------------------------------------ #

_SEV_ORDER = [
    IssueSeverity.INFO,
    IssueSeverity.LOW,
    IssueSeverity.MEDIUM,
    IssueSeverity.HIGH,
    IssueSeverity.CRITICAL,
]


def _severity_distance(a: IssueSeverity, b: IssueSeverity) -> int:
    return abs(_SEV_ORDER.index(a) - _SEV_ORDER.index(b))
