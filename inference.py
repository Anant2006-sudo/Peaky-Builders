import os
import json
import re
import requests
from typing import Optional

# =========================
# 🔑 API CALL
# =========================
def call_llm(prompt: str) -> str:
    url = "https://api.together.xyz/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.environ.get('NVIDIA_API_KEY')}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "meta-llama/Llama-3-8b-instruct",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        result = response.json()
        print("API RESPONSE:", result)

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("API ERROR:", e)
        return '{"task": "unknown", "score": 0.3}'


# =========================
# 🚀 MAIN FUNCTION
# =========================
def run_episode(task_name: str, code: str, seed: Optional[int] = 42) -> dict:

    print("\n" + "="*60)
    print(f"Task: {task_name.upper()}")
    print("="*60)
    print("CODE RECEIVED:\n", code)

    # =========================
    # 🧠 STRICT PROMPT
    # =========================
    prompt = f"""
You are a STRICT code judge (like Codeforces).

Task: {task_name}

Code:
{code}

Evaluate VERY STRICTLY based on:
- correctness
- logic
- efficiency
- edge cases

Scoring rules:
- 0.9–1.0 → perfect code
- 0.7–0.9 → good but minor issues
- 0.4–0.7 → average / inefficient
- 0.0–0.4 → incorrect / bad logic

IMPORTANT:
- DO NOT be generous
- Penalize bad logic heavily
- If code is incorrect → score MUST be below 0.4

Return ONLY valid JSON:
{{"task": "{task_name}", "score": <float>}}
"""

    # =========================
    # 📡 CALL LLM
    # =========================
    raw = call_llm(prompt)
    print("RAW RESPONSE:", raw)

    # =========================
    # 🧪 PARSE JSON
    # =========================
    try:
        data = json.loads(raw)
    except:
        print("⚠️ Direct JSON failed, trying regex...")
        match = re.search(r"\{.*?\}", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
            except:
                print("❌ JSON extraction failed")
                return {"task": task_name, "score": 0.3}
        else:
            print("❌ No JSON found")
            return {"task": task_name, "score": 0.3}

    print("PARSED DATA:", data)

    # =========================
    # 📊 SAFE EXTRACTION
    # =========================
    score = float(data.get("score", 0.3))
    task = data.get("task", task_name)

    # =========================
    # ⚡ RULE-BASED PENALTIES
    # =========================

    # bad python style
    if "for i in range(len" in code:
        print("⚠️ Penalty: non-pythonic loop")
        score -= 0.1

    # fake binary search
    if "binary_search" in code and "for" in code:
        print("⚠️ Penalty: not real binary search")
        score -= 0.3

    # syntax check
    try:
        compile(code, "<string>", "exec")
    except:
        print("⚠️ Penalty: syntax error")
        score = min(score, 0.2)

    # clamp score
    score = max(0.0, min(score, 1.0))

    # =========================
    # ✅ FINAL OUTPUT
    # =========================
    return {
        "task": task,
        "score": score
    }