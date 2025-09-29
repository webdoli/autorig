FROM ubuntu:22.04

WORKDIR /app

# 환경 변수 설정
ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=:99

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y \
    blender \
    xvfb \
    python3 \
    python3-pip \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python 의존성 설치
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Blender 버전 확인 및 Python 모듈 경로 설정
RUN blender --version

# Virtual display 설정 스크립트
RUN echo '#!/bin/bash\nXvfb :99 -screen 0 1024x768x24 > /dev/null 2>&1 &\nexec "$@"' > /entrypoint.sh && chmod +x /entrypoint.sh

# 애플리케이션 코드 복사
COPY . .

# Blender Python 스크립트 실행 권한 부여
RUN chmod +x autorig.py

# 테스트 스크립트 생성
RUN echo '#!/bin/bash\necho "Testing Blender..."\nblender --version\necho "Testing Python in Blender..."\nblender --background --python-expr "import bpy; print(f\"Blender version: {bpy.app.version}\")"' > /test.sh && chmod +x /test.sh

# 포트 노출
EXPOSE 5001

ENTRYPOINT ["/entrypoint.sh"]
CMD ["python3", "rigging_server.py"]