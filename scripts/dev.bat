@echo off
REM AutoRig Development Helper Script for Windows

setlocal enabledelayedexpansion

REM Colors for output
set "COLOR_RED=[91m"
set "COLOR_GREEN=[92m"
set "COLOR_YELLOW=[93m"
set "COLOR_BLUE=[94m"
set "COLOR_NC=[0m"

:print_header
echo %COLOR_BLUE%
echo ==================================
echo   AutoRig 3D Character Generator
echo ==================================
echo %COLOR_NC%
goto :eof

:print_status
echo %COLOR_GREEN%[INFO]%COLOR_NC% %~1
goto :eof

:print_warning
echo %COLOR_YELLOW%[WARNING]%COLOR_NC% %~1
goto :eof

:print_error
echo %COLOR_RED%[ERROR]%COLOR_NC% %~1
goto :eof

:check_requirements
call :print_status "Checking system requirements..."

REM Docker 설치 확인
docker --version >nul 2>&1
if !errorlevel! neq 0 (
    call :print_error "Docker is not installed. Please install Docker Desktop first."
    exit /b 1
)

REM Docker Compose 설치 확인
docker-compose --version >nul 2>&1
if !errorlevel! neq 0 (
    call :print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit /b 1
)

call :print_status "System requirements check completed."
goto :eof

:setup_permissions
call :print_status "Setting up shared directory permissions..."

REM 공유 디렉토리 생성
if not exist "shared\uploads" mkdir "shared\uploads"
if not exist "shared\outputs" mkdir "shared\outputs"
if not exist "shared\temp" mkdir "shared\temp"

call :print_status "Directory permissions set up successfully."
goto :eof

:create_env_file
if not exist ".env" (
    call :print_status "Creating .env file..."
    (
        echo # API Configuration
        echo REACT_APP_API_URL=http://localhost:8000
        echo.
        echo # GPU Configuration
        echo CUDA_VISIBLE_DEVICES=0
        echo.
        echo # Python Path
        echo PYTHONPATH=/app
        echo.
        echo # Redis Configuration
        echo REDIS_URL=redis://redis:6379
        echo.
        echo # Development Mode
        echo DEBUG=true
    ) > .env
    call :print_status ".env file created successfully."
) else (
    call :print_status ".env file already exists."
)
goto :eof

:build_all
call :print_status "Building all services..."
docker-compose build --no-cache
call :print_status "Build completed successfully."
goto :eof

:start_all
call :print_status "Starting all services..."
docker-compose up -d

REM 서비스 시작 대기
call :print_status "Waiting for services to start..."
timeout /t 10 /nobreak >nul

REM 서비스 상태 확인
docker-compose ps

call :print_status "Services started successfully!"
call :print_status "Frontend: http://localhost:3000"
call :print_status "Backend API: http://localhost:8000"
call :print_status "API Documentation: http://localhost:8000/docs"
goto :eof

:stop_all
call :print_status "Stopping all services..."
docker-compose down
call :print_status "All services stopped."
goto :eof

:view_logs
if "%~1"=="" (
    call :print_status "Showing logs for all services..."
    docker-compose logs -f
) else (
    call :print_status "Showing logs for service: %~1"
    docker-compose logs -f "%~1"
)
goto :eof

:cleanup
call :print_status "Cleaning up system..."

REM 컨테이너 및 이미지 정리
docker-compose down --rmi all --volumes --remove-orphans

REM 사용하지 않는 Docker 객체 정리
docker system prune -f

call :print_status "Cleanup completed."
goto :eof

:dev_mode
call :print_status "Starting development environment..."

if "%~1"=="backend" (
    call :print_status "Starting backend in development mode..."
    cd backend
    pip install -r requirements.txt
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
) else if "%~1"=="frontend" (
    call :print_status "Starting frontend in development mode..."
    cd frontend
    npm install
    npm start
) else (
    call :print_status "Starting full development environment..."
    docker-compose up --build
)
goto :eof

:run_tests
call :print_status "Running tests..."

call :print_status "Running backend tests..."
docker-compose exec backend python -m pytest tests/ -v

call :print_status "Running frontend tests..."
docker-compose exec frontend npm test -- --coverage --watchAll=false

call :print_status "All tests completed."
goto :eof

:show_help
call :print_header
echo Usage: %~n0 [COMMAND]
echo.
echo Commands:
echo   setup           Setup development environment
echo   build           Build all Docker images
echo   start           Start all services
echo   stop            Stop all services
echo   restart         Restart all services
echo   logs [service]  View logs (optionally for specific service)
echo   dev [service]   Start in development mode
echo   test            Run all tests
echo   cleanup         Clean up Docker resources
echo   status          Show service status
echo   help            Show this help message
echo.
echo Examples:
echo   %~n0 setup
echo   %~n0 start
echo   %~n0 logs backend
echo   %~n0 dev frontend
echo.
goto :eof

:show_status
call :print_status "Service status:"
docker-compose ps

call :print_status "System resources:"
docker system df
goto :eof

REM 메인 스크립트 로직
if "%~1"=="setup" (
    call :print_header
    call :check_requirements
    call :setup_permissions
    call :create_env_file
    call :print_status "Setup completed successfully!"
) else if "%~1"=="build" (
    call :print_header
    call :build_all
) else if "%~1"=="start" (
    call :print_header
    call :start_all
) else if "%~1"=="stop" (
    call :print_header
    call :stop_all
) else if "%~1"=="restart" (
    call :print_header
    call :stop_all
    call :start_all
) else if "%~1"=="logs" (
    call :view_logs "%~2"
) else if "%~1"=="dev" (
    call :print_header
    call :dev_mode "%~2"
) else if "%~1"=="test" (
    call :print_header
    call :run_tests
) else if "%~1"=="cleanup" (
    call :print_header
    call :cleanup
) else if "%~1"=="status" (
    call :print_header
    call :show_status
) else if "%~1"=="help" (
    call :show_help
) else if "%~1"=="-h" (
    call :show_help
) else if "%~1"=="--help" (
    call :show_help
) else (
    call :show_help
    exit /b 1
)