#!/bin/bash

# AutoRig Development Helper Script

set -e

COLOR_RED='\033[0;31m'
COLOR_GREEN='\033[0;32m'
COLOR_YELLOW='\033[1;33m'
COLOR_BLUE='\033[0;34m'
COLOR_NC='\033[0m' # No Color

print_header() {
    echo -e "${COLOR_BLUE}"
    echo "=================================="
    echo "  AutoRig 3D Character Generator"
    echo "=================================="
    echo -e "${COLOR_NC}"
}

print_status() {
    echo -e "${COLOR_GREEN}[INFO]${COLOR_NC} $1"
}

print_warning() {
    echo -e "${COLOR_YELLOW}[WARNING]${COLOR_NC} $1"
}

print_error() {
    echo -e "${COLOR_RED}[ERROR]${COLOR_NC} $1"
}

# 시스템 요구사항 확인
check_requirements() {
    print_status "Checking system requirements..."
    
    # Docker 설치 확인
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Docker Compose 설치 확인
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # NVIDIA Docker 설치 확인 (선택사항)
    if command -v nvidia-docker &> /dev/null; then
        print_status "NVIDIA Docker found. GPU acceleration will be available."
    else
        print_warning "NVIDIA Docker not found. GPU acceleration will not be available."
    fi
    
    print_status "System requirements check completed."
}

# 공유 디렉토리 권한 설정
setup_permissions() {
    print_status "Setting up shared directory permissions..."
    
    # 공유 디렉토리 생성 (이미 생성되어 있지만 확인)
    mkdir -p shared/{uploads,outputs,temp}
    
    # 권한 설정 (Docker 컨테이너에서 액세스 가능하도록)
    chmod -R 755 shared/
    
    print_status "Directory permissions set up successfully."
}

# 환경 파일 생성
create_env_file() {
    if [ ! -f .env ]; then
        print_status "Creating .env file..."
        cat > .env << EOF
# API Configuration
REACT_APP_API_URL=http://localhost:8000

# GPU Configuration
CUDA_VISIBLE_DEVICES=0

# Python Path
PYTHONPATH=/app

# Redis Configuration
REDIS_URL=redis://redis:6379

# Development Mode
DEBUG=true
EOF
        print_status ".env file created successfully."
    else
        print_status ".env file already exists."
    fi
}

# 전체 시스템 빌드
build_all() {
    print_status "Building all services..."
    docker-compose build --no-cache
    print_status "Build completed successfully."
}

# 전체 시스템 실행
start_all() {
    print_status "Starting all services..."
    docker-compose up -d
    
    # 서비스 시작 대기
    print_status "Waiting for services to start..."
    sleep 10
    
    # 서비스 상태 확인
    docker-compose ps
    
    print_status "Services started successfully!"
    print_status "Frontend: http://localhost:3000"
    print_status "Backend API: http://localhost:8000"
    print_status "API Documentation: http://localhost:8000/docs"
}

# 서비스 중지
stop_all() {
    print_status "Stopping all services..."
    docker-compose down
    print_status "All services stopped."
}

# 로그 확인
view_logs() {
    if [ -z "$1" ]; then
        print_status "Showing logs for all services..."
        docker-compose logs -f
    else
        print_status "Showing logs for service: $1"
        docker-compose logs -f "$1"
    fi
}

# 시스템 정리
cleanup() {
    print_status "Cleaning up system..."
    
    # 컨테이너 및 이미지 정리
    docker-compose down --rmi all --volumes --remove-orphans
    
    # 사용하지 않는 Docker 객체 정리
    docker system prune -f
    
    print_status "Cleanup completed."
}

# 개발 모드 실행
dev_mode() {
    print_status "Starting development environment..."
    
    # Backend 개발 모드
    if [ "$1" = "backend" ]; then
        print_status "Starting backend in development mode..."
        cd backend
        pip install -r requirements.txt
        uvicorn main:app --reload --host 0.0.0.0 --port 8000
    
    # Frontend 개발 모드
    elif [ "$1" = "frontend" ]; then
        print_status "Starting frontend in development mode..."
        cd frontend
        npm install
        npm start
    
    # 전체 개발 모드
    else
        print_status "Starting full development environment..."
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build
    fi
}

# 테스트 실행
run_tests() {
    print_status "Running tests..."
    
    # Backend 테스트
    print_status "Running backend tests..."
    docker-compose exec backend python -m pytest tests/ -v
    
    # Frontend 테스트
    print_status "Running frontend tests..."
    docker-compose exec frontend npm test -- --coverage --watchAll=false
    
    print_status "All tests completed."
}

# 헬프 메시지
show_help() {
    print_header
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  setup           Setup development environment"
    echo "  build           Build all Docker images"
    echo "  start           Start all services"
    echo "  stop            Stop all services"
    echo "  restart         Restart all services"
    echo "  logs [service]  View logs (optionally for specific service)"
    echo "  dev [service]   Start in development mode"
    echo "  test            Run all tests"
    echo "  cleanup         Clean up Docker resources"
    echo "  status          Show service status"
    echo "  help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 setup"
    echo "  $0 start"
    echo "  $0 logs backend"
    echo "  $0 dev frontend"
    echo ""
}

# 서비스 상태 확인
show_status() {
    print_status "Service status:"
    docker-compose ps
    
    print_status "System resources:"
    docker system df
}

# 메인 스크립트 로직
main() {
    case "$1" in
        setup)
            print_header
            check_requirements
            setup_permissions
            create_env_file
            print_status "Setup completed successfully!"
            ;;
        build)
            print_header
            build_all
            ;;
        start)
            print_header
            start_all
            ;;
        stop)
            print_header
            stop_all
            ;;
        restart)
            print_header
            stop_all
            start_all
            ;;
        logs)
            view_logs "$2"
            ;;
        dev)
            print_header
            dev_mode "$2"
            ;;
        test)
            print_header
            run_tests
            ;;
        cleanup)
            print_header
            cleanup
            ;;
        status)
            print_header
            show_status
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            show_help
            exit 1
            ;;
    esac
}

# 스크립트 실행
main "$@"