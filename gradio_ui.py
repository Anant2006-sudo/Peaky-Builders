"""
Peaky Builders - God Level Interactive Gradio UI
Deep Slate / IDE Aesthetic Theme (Inline Styled)
"""

import gradio as gr
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import random

# Import your core environment and grading logic
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority, TaskStatus
from graders import CompositeGrader

# Global environment and history instances
env = None
grader = CompositeGrader()
history = {
    "days": [], "completion": [], "budget": [], "quality": [], "rewards": []
}

# --- Custom CSS for broad Gradio components ---
custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

body, .gradio-container { 
    background-color: #0b1120 !important; 
    color: #f8fafc !important; 
    font-family: 'Inter', sans-serif !important;
}

.contain, .panel, .wrap {
    background-color: #111827 !important;
    border: 1px solid #1e293b !important;
    border-radius: 12px !important;
}

.form-box > label > span, .block > label > span {
    background-color: #2563eb !important;
    color: white !important;
    padding: 4px 12px !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    display: inline-block !important;
    margin-bottom: 8px !important;
}

button.primary {
    background: #2563eb !important;
    border: none !important;
    color: white !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
button.primary:hover {
    background: #1d4ed8 !important;
}

input, select, .box {
    background-color: #0f172a !important;
    border: 1px solid #1e293b !important;
    color: #e2e8f0 !important;
    border-radius: 6px !important;
}
"""

def initialize_environment(project_type, difficulty, budget):
    global env, history
    
    budget_value = float(budget)
    env = PeakyBuildersEnv(
        project_type=project_type.lower(),
        difficulty=difficulty.lower(),
        budget=budget_value,
        max_days=100,
        random_events=True
    )
    obs = env.reset()
    
    history = {"days": [0], "completion": [0], "budget": [budget_value], "quality": [100], "rewards": [0]}
    
    return (
        "✅ Environment initialized! Ready for agent execution.",
        create_status_display(obs),
        create_tasks_visualization(obs),
        create_resources_visualization(obs),
        create_timeline_visualization(),
        gr.update(value="Awaiting episode completion...") 
    )

def create_status_display(obs):
    """HTML Status Display using Inline Styles to bypass Gradio Sanitization"""
    status = obs["project_status"]
    weather_emoji = {"sunny": "☀️", "rainy": "🌧️", "stormy": "⛈️"}
    
    html = f"""
    <div style="padding: 20px 0; margin-bottom: 20px; border-bottom: 1px solid #1e293b; font-family: 'Inter', sans-serif;">
        <h2 style="margin-top: 0; font-size: 28px; font-weight: 700; color: #f8fafc; display: flex; align-items: center; gap: 10px;">
            ⚡ Peaky Builders - AI RL Simulator
        </h2>
        <p style="color: #94a3b8; font-size: 14px; font-weight: 600; margin: 0;">Clean • Dynamic • Multi-Objective Analysis</p>
    </div>
    
    <div style="display: flex; flex-wrap: wrap; gap: 15px; font-family: 'Inter', sans-serif;">
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">✅ Task Completion</div>
            <div style="font-size: 26px; font-weight: 700; color: #f8fafc;">{status['completion_percentage']:.1f}%</div>
        </div>
        
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">📅 Project Day</div>
            <div style="font-size: 26px; font-weight: 700; color: #f8fafc;">{status['days_elapsed']} <span style="font-size: 16px; color:#64748b;">/ {obs['max_days']}</span></div>
        </div>
        
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">💰 Capital Remaining</div>
            <div style="font-size: 26px; font-weight: 700; color: #f8fafc;">${status['budget_remaining']:,.0f}</div>
            <div style="font-size: 12px; color: #34d399; margin-top: 6px; font-weight: 600;">🔥 {status['budget_used_percentage']:.1f}% Utilized</div>
        </div>
        
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">🎯 Quality Score</div>
            <div style="font-size: 26px; font-weight: 700; color: #f8fafc;">{status['quality_score']:.0f} <span style="font-size: 16px; color:#64748b;">/ 100</span></div>
        </div>
        
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">{weather_emoji.get(obs['weather'], '☁️')} Live Weather</div>
            <div style="font-size: 26px; font-weight: 700; color: #f8fafc;">{obs['weather'].title()}</div>
        </div>
        
        <div style="flex: 1; min-width: 160px; background-color: #0b1120; padding: 20px; border-radius: 10px; border: 1px solid #1e293b;">
            <div style="font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 8px;">⚠️ Active Incidents</div>
            <div style="font-size: 26px; font-weight: 700; color: {'#ef4444' if len(obs['incidents']) > 0 else '#f8fafc'};">{len(obs['incidents'])}</div>
        </div>
    </div>
    """
    return html

def create_tasks_visualization(obs):
    df = pd.DataFrame([
        {"Task": t["name"], "Completion": t["completion"] * 100, "Status": t["status"], 
         "Quality": t["quality_score"], "Workers": f"{t['workers_assigned']}/{t['required_workers']}"}
        for t in obs["tasks"]
    ])
    
    status_colors = {"completed": "#34d399", "in_progress": "#3b82f6", "not_started": "#475569", "blocked": "#ef4444"}
    fig = go.Figure()
    
    for status in ["completed", "in_progress", "not_started", "blocked"]:
        status_df = df[df["Status"] == status]
        if not status_df.empty:
            fig.add_trace(go.Bar(
                name=status.replace("_", " ").title(), x=status_df["Completion"], y=status_df["Task"], orientation='h',
                marker=dict(color=status_colors[status]), text=status_df["Completion"].apply(lambda x: f"{x:.0f}%"),
                textposition='inside', hovertemplate="<b>%{y}</b><br>Completion: %{x:.1f}%<br>Workers: " + status_df["Workers"] + "<extra></extra>"
            ))
    
    fig.update_layout(
        title="📋 Task Execution DAG", xaxis_title="Completion %", yaxis_title="", barmode='overlay',
        height=400, template="plotly_dark", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def create_resources_visualization(obs):
    resources = obs["resources"]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("👷 Active Workforce", "🧱 Material Inventory"), specs=[[{"type": "indicator"}, {"type": "bar"}]])
    
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=resources["workers_available"],
        gauge={"axis": {"range": [0, 20]}, "bar": {"color": "#3b82f6"}, "steps": [{"range": [0, 5], "color": "#ef4444"}, {"range": [5, 15], "color": "#f59e0b"}]}
    ), row=1, col=1)
    
    materials = resources["materials"]
    fig.add_trace(go.Bar(x=list(materials.keys()), y=list(materials.values()), marker=dict(color="#34d399")), row=1, col=2)
    fig.update_layout(height=350, showlegend=False, template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    return fig

def create_timeline_visualization():
    global history
    fig = make_subplots(rows=2, cols=2, subplot_titles=("📊 Completion Trajectory", "💰 Financial Burn Rate", "⭐ Quality Degradation", "🎁 Cumulative Reward"))
    
    fig.add_trace(go.Scatter(x=history["days"], y=history["completion"], mode='lines', line=dict(color='#3b82f6', width=2), fill='tozeroy'), row=1, col=1)
    fig.add_trace(go.Scatter(x=history["days"], y=history["budget"], mode='lines', line=dict(color='#ef4444', width=2)), row=1, col=2)
    fig.add_trace(go.Scatter(x=history["days"], y=history["quality"], mode='lines', line=dict(color='#f59e0b', width=2)), row=2, col=1)
    
    cum_rewards = [sum(history["rewards"][:i+1]) for i in range(len(history["rewards"]))]
    fig.add_trace(go.Scatter(x=history["days"], y=cum_rewards, mode='lines', line=dict(color='#8b5cf6', width=2), fill='tozeroy'), row=2, col=2)
    
    fig.update_layout(height=500, showlegend=False, template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    return fig

def evaluate_episode(done):
    if not done or env is None: return "Episode in progress..."
    return grader.generate_report(env)

def run_agent(agent_type, steps):
    global env
    if env is None: return "❌ Initialize environment first!", None, None, None, None, "No Data"
    
    results = []
    total_reward = 0
    done = False
    
    for i in range(int(steps)):
        available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
        if not available_tasks:
            for t in env.tasks:
                if t.status == TaskStatus.BLOCKED and env._check_dependencies(t):
                    t.status = TaskStatus.NOT_STARTED
                    available_tasks.append(t)
            if not available_tasks:
                results.append(f"Step {i+1}: Agent stalled - No available tasks.")
                break
        
        if agent_type == "Greedy Baseline":
            task = sorted(available_tasks, key=lambda x: len(x.dependencies), reverse=True)[0]
            workers = min(task.required_workers, env.workers_available)
        else:
            task = random.choice(available_tasks)
            workers = min(task.required_workers, env.workers_available, random.randint(3, 15))

        material = list(task.materials_needed.keys())[0] if task.materials_needed else "concrete"
        qty = task.materials_needed.get(material, 10) if agent_type == "Greedy Baseline" else random.randint(5, 20)
        
        action = BuildAction(task_id=task.id, workers_assigned=workers, material_type=material, quantity=qty, priority=Priority.HIGH)
        obs, reward, done, info = env.step(action)
        total_reward += reward
        
        history["days"].append(obs["project_status"]["days_elapsed"])
        history["completion"].append(obs["project_status"]["completion_percentage"])
        history["budget"].append(obs["project_status"]["budget_remaining"])
        history["quality"].append(obs["project_status"]["quality_score"])
        history["rewards"].append(reward)
        
        results.append(f"Step {i+1} | Task: {task.name} | Workers: {workers} | Reward: {reward:+.2f}")
        
        if done:
            results.append(f"\n🏁 Episode Terminated: {info.get('termination_reason', 'unknown').upper()}")
            break
            
    report_text = evaluate_episode(done)
    result_text = "\n".join(results) + f"\n\n📊 Episode Complete\nTotal Reward: {total_reward:.2f}\nCompletion: {env.completion_percentage:.1f}%"
    
    return result_text, create_status_display(env._get_observation()), create_tasks_visualization(env._get_observation()), create_resources_visualization(env._get_observation()), create_timeline_visualization(), report_text

# --- GRADIO UI ASSEMBLY ---
with gr.Blocks(theme=gr.themes.Base(primary_hue="blue", neutral_hue="slate"), css=custom_css, title="Peaky Builders | OpenEnv") as demo:
    
    with gr.Tabs():
        with gr.Tab("🎮 Environment Config"):
            with gr.Row():
                with gr.Column(scale=2):
                    project_type = gr.Dropdown(["Residential", "Commercial", "Infrastructure"], value="Commercial", label="Project Class")
                    difficulty = gr.Dropdown(["Easy", "Medium", "Hard"], value="Hard", label="Environment Volatility")
                    budget = gr.Number(value=1000000, label="Starting Capital ($)")
                    init_btn = gr.Button("🚀 Instantiate OpenEnv Container", variant="primary")
                    init_output = gr.Textbox(label="System Logs", lines=2)
                with gr.Column(scale=3):
                    status_display = gr.HTML(label="Live Telemetry", value=create_status_display({"project_status": {"completion_percentage": 0, "days_elapsed": 0, "budget_remaining": 0, "budget_used_percentage": 0, "quality_score": 0}, "weather": "sunny", "incidents": [], "max_days": 100, "project_type": "N/A", "difficulty": "N/A"}))
                    
        with gr.Tab("🤖 Agent Execution & Evaluation"):
            with gr.Row():
                with gr.Column(scale=1):
                    agent_dropdown = gr.Dropdown(["Random Agent", "Greedy Baseline"], value="Greedy Baseline", label="Select Policy")
                    steps_slider = gr.Slider(1, 100, value=50, step=1, label="Max Timesteps")
                    auto_btn = gr.Button("⚡ Execute Policy Sequence", variant="primary")
                    auto_output = gr.Textbox(label="Agent Trace Logs", lines=12)
                
                with gr.Column(scale=2):
                    grader_report = gr.Textbox(label="AI Review Result", lines=16, value="Run an episode to completion to generate the Hackathon Grader Report.")

        with gr.Tab("📈 State Space Analytics"):
            tasks_plot = gr.Plot(label="Task Progress")
            resources_plot = gr.Plot(label="Resources")
            timeline_plot = gr.Plot(label="Project Timeline")

    # Event Wiring
    init_btn.click(
        fn=initialize_environment,
        inputs=[project_type, difficulty, budget],
        outputs=[init_output, status_display, tasks_plot, resources_plot, timeline_plot, grader_report]
    )
    
    auto_btn.click(
        fn=run_agent,
        inputs=[agent_dropdown, steps_slider],
        outputs=[auto_output, status_display, tasks_plot, resources_plot, timeline_plot, grader_report]
    )

if __name__ == "__main__":
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)
    