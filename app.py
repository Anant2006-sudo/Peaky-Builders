import gradio as gr
from inference import run_episode

def run_task(task):
    try:
        result = run_episode(task)
        return f"✅ Task: {task.upper()}\n\nResult:\n{result}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

with gr.Blocks() as demo:
    gr.Markdown("# 🔥 Peaky Builders Code Reviewer")

    task_dropdown = gr.Dropdown(
        choices=["easy", "medium", "hard"],
        value="easy",
        label="Select Task"
    )

    output = gr.Textbox(label="Output", lines=15)

    run_button = gr.Button("Run Review")

    run_button.click(fn=run_task, inputs=task_dropdown, outputs=output)

demo.launch()