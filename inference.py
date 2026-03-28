import os
import json
import re
import requests


# =========================
# 🔑 SAFE API CALL (NVIDIA)
# =========================
def call_llm(prompt):
    url = "https://integrate.api.nvidia.com/v1/chat/completions"
    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        print("❌ Missing NVIDIA_API_KEY")
        return '{"task":"unknown","score":0.3}'

    try:
        print("🚀 Calling API...")

        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "meta/llama3-8b-instruct",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2
            },
            timeout=10
        )

        if response.status_code != 200:
            print("❌ API STATUS ERROR:", response.status_code)
            return '{"task":"unknown","score":0.3}'

        data = response.json()

        # 🔒 SAFE ACCESS
        if "choices" not in data:
            print("❌ Invalid API response:", data)
            return '{"task":"unknown","score":0.3}'

        print("✅ API Response received")

        return data["choices"][0]["message"]["content"]

    except requests.exceptions.Timeout:
        print("⏱ API TIMEOUT")
        return '{"task":"timeout","score":0.2}'

    except Exception as e:
        print("❌ API ERROR:", e)
        return '{"task":"error","score":0.3}'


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

Evaluate the following code:

{code}

Scoring Criteria:
- Wrong / broken → 0.0 - 0.3
- Partial / inefficient → 0.3 - 0.6
- Correct but not optimal → 0.6 - 0.8
- Optimal & clean → 0.8 - 1.0

STRICT RULES:
- Syntax error → 0.0
- Missing logic → < 0.4
- Inefficient solution → penalty

Return ONLY JSON:
{{"task": "{task_name}", "score": <float>}}
"""

        # =========================
        # 📡 CALL MODEL (SAFE)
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
        # ⚡ HARD VALIDATIONS
        # =========================

        # Syntax check (CRITICAL)
        try:
            compile(code, "<string>", "exec")
        except:
            print("❌ Syntax error detected")
            return {"task": task_name, "score": 0.0}

        # Empty / weak code
        if len(code.strip()) < 10:
            score = min(score, 0.2)

        if "pass" in code:
            score = min(score, 0.2)

        # Inefficiency penalties
        if "for i in range(len" in code:
            score -= 0.1

        # Nested loop detection
        if code.count("for") >= 2:
            score -= 0.2

        # Hard difficulty stricter
        if task_name == "hard":
            score *= 0.85

        elif task_name == "medium":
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