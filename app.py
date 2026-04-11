"""
Peaky Builders - God Level Interactive Gradio UI
Meta PyTorch OpenEnv Hackathon x SST 2026 Evaluation Dashboard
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

# --- Custom CSS for Hackathon God-Level UI ---
custom_css = """
.metric-card {
    background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%);
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.5);
    text-align: center;
}
.metric-label { font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px; }
.metric-value { font-size: 28px; font-weight: bold; color: #f8fafc; }
.metric-sub { font-size: 12px; color: #10b981; margin-top: 5px; }
.main-header {
    background: linear-gradient(90deg, #0f172a 0%, #1e1b4b 100%);
    padding: 30px;
    border-radius: 15px;
    color: white;
    border-left: 5px solid #6366f1;
    margin-bottom: 20px;
}
"""

def initialize_environment(project_type, difficulty, budget):
    """Initialize a new environment"""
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
    
    # Reset history
    history = {"days": [0], "completion": [0], "budget": [budget_value], "quality": [100], "rewards": [0]}
    
    return (
        "✅ Environment initialized successfully! Ready for agent execution.",
        create_status_display(obs),
        create_tasks_visualization(obs),
        create_resources_visualization(obs),
        create_timeline_visualization(),
        create_task_dropdown(),
        gr.update(value="Awaiting episode completion...") # Reset grader report
    )

def create_status_display(obs):
    """Create HTML status display with God-Level UI components"""
    status = obs["project_status"]
    weather_emoji = {"sunny": "☀️", "rainy": "🌧️", "stormy": "⛈️"}
    
    html = f"""
    <div class="main-header">
        <h2 style="margin-top: 0; font-size: 32px; font-weight: bold; font-family: monospace;">
            🏗️ PEAKY BUILDERS // OPENENV SIMULATOR
        </h2>
        <p style="opacity: 0.8; font-family: monospace;">Meta x SST Hackathon 2026 Live Evaluation Interface</p>
    </div>
    
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 15px;">
        <div class="metric-card">
            <div class="metric-label">📊 Completion</div>
            <div class="metric-value">{status['completion_percentage']:.1f}%</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">📅 Day</div>
            <div class="metric-value">{status['days_elapsed']} / {obs['max_days']}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">💰 Budget</div>
            <div class="metric-value">${status['budget_remaining']:,.0f}</div>
            <div class="metric-sub">{status['budget_used_percentage']:.1f}% Utilized</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">⭐ Quality</div>
            <div class="metric-value">{status['quality_score']:.0f} / 100</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">🌤️ Weather</div>
            <div class="metric-value">{weather_emoji.get(obs['weather'], '☁️')} {obs['weather'].title()}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">⚠️ Incidents</div>
            <div class="metric-value" style="color: {'#ef4444' if len(obs['incidents']) > 0 else '#10b981'};">{len(obs['incidents'])}</div>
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
    
    status_colors = {"completed": "#10b981", "in_progress": "#3b82f6", "not_started": "#64748b", "blocked": "#ef4444"}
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
        height=400, template="plotly_dark", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig

def create_resources_visualization(obs):
    resources = obs["resources"]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("👷 Active Workforce", "🧱 Material Inventory"), specs=[[{"type": "indicator"}, {"type": "bar"}]])
    
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=resources["workers_available"],
        gauge={"axis": {"range": [0, 20]}, "bar": {"color": "#6366f1"}, "steps": [{"range": [0, 5], "color": "#ef4444"}, {"range": [5, 15], "color": "#eab308"}]}
    ), row=1, col=1)
    
    materials = resources["materials"]
    fig.add_trace(go.Bar(x=list(materials.keys()), y=list(materials.values()), marker=dict(color="#10b981")), row=1, col=2)
    fig.update_layout(height=350, showlegend=False, template="plotly_dark")
    return fig

def create_timeline_visualization():
    global history
    fig = make_subplots(rows=2, cols=2, subplot_titles=("📊 Completion Trajectory", "💰 Financial Burn Rate", "⭐ Quality Degradation", "🎁 RL Cumulative Reward"))
    
    fig.add_trace(go.Scatter(x=history["days"], y=history["completion"], mode='lines', line=dict(color='#3b82f6', width=2), fill='tozeroy'), row=1, col=1)
    fig.add_trace(go.Scatter(x=history["days"], y=history["budget"], mode='lines', line=dict(color='#ef4444', width=2)), row=1, col=2)
    fig.add_trace(go.Scatter(x=history["days"], y=history["quality"], mode='lines', line=dict(color='#eab308', width=2)), row=2, col=1)
    
    cum_rewards = [sum(history["rewards"][:i+1]) for i in range(len(history["rewards"]))]
    fig.add_trace(go.Scatter(x=history["days"], y=cum_rewards, mode='lines', line=dict(color='#8b5cf6', width=2), fill='tozeroy'), row=2, col=2)
    
    fig.update_layout(height=500, showlegend=False, template="plotly_dark")
    return fig

def create_task_dropdown():
    if env is None: return gr.Dropdown(choices=[], value=None)
    tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED]
    task_choices = [f"{t.id}: {t.name}" for t in tasks]
    return gr.Dropdown(choices=task_choices, value=task_choices[0] if task_choices else None, label="Action Space: Select Task")

def evaluate_episode(done):
    """Run the graders.py logic if the episode is done"""
    if not done or env is None:
        return "Episode in progress..."
    
    report = grader.generate_report(env)
    return report

def run_agent(agent_type, steps):
    """Run either Random or Greedy agent"""
    global env
    if env is None: return "❌ Initialize environment first!", None, None, None, None, "No Data"
    
    results = []
    total_reward = 0
    done = False
    
    for i in range(int(steps)):
        available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
        if not available_tasks:
            # Try to find blocked tasks that are now unblocked
            for t in env.tasks:
                if t.status == TaskStatus.BLOCKED and env._check_dependencies(t):
                    t.status = TaskStatus.NOT_STARTED
                    available_tasks.append(t)
            
            if not available_tasks:
                results.append(f"Step {i+1}: Agent stalled - No available tasks.")
                break
        
        if agent_type == "Greedy Baseline":
            # Greedy Strategy: Pick task with most dependencies, assign exact workers required
            task = sorted(available_tasks, key=lambda x: len(x.dependencies), reverse=True)[0]
            workers = min(task.required_workers, env.workers_available)
        else:
            # Random Strategy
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
with gr.Blocks(theme=gr.themes.Slate(), css=custom_css, title="Peaky Builders | OpenEnv") as demo:
    
    with gr.Tabs():
        with gr.Tab("🎮 Environment Config"):
            with gr.Row():
                with gr.Column(scale=2):
                    gr.Markdown("### ⚙️ OpenEnv Initialization\nConfigure the simulation boundaries before attaching an agent.")
                    project_type = gr.Dropdown(["Residential", "Commercial", "Infrastructure"], value="Commercial", label="Project Class")
                    difficulty = gr.Dropdown(["Easy", "Medium", "Hard"], value="Hard", label="Environment Volatility (Difficulty)")
                    budget = gr.Number(value=1000000, label="Starting Capital ($)")
                    init_btn = gr.Button("🚀 Instantiate OpenEnv Container", variant="primary")
                    init_output = gr.Textbox(label="System Logs", lines=2)
                with gr.Column(scale=3):
                    status_display = gr.HTML(label="Live Telemetry")
                    
        with gr.Tab("🤖 Agent Execution & Evaluation"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### Policy Execution\nTest baseline policies against the environment.")
                    agent_dropdown = gr.Dropdown(["Random Agent", "Greedy Baseline"], value="Greedy Baseline", label="Select Policy")
                    steps_slider = gr.Slider(1, 100, value=50, step=1, label="Max Timesteps")
                    auto_btn = gr.Button("⚡ Execute Policy Sequence", variant="primary")
                    auto_output = gr.Textbox(label="Agent Trace Logs", lines=12)
                
                with gr.Column(scale=2):
                    gr.Markdown("### 🏆 Hackathon Grader Report\nPowered by `graders.py` Composite Grader")
                    grader_report = gr.Textbox(label="Final Evaluation", lines=16, value="Run an episode to completion to generate the Hackathon Grader Report.")

        with gr.Tab("📈 State Space Analytics"):
            tasks_plot = gr.Plot(label="Task Progress")
            resources_plot = gr.Plot(label="Resources")
            timeline_plot = gr.Plot(label="Project Timeline")

    # Event Wiring
    init_btn.click(
        fn=initialize_environment,
        inputs=[project_type, difficulty, budget],
        outputs=[init_output, status_display, tasks_plot, resources_plot, timeline_plot, gr.State(), grader_report]
    )
    
    auto_btn.click(
        fn=run_agent,
        inputs=[agent_dropdown, steps_slider],
        outputs=[auto_output, status_display, tasks_plot, resources_plot, timeline_plot, grader_report]
    )

if __name__ == "__main__":
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)