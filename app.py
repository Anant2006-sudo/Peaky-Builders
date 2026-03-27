import gradio as gr
import json
from inference import run_episode

def run_task(task, code):
    try:
        result = run_episode(task, code)

        # No json.loads needed
        parsed = result

        score = parsed.get("score", 0)
        task_name = parsed.get("task", task)

        # Status logic
        if score > 0.7:
            status = "🔥 Excellent"
        elif score > 0.4:
            status = "👍 Good"
        else:
            status = "⚠️ Needs Improvement"

        return f"""
## ✅ Task: {task_name.upper()}

### 📊 Score: {score}

### 🎯 Status: {status}
"""

    except Exception as e:
        return f"""
## ❌ Error Occurred

{str(e)}
"""

# UI Layout
with gr.Blocks() as demo:
    gr.Markdown("# 🔥 Peaky Builders Code Reviewer")
    gr.Markdown("Select a task and run AI-powered code evaluation.")

    with gr.Row():
        task_dropdown = gr.Dropdown(
            choices=["easy", "medium", "hard"],
            value="easy",
            label="Select Task"
        )
    code_input = gr.Textbox(lines=15, label="Paste your code here")
    
    run_button = gr.Button("🚀 Run Review")

    output = gr.Markdown(label="Output")

    # Button click action
    run_button.click(
        fn=run_task,
        inputs=[task_dropdown, code_input],
        outputs=output,
        show_progress=True
    )

# Launch app
demo.launch(server_name="0.0.0.0", server_port=7860)
 