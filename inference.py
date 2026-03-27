import argparse
import json
import os
import sys
import requests
import re
from typing import Optional

print("🔄 Restarting...")

from env.environment import CodeReviewEnv


# ✅ Simple system prompt (8B friendly)
SYSTEM_PROMPT = "You are an expert code reviewer."


# ✅ LLM CALL (FIXED MODEL + TIMEOUT + LOGS)
def call_llm(prompt):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.getenv('NVIDIA_API_KEY')}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "meta/llama3-8b-instruct",  # ✅ FIXED (8B model)
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0,  # ✅ more stable JSON
        "max_tokens": 200
    }

    try:
        print("🚀 Calling API...")

        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=15
        )

        print("✅ API response received")

        if response.status_code != 200:
            print("❌ Bad response:", response.text)
            return "ERROR"

    except Exception as e:
        print("❌ API ERROR:", e)
        return "ERROR"

    return response.json()["choices"][0]["message"]["content"]


# ✅ MAIN FUNCTION
def run_episode(task_name: str, code: str, seed: Optional[int] = 42) -> dict:
    env = CodeReviewEnv(task_name=task_name, seed=seed)
    obs = env.reset()

    print(f"\n{'='*60}")
    print(f"Task: {task_name.upper()}")
    print(f"{'='*60}")

    # ✅ STRONG PROMPT (8B OPTIMIZED)
    prompt = f"""
You are an expert code reviewer.

Task: {task_name}

Review this code:
{code}

Give a score between 0 and 1.

STRICT RULES:
- Return ONLY JSON
- No explanation
- No markdown
- No extra text

FORMAT:
{{"task": "{task_name}", "score": 0.85}}
"""

    # ✅ CALL MODEL
    raw = call_llm(prompt)
    print("🧠 RAW RESPONSE:", raw)

    # ❌ If API failed
    if raw == "ERROR":
        return {"task": task_name, "score": 0.3}

    # ✅ PARSE JSON (ROBUST)
    try:
        data = json.loads(raw)
    except:
        match = re.search(r"\{.*?\}", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
            except:
                print("❌ JSON extraction failed")
                return {"task": task_name, "score": 0.3}
        else:
            print("❌ No JSON found in response")
            return {"task": task_name, "score": 0.3}

    print("✅ PARSED DATA:", data)

    # ✅ SAFE EXTRACTION
    try:
        score = float(data.get("score", 0.3))
    except:
        score = 0.3

    task = data.get("task", task_name)

    # Clamp score (safety)
    score = max(0.0, min(score, 1.0))

    return {
        "task": task,
        "score": score
    }


# ✅ CLI (optional testing)
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["easy", "medium", "hard"], default="easy")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    if "NVIDIA_API_KEY" not in os.environ:
        print("❌ Set NVIDIA_API_KEY")
        sys.exit(1)

    tasks = ["easy"] if not args.all else ["easy", "medium", "hard"]

    for task in tasks:
        result = run_episode(task, code="print('hello world')")
        print("RESULT:", result)


if __name__ == "__main__":
    main()