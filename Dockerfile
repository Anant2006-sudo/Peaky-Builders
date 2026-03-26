FROM python:3.10

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir requests pydantic

CMD ["python", "inference.py", "--all"]