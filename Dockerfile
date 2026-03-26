# ---- Build stage ----
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- Runtime stage ----
FROM python:3.11-slim

# HF Spaces runs as a non-root user
RUN useradd -m -u 1000 appuser

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source
COPY --chown=appuser:appuser . .

USER appuser

# Default: run baseline inference on all tasks
# Override with: docker run ... python inference.py --task hard
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# HF Spaces expects port 7860
EXPOSE 7860

# Entrypoint: validate the environment then run inference
CMD ["python", "-c", "\
import sys; \
from env import CodeReviewEnv, Action, ReviewComment, IssueSeverity; \
env = CodeReviewEnv(task_name='easy'); \
obs = env.reset(); \
print('Environment loaded successfully.'); \
print('Observation:', obs.model_dump()); \
print('State:', env.state()); \
print('All checks passed. Run: python inference.py --all'); \
"]
