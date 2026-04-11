"""
Peaky Builders - Interactive Gradio UI
Professional interface for the construction RL environment demo
"""

import gradio as gr
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import random
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority, TaskStatus


# Global environment instance
env = None
history = {
    "days": [],
    "completion": [],
    "budget": [],
    "quality": [],
    "rewards": []
}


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
    history = {
        "days": [0],
        "completion": [0],
        "budget": [budget_value],
        "quality": [100],
        "rewards": [0]
    }
    
    # Create visualizations
    status_html = create_status_display(obs)
    tasks_viz = create_tasks_visualization(obs)
    resources_viz = create_resources_visualization(obs)
    timeline_viz = create_timeline_visualization()
    
    return (
        "✅ Environment initialized successfully!",
        status_html,
        tasks_viz,
        resources_viz,
        timeline_viz,
        create_task_dropdown()
    )


def create_status_display(obs):
    """Create HTML status display"""
    status = obs["project_status"]
    
    # Weather emoji
    weather_emoji = {
        "sunny": "☀️",
        "rainy": "🌧️",
        "stormy": "⛈️"
    }
    
    html = f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 30px; border-radius: 15px; color: white; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
        <h2 style="margin-top: 0; font-size: 32px; font-weight: bold;">
            🏗️ Peaky Builders Construction Dashboard
        </h2>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
                    gap: 20px; margin-top: 25px;">
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">📊 Completion</div>
                <div style="font-size: 28px; font-weight: bold;">{status['completion_percentage']:.1f}%</div>
            </div>
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">📅 Day</div>
                <div style="font-size: 28px; font-weight: bold;">{status['days_elapsed']}/{obs['max_days']}</div>
            </div>
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">💰 Budget</div>
                <div style="font-size: 28px; font-weight: bold;">${status['budget_remaining']:,.0f}</div>
                <div style="font-size: 12px; opacity: 0.8; margin-top: 5px;">
                    {status['budget_used_percentage']:.1f}% used
                </div>
            </div>
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">⭐ Quality</div>
                <div style="font-size: 28px; font-weight: bold;">{status['quality_score']:.0f}/100</div>
            </div>
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">🌤️ Weather</div>
                <div style="font-size: 28px; font-weight: bold;">
                    {weather_emoji.get(obs['weather'], '☁️')} {obs['weather'].title()}
                </div>
            </div>
            
            <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px;
                        backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.3);">
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 5px;">⚠️ Incidents</div>
                <div style="font-size: 28px; font-weight: bold;">{len(obs['incidents'])}</div>
            </div>
        </div>
        
        <div style="margin-top: 20px; padding: 15px; background: rgba(255,255,255,0.1);
                    border-radius: 10px; font-size: 14px;">
            <strong>Project:</strong> {obs['project_type'].title()} | 
            <strong>Difficulty:</strong> {obs['difficulty'].title()}
        </div>
    </div>
    """
    
    return html


def create_tasks_visualization(obs):
    """Create task progress visualization"""
    tasks_data = obs["tasks"]
    
    # Create dataframe
    df = pd.DataFrame([
        {
            "Task": t["name"],
            "Completion": t["completion"] * 100,
            "Status": t["status"],
            "Quality": t["quality_score"],
            "Workers": f"{t['workers_assigned']}/{t['required_workers']}",
            "Days Worked": t["days_worked"]
        }
        for t in tasks_data
    ])
    
    # Status color mapping
    status_colors = {
        "completed": "#10b981",
        "in_progress": "#3b82f6",
        "not_started": "#6b7280",
        "blocked": "#ef4444"
    }
    
    # Create horizontal bar chart
    fig = go.Figure()
    
    for status in ["completed", "in_progress", "not_started", "blocked"]:
        status_df = df[df["Status"] == status]
        if not status_df.empty:
            fig.add_trace(go.Bar(
                name=status.replace("_", " ").title(),
                x=status_df["Completion"],
                y=status_df["Task"],
                orientation='h',
                marker=dict(color=status_colors[status]),
                text=status_df["Completion"].apply(lambda x: f"{x:.0f}%"),
                textposition='inside',
                hovertemplate=(
                    "<b>%{y}</b><br>" +
                    "Completion: %{x:.1f}%<br>" +
                    "Workers: " + status_df["Workers"] + "<br>" +
                    "Quality: " + status_df["Quality"].astype(str) + "<br>" +
                    "<extra></extra>"
                )
            ))
    
    fig.update_layout(
        title="📋 Task Progress",
        xaxis_title="Completion %",
        yaxis_title="",
        barmode='overlay',
        height=400,
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        font=dict(size=12)
    )
    
    return fig


def create_resources_visualization(obs):
    """Create resource availability visualization"""
    resources = obs["resources"]
    
    # Create subplots
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("👷 Workers & Equipment", "🧱 Materials Inventory"),
        specs=[[{"type": "indicator"}, {"type": "bar"}]]
    )
    
    # Workers gauge
    fig.add_trace(
        go.Indicator(
            mode="gauge+number+delta",
            value=resources["workers_available"],
            title={"text": "Available Workers"},
            delta={"reference": 20},
            gauge={
                "axis": {"range": [0, 20]},
                "bar": {"color": "#3b82f6"},
                "steps": [
                    {"range": [0, 10], "color": "#fecaca"},
                    {"range": [10, 15], "color": "#fde68a"},
                    {"range": [15, 20], "color": "#bbf7d0"}
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "thickness": 0.75,
                    "value": 18
                }
            }
        ),
        row=1, col=1
    )
    
    # Materials bar chart
    materials = resources["materials"]
    fig.add_trace(
        go.Bar(
            x=list(materials.keys()),
            y=list(materials.values()),
            marker=dict(
                color=list(materials.values()),
                colorscale="Viridis",
                showscale=False
            ),
            text=list(materials.values()),
            textposition='outside',
            name="Materials"
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=350,
        showlegend=False,
        template="plotly_white"
    )
    
    return fig


def create_timeline_visualization():
    """Create timeline of project metrics"""
    global history
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("📊 Completion %", "💰 Budget Remaining", 
                       "⭐ Quality Score", "🎁 Cumulative Reward"),
        vertical_spacing=0.15,
        horizontal_spacing=0.12
    )
    
    # Completion
    fig.add_trace(
        go.Scatter(x=history["days"], y=history["completion"],
                  mode='lines+markers', name='Completion',
                  line=dict(color='#3b82f6', width=3),
                  fill='tozeroy'),
        row=1, col=1
    )
    
    # Budget
    fig.add_trace(
        go.Scatter(x=history["days"], y=history["budget"],
                  mode='lines+markers', name='Budget',
                  line=dict(color='#10b981', width=3)),
        row=1, col=2
    )
    
    # Quality
    fig.add_trace(
        go.Scatter(x=history["days"], y=history["quality"],
                  mode='lines+markers', name='Quality',
                  line=dict(color='#f59e0b', width=3)),
        row=2, col=1
    )
    
    # Rewards
    cumulative_rewards = [sum(history["rewards"][:i+1]) for i in range(len(history["rewards"]))]
    fig.add_trace(
        go.Scatter(x=history["days"], y=cumulative_rewards,
                  mode='lines+markers', name='Reward',
                  line=dict(color='#8b5cf6', width=3),
                  fill='tozeroy'),
        row=2, col=2
    )
    
    fig.update_xaxes(title_text="Day", row=2, col=1)
    fig.update_xaxes(title_text="Day", row=2, col=2)
    
    fig.update_layout(
        height=500,
        showlegend=False,
        template="plotly_white",
        font=dict(size=11)
    )
    
    return fig


def create_task_dropdown():
    """Create dropdown of available tasks"""
    if env is None:
        return gr.Dropdown(choices=[], value=None)
    
    tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED]
    task_choices = [f"{t.id}: {t.name}" for t in tasks]
    
    return gr.Dropdown(
        choices=task_choices,
        value=task_choices[0] if task_choices else None,
        label="Select Task"
    )


def take_action(task_str, workers, material, quantity, priority):
    """Execute an action in the environment"""
    global env, history
    
    if env is None:
        return "❌ Please initialize environment first!", None, None, None, None
    
    try:
        # Parse task ID from dropdown
        task_id = task_str.split(":")[0] if task_str else None
        
        if not task_id:
            return "❌ Please select a task!", None, None, None, None
        
        # Create action
        action = BuildAction(
            task_id=task_id,
            workers_assigned=int(workers),
            material_type=material.lower(),
            quantity=int(quantity),
            priority=Priority(priority.lower())
        )
        
        # Execute step
        obs, reward, done, info = env.step(action)
        
        # Update history
        history["days"].append(obs["project_status"]["days_elapsed"])
        history["completion"].append(obs["project_status"]["completion_percentage"])
        history["budget"].append(obs["project_status"]["budget_remaining"])
        history["quality"].append(obs["project_status"]["quality_score"])
        history["rewards"].append(reward)
        
        # Create result message
        messages = info.get("messages", [])
        result_msg = f"✅ Action executed! Reward: {reward:+.2f}\n"
        result_msg += "\n".join(f"  • {msg}" for msg in messages)
        
        if done:
            reason = info.get("termination_reason", "unknown")
            if reason == "success":
                result_msg += "\n\n🎉 PROJECT COMPLETED SUCCESSFULLY! 🎉"
            else:
                result_msg += f"\n\n❌ Episode ended: {reason.replace('_', ' ').title()}"
        
        # Update visualizations
        status_html = create_status_display(obs)
        tasks_viz = create_tasks_visualization(obs)
        resources_viz = create_resources_visualization(obs)
        timeline_viz = create_timeline_visualization()
        
        return result_msg, status_html, tasks_viz, resources_viz, timeline_viz
        
    except Exception as e:
        return f"❌ Error: {str(e)}", None, None, None, None


def run_random_agent(steps):
    """Run random agent for N steps"""
    global env
    
    if env is None:
        return "❌ Please initialize environment first!"
    
    results = []
    total_reward = 0
    
    for i in range(int(steps)):
        available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED]
        if not available_tasks:
            results.append(f"Step {i+1}: No tasks available")
            break
        
        task = random.choice(available_tasks)
        action = BuildAction(
            task_id=task.id,
            workers_assigned=min(task.required_workers, env.workers_available, random.randint(3, 15)),
            material_type=list(task.materials_needed.keys())[0] if task.materials_needed else "concrete",
            quantity=random.randint(5, 20),
            priority=random.choice(list(Priority))
        )
        
        obs, reward, done, info = env.step(action)
        total_reward += reward
        
        # Update history
        history["days"].append(obs["project_status"]["days_elapsed"])
        history["completion"].append(obs["project_status"]["completion_percentage"])
        history["budget"].append(obs["project_status"]["budget_remaining"])
        history["quality"].append(obs["project_status"]["quality_score"])
        history["rewards"].append(reward)
        
        results.append(f"Step {i+1}: {task.name} - Reward: {reward:+.2f}")
        
        if done:
            results.append(f"\n🏁 Episode ended: {info.get('termination_reason', 'unknown')}")
            break
    
    result_text = "\n".join(results)
    result_text += f"\n\n📊 Total Reward: {total_reward:.2f}"
    result_text += f"\n📊 Completion: {env.completion_percentage:.1f}%"
    
    # Update visualizations
    obs = env._get_observation()
    status_html = create_status_display(obs)
    tasks_viz = create_tasks_visualization(obs)
    resources_viz = create_resources_visualization(obs)
    timeline_viz = create_timeline_visualization()
    
    return result_text, status_html, tasks_viz, resources_viz, timeline_viz


# Create Gradio interface
with gr.Blocks(theme=gr.themes.Soft(), title="Peaky Builders - Construction RL") as demo:
    
    gr.Markdown("""
    # 🏗️ Peaky Builders - Construction Site RL Environment
    
    **Meta PyTorch OpenEnv Hackathon x SST 2026** | Built with OpenEnv Framework
    
    An AI-powered construction project management environment where agents learn to optimize resource allocation,
    manage budgets, handle unexpected events, and deliver high-quality projects on time.
    """)
    
    with gr.Tabs():
        # Tab 1: Environment Setup
        with gr.Tab("🎮 Environment Setup"):
            gr.Markdown("### Initialize Your Construction Project")
            
            with gr.Row():
                project_type = gr.Dropdown(
                    choices=["Residential", "Commercial", "Infrastructure"],
                    value="Residential",
                    label="Project Type"
                )
                difficulty = gr.Dropdown(
                    choices=["Easy", "Medium", "Hard"],
                    value="Medium",
                    label="Difficulty"
                )
                budget = gr.Number(
                    value=500000,
                    label="Budget ($)",
                    minimum=100000,
                    maximum=2000000
                )
            
            init_btn = gr.Button("🚀 Initialize Environment", variant="primary", size="lg")
            init_output = gr.Textbox(label="Status", lines=2)
        
        # Tab 2: Manual Control
        with gr.Tab("🎯 Manual Control"):
            gr.Markdown("### Take Actions Manually")
            
            with gr.Row():
                with gr.Column(scale=1):
                    task_dropdown = gr.Dropdown(label="Select Task", choices=[])
                    workers_slider = gr.Slider(0, 20, value=5, step=1, label="Workers to Assign")
                    material_dropdown = gr.Dropdown(
                        choices=["Concrete", "Steel", "Wood", "Brick", "Glass"],
                        value="Concrete",
                        label="Material Type"
                    )
                    quantity_slider = gr.Slider(0, 100, value=10, step=5, label="Material Quantity")
                    priority_dropdown = gr.Dropdown(
                        choices=["Low", "Medium", "High", "Critical"],
                        value="Medium",
                        label="Priority"
                    )
                    
                    action_btn = gr.Button("▶️ Execute Action", variant="primary")
                    action_output = gr.Textbox(label="Action Result", lines=5)
                
                with gr.Column(scale=2):
                    status_display = gr.HTML(label="Status")
        
        # Tab 3: Auto Agent
        with gr.Tab("🤖 Auto Agent"):
            gr.Markdown("### Run Random Agent")
            
            steps_slider = gr.Slider(1, 50, value=10, step=1, label="Number of Steps")
            auto_btn = gr.Button("🎲 Run Random Agent", variant="primary", size="lg")
            auto_output = gr.Textbox(label="Agent Log", lines=15)
        
        # Tab 4: Visualizations
        with gr.Tab("📊 Visualizations"):
            gr.Markdown("### Project Metrics & Analytics")
            
            tasks_plot = gr.Plot(label="Task Progress")
            resources_plot = gr.Plot(label="Resources")
            timeline_plot = gr.Plot(label="Project Timeline")
        
        # Tab 5: Documentation
        with gr.Tab("📚 Documentation"):
            gr.Markdown("""
            ## 🎯 How to Use
            
            ### 1. Environment Setup
            - Choose your **project type** (Residential, Commercial, Infrastructure)
            - Select **difficulty** level (Easy, Medium, Hard)
            - Set your **budget** ($100k - $2M)
            - Click **Initialize Environment**
            
            ### 2. Manual Control
            - Select a task from the dropdown
            - Assign workers (0-20)
            - Choose material type and quantity
            - Set priority level
            - Click **Execute Action**
            
            ### 3. Auto Agent
            - Set number of steps
            - Watch the random agent work
            - Observe learning patterns
            
            ### 4. Visualizations
            - Real-time task progress
            - Resource utilization
            - Budget tracking
            - Quality metrics
            
            ## 🎮 Game Rules
            
            ### Objectives
            1. ✅ Complete all tasks
            2. 💰 Stay within budget
            3. ⏱️ Finish before deadline
            4. ⭐ Maintain high quality
            5. 🛡️ Avoid safety incidents
            
            ### Constraints
            - Limited workers (20 max)
            - Finite materials
            - Budget constraints
            - Weather impacts
            - Task dependencies
            
            ### Random Events
            - 🌧️ Weather changes
            - 📦 Material delays
            - 👷 Worker shortages
            - ⚙️ Equipment breakdowns
            - ⚠️ Safety incidents
            
            ## 🏆 Scoring
            
            **Rewards:**
            - Task completion: +100
            - High quality: +20 to +30
            - Budget efficiency: +100 to +200
            - Time efficiency: +75 to +150
            
            **Penalties:**
            - Budget overrun: -10 per %
            - Time delay: -5 per day
            - Safety incident: -50
            - Project failure: -200 to -500
            
            ## 🛠️ Built With
            
            - **OpenEnv**: RL environment framework
            - **Gradio**: Interactive UI
            - **Plotly**: Visualizations
            - **NumPy**: Numerical computing
            
            ## 📝 License
            
            MIT License - Built for Meta PyTorch OpenEnv Hackathon 2026
            """)
    
    # Connect components
    init_btn.click(
        fn=initialize_environment,
        inputs=[project_type, difficulty, budget],
        outputs=[init_output, status_display, tasks_plot, resources_plot, timeline_plot, task_dropdown]
    )
    
    action_btn.click(
        fn=take_action,
        inputs=[task_dropdown, workers_slider, material_dropdown, quantity_slider, priority_dropdown],
        outputs=[action_output, status_display, tasks_plot, resources_plot, timeline_plot]
    )
    
    auto_btn.click(
        fn=run_random_agent,
        inputs=[steps_slider],
        outputs=[auto_output, status_display, tasks_plot, resources_plot, timeline_plot]
    )

# Launch
if __name__ == "__main__":
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)
