# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run in dry-run by default for safety
CMD ["python", "-m", "src.main", "--dry-run"]
