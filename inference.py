import sys
import os
import json
import urllib.request
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority, TaskStatus
from graders import CompositeGrader

def ask_llm_proxy(available_tasks, env_state):
    """Make an API call to the hackathon's LiteLLM proxy"""
    api_base = os.getenv("API_BASE_URL", "http://localhost:8000/v1")
    if not api_base.endswith("/chat/completions"):
        api_base = api_base.rstrip("/") + "/chat/completions"
        
    api_key = os.getenv("API_KEY", "hackathon-key")
    model = os.getenv("MODEL_NAME", "llama3")
    
    task_ids = [t.id for t in available_tasks]
    prompt = f"Project State: {env_state['project_status']}. Available tasks: {task_ids}. Which task ID should we work on next? Reply with ONLY the exact task ID."
    
    data = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1
    }).encode('utf-8')
    
    req = urllib.request.Request(api_base, data=data)
    req.add_header('Content-Type', 'application/json')
    req.add_header('Authorization', f'Bearer {api_key}')
    
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['choices'][0]['message']['content'].strip()
    except Exception as e:
        return "" 

def main():
    # Define the 3 distinct OpenEnv Tasks (Scenarios) the bot is looking for
    project_types = ["residential", "commercial", "infrastructure"]
    
    # Loop through each scenario
    for proj in project_types:
        # 1. Required START block for EACH scenario
        print(f"[START] task={proj}")
        sys.stdout.flush()
        
        # Initialize the specific project type
        env = PeakyBuildersEnv(project_type=proj, difficulty="medium")
        obs = env.reset()
        
        done = False
        steps = 0
        total_reward = 0.0
        
        while not done and steps < 100:
            available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
            
            if not available_tasks:
                for t in env.tasks:
                    if t.status == TaskStatus.BLOCKED and env._check_dependencies(t):
                        t.status = TaskStatus.NOT_STARTED
                        available_tasks.append(t)
                
                available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
                
                if not available_tasks:
                    break
            
            # --- LLM API INTEGRATION ---
            llm_response = ask_llm_proxy(available_tasks, obs)
            
            selected_task = None
            for t in available_tasks:
                if t.id in llm_response:
                    selected_task = t
                    break
                    
            if not selected_task:
                selected_task = sorted(available_tasks, key=lambda x: len(x.dependencies), reverse=True)[0]
            # ---------------------------
            
            workers = min(selected_task.required_workers, env.workers_available)
            material = list(selected_task.materials_needed.keys())[0] if selected_task.materials_needed else "concrete"
            qty = selected_task.materials_needed.get(material, 10)
            
            action = BuildAction(
                task_id=selected_task.id, 
                workers_assigned=workers, 
                material_type=material, 
                quantity=qty, 
                priority=Priority.HIGH
            )
            
            obs, reward, done, info = env.step(action)
            steps += 1
            total_reward += reward
            
            # 2. Required STEP block
            print(f"[STEP] step={steps} action={selected_task.id} reward={reward:.2f}")
            sys.stdout.flush()
            
        # Grade the specific scenario
        grader = CompositeGrader()
        results = grader.grade(env)
        overall_score = grader.calculate_overall_score(results) / 100.0
        
        # 3. Required END block for EACH scenario
        print(f"[END] task={proj} score={overall_score:.2f} steps={steps}")
        sys.stdout.flush()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Unhandled Exception: {str(e)}")
        sys.exit(1)
        