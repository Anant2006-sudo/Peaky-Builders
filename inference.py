import os
import json
import re
import requests


# =========================
# 🔑 API CALL (NVIDIA NIM)
# =========================
def call_llm(prompt):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"

    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        print("❌ Missing NVIDIA_API_KEY")
        return '{"task": "unknown", "score": 0.3}'

    headers = {
        "Authorization": f"Bearer {api_key}",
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
        response = requests.post(url, headers=headers, json=data, timeout=20)

        # ❗ Important safety
        if response.status_code != 200:
            print("❌ API STATUS ERROR:", response.status_code, response.text)
            return '{"task": "unknown", "score": 0.3}'

        result = response.json()

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("❌ API ERROR:", e)
        return '{"task": "unknown", "score": 0.3}'


# =========================
# 🚀 MAIN FUNCTION
# =========================
def run_episode(task_name, code):

    try:
        print("\n" + "=" * 50)
        print("TASK:", task_name)
        print("CODE PREVIEW:", code[:100])

        # =========================
        # 🧠 STRICT PROMPT
        # =========================
        prompt = f"""
You are a STRICT competitive programming judge (like Codeforces).

Task difficulty: {task_name}

Evaluate this code:

{code}

Scoring Rules:
- Completely wrong / buggy → 0.0 - 0.3
- Partial / inefficient → 0.3 - 0.6
- Correct but not optimal → 0.6 - 0.8
- Fully correct + efficient → 0.8 - 1.0

STRICT CONDITIONS:
- Syntax error → score = 0.0
- Missing logic → < 0.4
- Inefficient solution → reduce score
- Clean + optimal → high score

Return ONLY valid JSON:
{{"task": "{task_name}", "score": <float>}}
"""

        # =========================
        # 📡 CALL MODEL
        # =========================
        raw = call_llm(prompt)
        print("RAW RESPONSE:", raw)

        # =========================
        # 🧪 PARSE JSON SAFELY
        # =========================
        try:
            data = json.loads(raw)
        except:
            match = re.search(r"\{.*?\}", raw, re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group())
                except:
                    print("❌ JSON extraction failed")
                    data = {"task": task_name, "score": 0.3}
            else:
                print("❌ No JSON found")
                data = {"task": task_name, "score": 0.3}

        print("PARSED:", data)

        # =========================
        # 📊 SAFE SCORE
        # =========================
        try:
            score = float(data.get("score", 0.3))
        except:
            score = 0.3

        # =========================
        # ⚡ HARD PENALTIES (IMPORTANT)
        # =========================

        # Syntax check (VERY IMPORTANT)
        try:
            compile(code, "<string>", "exec")
        except:
            print("❌ Syntax error detected")
            return {"task": task_name, "score": 0.0}

        # Weak logic penalties
        if "pass" in code:
            score = min(score, 0.2)

        if len(code.strip()) < 10:
            score = min(score, 0.2)

        # Inefficiency penalties
        if "for i in range(len" in code:
            score -= 0.1

        if "for" in code and "for" in code.split("for", 1)[-1]:
            score -= 0.2  # nested loop penalty

        # Hard task strictness
        if task_name == "hard":
            score *= 0.85

        if task_name == "medium":
            score *= 0.92

        # Clamp score
        score = max(0.0, min(score, 1.0))

        return {
            "task": task_name,
            "score": round(score, 2)
        }

    except Exception as e:
        print("🔥 CRITICAL ERROR:", e)
        return {
            "task": task_name,
            "score": 0.0
        }