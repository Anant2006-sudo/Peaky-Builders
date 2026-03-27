import os
import json
import re
import requests


# =========================
# 🔑 API CALL (NVIDIA NIM)
# =========================
def call_llm(prompt):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.getenv('NVIDIA_API_KEY')}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "meta/llama3-8b-instruct",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)
        result = response.json()

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("API ERROR:", e)
        return '{"task": "unknown", "score": 0.3}'


# =========================
# 🚀 MAIN FUNCTION
# =========================
def run_episode(task_name, code):

    print("\n" + "="*50)
    print("TASK:", task_name)
    print("CODE:", code[:100])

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

Rules:
- Bad code MUST get < 0.4
- Good code > 0.7

Return ONLY JSON:
{{"task": "{task_name}", "score": <float>}}
"""

    # =========================
    # 📡 CALL MODEL
    # =========================
    raw = call_llm(prompt)
    print("RAW:", raw)

    # =========================
    # 🧪 PARSE JSON
    # =========================
    try:
        data = json.loads(raw)
    except:
        match = re.search(r"\{.*?\}", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
            except:
                print("JSON FAILED")
                return {"task": task_name, "score": 0.3}
        else:
            return {"task": task_name, "score": 0.3}

    print("PARSED:", data)

    # =========================
    # 📊 SAFE SCORE
    # =========================
    score = float(data.get("score", 0.3))

    # =========================
    # ⚡ RULE PENALTIES
    # =========================
    if "for i in range(len" in code:
        score -= 0.1

    if "binary_search" in code and "for" in code:
        score -= 0.3

    # syntax check
    try:
        compile(code, "<string>", "exec")
    except:
        score = min(score, 0.2)

    score = max(0.0, min(score, 1.0))

    return {
        "task": task_name,
        "score": score
    }