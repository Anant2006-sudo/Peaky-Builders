import gradio as gr

def run_task(task, code):
    try:
        # Lazy import (prevents startup crash)
        from inference import run_episode

        result = run_episode(task, code)

        if not isinstance(result, dict):
            return "❌ Invalid response from model"

        score = float(result.get("score", 0))
        task_name = result.get("task", task)

        # Status logic
        if score > 0.85:
            status = "🔥 Excellent (Codeforces Expert)"
        elif score > 0.65:
            status = "💪 Strong (Good Implementation)"
        elif score > 0.4:
            status = "👍 Average (Needs Optimization)"
        else:
            status = "⚠️ Poor (Needs Improvement)"

        return f"""
## ✅ Task: {task_name.upper()}
### 📊 Score: {round(score, 2)}
### 🎯 Status: {status}
"""

    except Exception as e:
        return f"""
## ❌ Error Occurred
{str(e)}
"""


with gr.Blocks() as demo:

    gr.Markdown("# 🔥 Peaky Builders Code Reviewer")
    gr.Markdown("Select difficulty and evaluate your code like Codeforces.")

    task_dropdown = gr.Dropdown(
        choices=["easy", "medium", "hard"],
        value="easy",
        label="Select Task Difficulty"
    )

    code_input = gr.Textbox(
        lines=18,
        placeholder="Paste your code here...",
        label="💻 Your Code"
    )

    run_button = gr.Button("🚀 Run Review")

    output = gr.Markdown()

    run_button.click(
        fn=run_task,
        inputs=[task_dropdown, code_input],
        outputs=output
    )

demo.launch(server_name="0.0.0.0", server_port=7860)
 