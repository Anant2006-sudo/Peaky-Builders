import sys
import os
# Tell Python to look in the root directory for your environment files
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import gradio as gr

from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority
# We rename your original app.py to gradio_ui.py to avoid naming conflicts
from gradio_ui import demo  

app = FastAPI(title="Peaky Builders OpenEnv API")
env = PeakyBuildersEnv()

class ActionRequest(BaseModel):
    task_id: str
    workers_assigned: int
    material_type: str
    quantity: int
    priority: str = "medium"

@app.post("/reset")
def reset_env():
    obs = env.reset()
    return {"observation": obs}

@app.post("/step")
def step_env(action: ActionRequest):
    try:
        build_act = BuildAction(
            task_id=action.task_id,
            workers_assigned=action.workers_assigned,
            material_type=action.material_type,
            quantity=action.quantity,
            priority=Priority(action.priority.lower())
        )
        obs, reward, done, info = env.step(build_act)
        return {"observation": obs, "reward": float(reward), "done": bool(done), "info": info}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Mount your Gradio UI so humans can still see it
app = gr.mount_gradio_app(app, demo, path="/")

def main():
    """Entry point for the OpenEnv bot"""
    uvicorn.run(app, host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()
    