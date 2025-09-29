# AutoRig 3D Character Generator

얼굴 이미지에서 자동으로 3D 캐릭터를 생성하고 리깅하는 웹 애플리케이션입니다.

## 시스템 구성

- **Frontend**: React + Three.js (3D 뷰어)
- **Backend**: FastAPI (API 서버)
- **3D Generation**: PyTorch + Trellis (3D 모델 생성)
- **Auto Rigging**: Blender Python (자동 리깅)
- **Infrastructure**: Docker + Redis

## 디렉토리 구조

```
autoRig/
├── docker-compose.yml          # 전체 서비스 구성
├── backend/                    # FastAPI 백엔드
│   ├── main.py                # API 서버 메인
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # React 프론트엔드
│   ├── src/
│   │   ├── App.js
│   │   ├── components/
│   │   │   ├── CharacterViewer.js
│   │   │   └── ProgressTracker.js
│   │   └── ...
│   ├── Dockerfile
│   └── package.json
├── 3d-generation/             # 3D 캐릭터 생성 서비스
│   ├── character_generator.py
│   ├── Dockerfile
│   └── requirements.txt
├── auto-rigging/              # 자동 리깅 서비스
│   ├── autorig.py
│   ├── rigging_service.py
│   └── Dockerfile
└── shared/                    # 공유 데이터 디렉토리
    ├── uploads/              # 업로드된 이미지
    ├── outputs/              # 생성된 3D 모델
    └── temp/                 # 임시 파일
```

## 실행 방법

### 1. 전체 시스템 실행 (Docker Compose)

```bash
# 전체 서비스 빌드 및 실행
docker-compose up --build

# 백그라운드 실행
docker-compose up -d --build

# 로그 확인
docker-compose logs -f

# 서비스 중지
docker-compose down
```

### 2. 개별 서비스 실행 (개발용)

#### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend (React)
```bash
cd frontend
npm install
npm start
```

#### Redis (필요시)
```bash
docker run -p 6379:6379 redis:7-alpine
```

## 사용법

1. **웹 브라우저로 접속**: `http://localhost:3000`
2. **얼굴 이미지 업로드**: 드래그 앤 드롭 또는 클릭하여 선택
3. **3D 캐릭터 생성**: "3D 캐릭터 생성 시작" 버튼 클릭
4. **진행 상태 확인**: 실시간으로 생성 진행 상태를 확인
5. **결과 확인**: 3D 뷰어에서 생성된 캐릭터 확인 및 다운로드

## API 엔드포인트

- `POST /upload-face`: 얼굴 이미지 업로드 및 생성 작업 시작
- `GET /task-status/{task_id}`: 작업 진행 상태 확인
- `GET /download/{task_id}`: 완성된 3D 모델 다운로드

## 환경 요구사항

### 하드웨어
- **GPU**: NVIDIA GPU (CUDA 지원) - 3D 생성용
- **RAM**: 최소 8GB, 권장 16GB 이상
- **Storage**: 최소 10GB 여유 공간

### 소프트웨어
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **NVIDIA Docker**: GPU 사용 시 필요

## 개발 환경 설정

### GPU 지원 설정
```bash
# NVIDIA Docker 설치 (Ubuntu)
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

### 환경 변수
```bash
# .env 파일 생성 (선택사항)
REACT_APP_API_URL=http://localhost:8000
CUDA_VISIBLE_DEVICES=0
PYTHONPATH=/app
```

## 문제 해결

### 일반적인 문제들

1. **GPU 메모리 부족**
   - Docker Compose에서 GPU 메모리 제한 설정
   - 배치 크기 조정

2. **포트 충돌**
   - `docker-compose.yml`에서 포트 변경
   - 기존 서비스 중지 확인

3. **권한 문제**
   - `shared` 디렉토리 권한 확인
   - Docker 볼륨 권한 설정

### 로그 확인 방법
```bash
# 전체 서비스 로그
docker-compose logs

# 특정 서비스 로그
docker-compose logs backend
docker-compose logs character-generator
docker-compose logs auto-rigger
docker-compose logs frontend

# 실시간 로그 추적
docker-compose logs -f backend
```

## 확장 및 개선사항

### 단기 개선사항
- [ ] 더 정교한 얼굴 인식 및 전처리
- [ ] 다양한 캐릭터 스타일 옵션
- [ ] 애니메이션 프리셋 추가
- [ ] 모바일 UI 최적화

### 장기 개선사항
- [ ] 실시간 캐릭터 커스터마이징
- [ ] 음성 기반 립싱크
- [ ] VR/AR 지원
- [ ] 클라우드 배포 자동화

## 라이선스

MIT License

## 기여하기

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 지원

문의사항이나 버그 리포트는 Issues를 통해 제출해주세요.