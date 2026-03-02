# =========================
# PYTHON BASE IMAGE
# =========================
FROM python:3.11-slim

# =========================
# WORKING DIRECTORY
# =========================
WORKDIR /app

# =========================
# COPY NOTIFICATION SERVICE FILES
# =========================
COPY notification-service/ .

# =========================
# COPY SHARED MODULE
# =========================
COPY shared/ ./shared/

# =========================
# INSTALL DEPENDENCIES
# =========================
RUN pip install -r requirements.txt

# =========================
# RUN NOTIFICATION SERVICE
# =========================
CMD ["python", "app.py"]