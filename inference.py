import sys
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority, TaskStatus
from graders import CompositeGrader

def main():
    # 1. Required START block
    print("[START] task=PeakyBuilders")
    sys.stdout.flush()
    
    env = PeakyBuildersEnv(difficulty="medium")
    env.reset()
    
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
        
        task = sorted(available_tasks, key=lambda x: len(x.dependencies), reverse=True)[0]
        workers = min(task.required_workers, env.workers_available)
        material = list(task.materials_needed.keys())[0] if task.materials_needed else "concrete"
        qty = task.materials_needed.get(material, 10)
        
        action = BuildAction(
            task_id=task.id, 
            workers_assigned=workers, 
            material_type=material, 
            quantity=qty, 
            priority=Priority.HIGH
        )
        
        obs, reward, done, info = env.step(action)
        steps += 1
        total_reward += reward
        
        # 2. Required STEP block
        print(f"[STEP] step={steps} action={task.id} reward={reward:.2f}")
        sys.stdout.flush()
        
    # Calculate final score using your custom grader
    grader = CompositeGrader()
    results = grader.grade(env)
    overall_score = grader.calculate_overall_score(results) / 100.0  # Normalized to 0.0 - 1.0 range
    
    # 3. Required END block
    print(f"[END] task=PeakyBuilders score={overall_score:.2f} steps={steps}")
    sys.stdout.flush()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Unhandled Exception: {str(e)}")
        sys.exit(1)
        