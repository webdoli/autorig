FROM nvidia/cuda:12.1.1-devel-ubuntu22.04

WORKDIR /app

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    git \
    wget \
    curl \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Python 심볼릭 링크 생성
RUN ln -s /usr/bin/python3 /usr/bin/python

# pip 업그레이드
RUN python -m pip install --upgrade pip

# PyTorch 설치 (CUDA 지원)
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Python 의존성 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY . .

# 환경 변수 설정
ENV PYTHONPATH=/app
ENV CUDA_VISIBLE_DEVICES=0

# GPU 테스트를 위한 스크립트 생성
RUN echo '#!/bin/bash\necho "Testing CUDA..."\npython -c "import torch; print(f\"CUDA available: {torch.cuda.is_available()}\"); print(f\"GPU count: {torch.cuda.device_count()}\")"\nexec "$@"' > /entrypoint.sh && chmod +x /entrypoint.sh

# 포트 노출
EXPOSE 8001

ENTRYPOINT ["/entrypoint.sh"]
CMD ["python", "character_generator.py"]