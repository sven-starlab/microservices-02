# ============================================================
# AUTH SERVICE DOCKERFILE
# ============================================================

# Use Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy all files
COPY . .

# Install dependencies
RUN pip install -r requirements.txt

# Run auth service
CMD ["python", "app.py"]