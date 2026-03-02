# =========================
# Use official Python image
# =========================
FROM python:3.11-slim

# =========================
# Set working directory inside container
# =========================
WORKDIR /app

# =========================
# Copy gateway service files into container
# =========================
COPY gateway/ .

# =========================
# Copy shared folder into container
# REQUIRED so shared.rabbitmq can be imported
# =========================
COPY shared/ ./shared/

# =========================
# Install Python dependencies
# =========================
RUN pip install -r requirements.txt

# =========================
# Start Gateway service
# =========================
CMD ["python", "app.py"]