# =========================
# PYTHON BASE IMAGE
# =========================
FROM python:3.11-slim

# =========================
# WORKING DIRECTORY
# =========================
WORKDIR /app

# =========================
# COPY CONVERTER SERVICE FILES
# =========================
COPY converter-service/ .

# =========================
# COPY SHARED MODULE
# =========================
COPY shared/ ./shared/

# =========================
# INSTALL FFmpeg (REQUIRED)
# =========================
RUN apt-get update && apt-get install -y ffmpeg

# =========================
# INSTALL DEPENDENCIES
# =========================
RUN pip install -r requirements.txt

# =========================
# RUN CONVERTER SERVICE
# =========================
CMD ["python", "app.py"]