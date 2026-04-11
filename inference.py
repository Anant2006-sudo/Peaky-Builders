import sys
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority, TaskStatus
from graders import CompositeGrader

def main():
    print("🚀 Starting Peaky Builders Inference Validation...")
    
    # Initialize the environment
    env = PeakyBuildersEnv(difficulty="medium")
    env.reset()
    
    done = False
    steps = 0
    
    # Run the Greedy Baseline Agent to prove the environment is solvable
    while not done and steps < 100:
        available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
        
        # Unblock tasks if their dependencies are met during execution
        if not available_tasks:
            for t in env.tasks:
                if t.status == TaskStatus.BLOCKED and env._check_dependencies(t):
                    t.status = TaskStatus.NOT_STARTED
                    available_tasks.append(t)
            
            # Re-filter available tasks after unblocking
            available_tasks = [t for t in env.tasks if t.status != TaskStatus.COMPLETED and t.status != TaskStatus.BLOCKED]
            
            if not available_tasks:
                print(f"⚠️ Agent stalled at step {steps}. No available tasks.")
                break
        
        # Greedy Strategy: Select the task with the most downstream dependencies
        task = sorted(available_tasks, key=lambda x: len(x.dependencies), reverse=True)[0]
        workers = min(task.required_workers, env.workers_available)
        
        # Safely extract materials
        material = list(task.materials_needed.keys())[0] if task.materials_needed else "concrete"
        qty = task.materials_needed.get(material, 10)
        
        # Execute the action
        action = BuildAction(
            task_id=task.id, 
            workers_assigned=workers, 
            material_type=material, 
            quantity=qty, 
            priority=Priority.HIGH
        )
        
        obs, reward, done, info = env.step(action)
        steps += 1
        
    print(f"🏁 Episode Terminated in {steps} steps. Reason: {info.get('termination_reason', 'unknown')}")
    
    # Generate and print the full Grader Report for the LLM to parse
    print("\n" + "="*50)
    print("📊 GENERATING PHASE 2 GRADER REPORT")
    print("="*50)
    grader = CompositeGrader()
    print(grader.generate_report(env))

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Unhandled Exception during execution: {str(e)}")
        sys.exit(1)
        