# =========================
# PYTHON BASE IMAGE
# =========================
FROM python:3.11-slim

# =========================
# WORKING DIRECTORY
# =========================
WORKDIR /app

# =========================
# COPY FILES
# =========================
COPY . .

# =========================
# INSTALL DEPENDENCIES
# =========================
RUN pip install -r requirements.txt

# =========================
# RUN GATEWAY
# =========================
CMD ["python", "app.py"]