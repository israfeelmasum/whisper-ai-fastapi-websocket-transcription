# Use NVIDIA PyTorch container - includes CUDA, cuDNN, and PyTorch pre-configured
FROM nvcr.io/nvidia/pytorch:24.10-py3

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV NVIDIA_DISABLE_REQUIRE=1

WORKDIR /app

# Install ffmpeg for audio processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy and install requirements
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Upgrade torch to cu128 for sm_120 support
RUN pip uninstall -y torch torchaudio torchvision 2>/dev/null || true && \
    pip install --no-cache-dir --pre torch torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128

# Verify CUDA setup
RUN python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('Archs:', torch.cuda.get_arch_list())"

# Copy application code
COPY . /app

# Create required directories
RUN mkdir -p /app/uploads /app/models /app/logs

EXPOSE 8010

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8010"]
