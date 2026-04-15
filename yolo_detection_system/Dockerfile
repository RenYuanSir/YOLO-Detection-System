# Use PyTorch image that matches target environment as closely as possible.
# For Jetson Orin (ARM64 + CUDA 12.6), use NVIDIA NGC PyTorch iGPU image.
# Fallback: build on ubuntu:22.04 with CUDA runtime if this tag is unavailable locally.
FROM nvcr.io/nvidia/pytorch:25.02-py3-igpu

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies for OpenCV, depthai, and general runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libgomp1 \
    libusb-1.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and frontend assets
COPY app/ ./app/
COPY web/ ./web/
COPY models/ ./models/

# Ensure log directory exists
RUN mkdir -p /app/logs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
