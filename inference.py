from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import gradio as gr

# Import your existing environment and Gradio UI
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority
from app import demo  # Imports your God-Level Gradio dashboard

app = FastAPI(title="Peaky Builders OpenEnv API")
env = PeakyBuildersEnv()

# Data model for the bot's POST requests
class ActionRequest(BaseModel):
    task_id: str
    workers_assigned: int
    material_type: str
    quantity: int
    priority: str = "medium"

@app.post("/reset")
def reset_env():
    """Endpoint for the automated bot to reset the environment"""
    obs = env.reset()
    return {"observation": obs}

@app.post("/step")
def step_env(action: ActionRequest):
    """Endpoint for the automated bot to take actions"""
    try:
        build_act = BuildAction(
            task_id=action.task_id,
            workers_assigned=action.workers_assigned,
            material_type=action.material_type,
            quantity=action.quantity,
            priority=Priority(action.priority.lower())
        )
        obs, reward, done, info = env.step(build_act)
        return {
            "observation": obs, 
            "reward": float(reward), 
            "done": bool(done), 
            "info": info
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Mount your beautiful Gradio UI to the root URL for human judges!
app = gr.mount_gradio_app(app, demo, path="/")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)