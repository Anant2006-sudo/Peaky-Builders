import argparse
import json
import os
import sys
import requests
from typing import Optional

print("Restarting...")

from env.environment import CodeReviewEnv
from env.models import Action, ReviewComment, IssueSeverity


SYSTEM_PROMPT = """You are an expert code reviewer. Your job is to carefully review code and identify bugs, security issues, and other problems.

When reviewing, respond ONLY with a valid JSON object matching this exact schema:
{
  "comments": [
    {
      "line": <int>,
      "severity": "<critical|high|medium|low|info>",
      "message": "<explanation of the issue>",
      "suggestion": "<optional suggested fix>"
    }
  ],
  "overall_verdict": "<approve|request_changes|comment>",
  "summary": "<1-2 sentence summary of your review>"
}
"""


def build_user_prompt(obs) -> str:
    return f"""Please review the following {obs.language} code.

Task: {obs.task_description}
{f'Context: {obs.context}' if obs.context else ''}

```{obs.language}
{obs.code_snippet}
```
"""


def call_llm(prompt):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.getenv('NVIDIA_API_KEY')}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "meta/llama3-70b-instruct",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }

    try:
        print("Calling API...")

        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=10
       )

        print("API response received")

    except Exception as e:
        print("API ERROR:", e)
        return "ERROR"

    return response.json()["choices"][0]["message"]["content"]


def run_episode(task_name: str, code: str, seed: Optional[int] = 42) -> dict:
    env = CodeReviewEnv(task_name=task_name, seed=seed)
    obs = env.reset()

    print(f"\n{'='*60}")
    print(f"Task: {task_name.upper()}")
    print(f"{'='*60}")

    prompt = f"""
You are an expert code reviewer.

Task: {task_name}

Review this code:
{code}

Give a score based on:
- correctness
- readability
- formatting

IMPORTANT:
Return ONLY valid JSON. No explanation.

Example:
{{"task": "easy", "score": 0.85}}
"""

    raw = call_llm(prompt)
    print("RAW RESPONSE:", raw)

    try:
        data = json.loads(raw)
    except:
        import re
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            data = json.loads(match.group())
        else:
            print("❌ JSON parse failed:", raw)
            return {"task": task_name, "score": 0}

    return data
        
    try:
        action = Action(
            comments=[
                ReviewComment(
                    line=c["line"],
                    severity=IssueSeverity(c["severity"]),
                    message=c["message"],
                    suggestion=c.get("suggestion"),
                )
                for c in data.get("comments", [])
            ],
            overall_verdict=data["overall_verdict"],
            summary=data["summary"],
        )
    except Exception as e:
        print("Format error:", e)
        return {"task": task_name, "score": 0}

    obs, reward, done, info = env.step(action)

    print(f"Score: {reward.value}")

    return {
        "task": task_name,
        "score": reward.value,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["easy", "medium", "hard"], default="easy")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    if "NVIDIA_API_KEY" not in os.environ:
        print("Set NVIDIA_API_KEY")
        sys.exit(1)

    tasks = ["easy"]

    for task in tasks:
        run_episode(task)


if __name__ == "__main__":
    main()
        