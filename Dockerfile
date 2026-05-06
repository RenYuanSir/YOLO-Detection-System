# ============================================
# For Jetson Orin Nano production, use:
#   nvcr.io/nvidia/pytorch:25.02-py3-igpu
# For local x86_64 test, we bootstrap from an existing local image
# because Docker Hub TLS is unreachable from this environment.
# ============================================
FROM kill-backend:latest

# Re-install system libs that may be missing in the base image cache
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libgomp1 \
    libusb-1.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Use Tsinghua PyPI mirror for faster downloads
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple \
    && pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

# Upgrade pip and install / refresh all requirements
COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy updated application code
COPY app/ ./app/
COPY models/ ./models/

# Ensure directories exist
RUN mkdir -p /app/logs /app/uploads

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
