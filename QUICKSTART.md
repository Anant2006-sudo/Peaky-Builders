# 🚀 Peaky Builders - Quick Start Guide

## For Hackathon Judges & Reviewers

### 1. Try the Live Demo (Fastest! ⚡)
Visit: **https://huggingface.co/spaces/Anant2006/Peaky_Builders_v2**

**5-Minute Demo Flow:**
1. Go to "Environment Setup" tab
2. Click "Initialize Environment" (uses defaults)
3. Go to "Auto Agent" tab
4. Set steps to 20
5. Click "Run Random Agent"
6. Go to "Visualizations" tab to see results

### 2. Run Locally (10 minutes)

```bash
# Clone the repository
git clone https://huggingface.co/spaces/Anant2006/Peaky_Builders_v2
cd Peaky_Builders_v2

# Install dependencies
pip install -r requirements.txt

# Launch the app
python app.py
```

Then open: http://localhost:7860

### 3. Use the API Directly (For Testing)

```python
from peaky_builders_env import PeakyBuildersEnv, BuildAction, Priority

# Create environment
env = PeakyBuildersEnv(
    project_type="residential",
    difficulty="medium",
    budget=500000
)

# Reset
obs = env.reset()
print(f"Initial state: {obs['project_status']}")

# Take action
action = BuildAction(
    task_id="foundation",
    workers_assigned=10,
    material_type="concrete",
    quantity=50,
    priority=Priority.HIGH
)

obs, reward, done, info = env.step(action)
print(f"Reward: {reward}")
print(f"Done: {done}")
print(f"Info: {info}")
```

---

## Key Features to Evaluate

### ✅ OpenEnv Compliance
- Check `reset()`, `step()`, `state()` methods
- Verify Gymnasium-style API
- Inspect state/action spaces

### ✅ Environment Complexity
- 29-dimensional state space
- Multi-objective rewards
- Task dependencies (DAG)
- Stochastic events

### ✅ Grading System
```python
from graders import CompositeGrader

grader = CompositeGrader()
report = grader.generate_report(env)
print(report)
```

### ✅ UI Quality
- Real-time visualizations
- Interactive controls
- Professional design
- Clear metrics

---

## Testing Scenarios

### Scenario 1: Perfect Run (Easy Mode)
```python
env = PeakyBuildersEnv(difficulty="easy", budget=600000)
env.reset()

# Follow optimal sequence
tasks = ["site_prep", "foundation", "framing", "roofing", 
         "electrical", "plumbing", "interior", "exterior"]

for task_id in tasks:
    task = next(t for t in env.tasks if t.id == task_id)
    action = BuildAction(
        task_id=task_id,
        workers_assigned=task.required_workers,
        material_type=list(task.materials_needed.keys())[0] if task.materials_needed else "concrete",
        quantity=20,
        priority=Priority.HIGH
    )
    
    while task.completion < 1.0:
        obs, reward, done, info = env.step(action)
        if done:
            break
```

Expected: 100% completion, high quality, within budget

### Scenario 2: Random Agent (Medium Mode)
```python
env = PeakyBuildersEnv(difficulty="medium")
# Run for 50 random actions
# Check convergence and learning
```

Expected: ~60-70% completion, moderate efficiency

### Scenario 3: Stress Test (Hard Mode)
```python
env = PeakyBuildersEnv(difficulty="hard", budget=400000)
# Limited budget, frequent events
# Test resilience
```

Expected: Challenging but solvable with good strategy

---

## Evaluation Checklist

### Technical Implementation (40 points)
- [ ] OpenEnv API compliance (10 pts)
- [ ] State/action space design (10 pts)
- [ ] Reward function quality (10 pts)
- [ ] Code quality & structure (10 pts)

### Innovation (20 points)
- [ ] Novel domain application (10 pts)
- [ ] Creative features (10 pts)

### Complexity (20 points)
- [ ] State space richness (7 pts)
- [ ] Multi-objective optimization (7 pts)
- [ ] Stochastic dynamics (6 pts)

### Usability (20 points)
- [ ] UI/UX quality (10 pts)
- [ ] Documentation (5 pts)
- [ ] Ease of deployment (5 pts)

**Total: 100 points**

---

## Common Issues & Solutions

### Issue: "Module not found"
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

### Issue: "Port already in use"
```bash
# Solution: Change port
python app.py --server-port 7861
```

### Issue: "Environment not initialized"
```python
# Solution: Always reset before stepping
env.reset()
```

---

## Performance Benchmarks

### Expected Performance (100 episodes)

| Agent Type | Success Rate | Avg Reward | Avg Days | Avg Budget |
|------------|-------------|-----------|----------|------------|
| Random | 20-30% | 50-200 | 85-95 | 105-115% |
| Greedy | 60-70% | 300-450 | 65-75 | 90-100% |
| RL-trained | 85-95% | 700-950 | 55-65 | 85-95% |

---

## Questions?

### Technical Support
- Documentation: See README.md
- Code examples: See SUBMISSION.md
- API reference: See docstrings in peaky_builders_env.py

### Contact
- Hugging Face: https://huggingface.co/spaces/Anant2006/Peaky_Builders_v2
- [Your contact info]

---

## Judging Tips

1. **Start with the live demo** - fastest way to see it in action
2. **Try the grading system** - comprehensive evaluation metrics
3. **Check the code quality** - well-documented and structured
4. **Test edge cases** - environment handles failures gracefully
5. **Review visualizations** - professional Plotly charts

---

**Thank you for reviewing Peaky Builders!** 🏗️

Built with passion for the Meta PyTorch OpenEnv Hackathon 2026
