---
title: Peaky Builders
emoji: 🚀
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: "4.0.0"
app_file: app.py
pinned: false
---

# CodeReviewEnv — OpenEnv Hackathon Submission

An OpenEnv-compliant environment where an AI agent performs code reviews on
Python snippets, identifying bugs, security vulnerabilities, and logic errors.

---

## Motivation

Code review is a real, high-value task that developers perform daily.
Automating it well requires understanding code semantics, security principles,
and the ability to communicate findings clearly. This environment provides a
structured, gradable benchmark for AI code review agents.

---

## Environment description

The agent receives a Python code snippet with a description of what it should do.
It must submit a structured review identifying line-specific issues, labelling
each by severity, and returning an overall verdict.

**Observation space**

| Field            | Type            | Description                                 |
|------------------|-----------------|---------------------------------------------|
| `code_snippet`   | `str`           | The code to review                          |
| `language`       | `str`           | Programming language (`python`)             |
| `task_description` | `str`         | What the code is meant to do                |
| `context`        | `str` (opt)     | Codebase context                            |
| `step`           | `int`           | Current step number                         |
| `max_steps`      | `int`           | Max steps per episode (always 1)            |
| `feedback`       | `str` (opt)     | Feedback from previous action               |

**Action space**

```json
{
  "comments": [
    {
      "line": 8,
      "severity": "critical",
      "message": "SQL injection via f-string",
      "suggestion": "Use parameterized queries: cursor.execute(q, (username, password))"
    }
  ],
  "overall_verdict": "request_changes",
  "summary": "Found 2 critical security issues and 1 logic error."
}
```

Severity values: `critical | high | medium | low | info`
Verdict values: `approve | request_changes | comment`

**Reward function**

Reward is in [0, 1] with partial credit throughout the episode:

| Component           | Weight | Description                                    |
|---------------------|--------|------------------------------------------------|
| Bugs found          | 40 %   | True positives / total bugs                    |
| False positive penalty | 15 % | –0.1 per false positive (capped at –0.3)      |
| Severity accuracy   | 25 %   | Exact match = 1.0, off-by-one = 0.5, else 0   |
| Verdict correct     | 20 %   | Correct overall verdict                        |
| Keyword bonus       | up to 10 % | Meaningful, on-target comment language    |

---

## Tasks

| Task   | Difficulty | Description                                    | Expected score (gpt-4o-mini) |
|--------|------------|------------------------------------------------|------------------------------|
| easy   | Easy       | Divide-by-zero in a grade calculator           | ~0.82                        |
| medium | Medium     | SQL injection + plaintext passwords in auth    | ~0.61                        |
| hard   | Hard       | Race conditions in async rate limiter          | ~0.44                        |

---

## Setup & usage

### Local

```bash
git clone <your-repo>
cd openenv-code-review
pip install -r requirements.txt

export OPENAI_API_KEY=sk-...
python inference.py --all
```

### Docker

```bash
docker build -t code-review-env .
docker run -e OPENAI_API_KEY=sk-... code-review-env python inference.py --all
```

### Python API

```python
from env import CodeReviewEnv, Action, ReviewComment, IssueSeverity

env = CodeReviewEnv(task_name="medium")
obs = env.reset()
print(obs.code_snippet)

action = Action(
    comments=[
        ReviewComment(line=8, severity=IssueSeverity.CRITICAL,
                      message="SQL injection via f-string query")
    ],
    overall_verdict="request_changes",
    summary="Critical security issues found."
)

obs, reward, done, info = env.step(action)
print(f"Score: {reward.value:.3f}")
print(reward.explanation)
```

---

## Baseline scores

Obtained with `gpt-4o-mini`, temperature 0.1, seed 42:

| Task   | Score |
|--------|-------|
| easy   | 0.82  |
| medium | 0.61  |
| hard   | 0.44  |
| **avg**| **0.62** |

---

## Hugging Face deployment

This repo deploys as a Docker Space tagged with `openenv`.

1. Push to a HF Space repo with `sdk: docker` in `README.md` metadata
2. Set `OPENAI_API_KEY` in Space secrets
3. The container starts, validates the environment, and is ready for inference

---

## File structure

```
openenv-code-review/
├── env/
│   ├── __init__.py          # Public exports
│   ├── environment.py       # CodeReviewEnv (step/reset/state)
│   └── models.py            # Pydantic typed models
├── tasks/
│   ├── easy.json            # Task + ground truth
│   ├── medium.json
│   └── hard.json
├── inference.py             # Baseline agent script
├── openenv.yaml             # OpenEnv metadata
├── requirements.txt
├── Dockerfile
└── README.md
```
