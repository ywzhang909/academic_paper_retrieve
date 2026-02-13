@echo off
chcp 65001 >nul

:: Paper Acquisition Skills - Local Development Environment Startup Script (Windows)
:: Dependencies use Docker, frontend and backend run locally

echo ==========================================
echo Paper Acquisition Skills - Dev Environment
echo ==========================================
echo.

:: Save current directory and change to project root
pushd "%~dp0.."

:: Verify we're in the right directory
if not exist .env.example (
    echo [ERROR] Cannot find .env.example in %CD%
    popd
    pause
    exit /b 1
)

:: Check Docker
echo [1/7] Checking Docker status...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running
    echo Please start Docker Desktop
    popd
    pause
    exit /b 1
)
echo [OK] Docker is running
echo.

:: Create .env file
echo [2/7] Checking environment configuration...
if not exist .env (
    if exist .env.example (
        copy .env.example .env >nul
        echo [OK] Created .env file (copied from .env.example)
    ) else (
        echo [ERROR] .env.example not found
        popd
        pause
        exit /b 1
    )
) else (
    echo [OK] .env file already exists
)
echo.

:: Start infrastructure services
echo [3/7] Starting infrastructure services...
echo Starting PostgreSQL, Meilisearch, Redis...
docker-compose -f docker-compose.infra.yml up -d
if %errorlevel% neq 0 (
    echo [ERROR] Failed to start infrastructure services
    popd
    pause
    exit /b 1
)
echo [OK] Infrastructure services started
echo.

:: Wait for services to be ready
echo [4/7] Waiting for services to be ready...
echo Waiting for PostgreSQL...
:wait_postgres
docker exec pas-postgres pg_isready -U pas >nul 2>&1
if %errorlevel% neq 0 (
    timeout /t 1 /nobreak >nul
    goto wait_postgres
)
echo [OK] PostgreSQL is ready

echo Waiting for Meilisearch...
:wait_meili
curl -s http://localhost:7700/health >nul 2>&1
if %errorlevel% neq 0 (
    timeout /t 1 /nobreak >nul
    goto wait_meili
)
echo [OK] Meilisearch is ready

echo Waiting for Redis...
:wait_redis
docker exec pas-redis redis-cli ping >nul 2>&1
if %errorlevel% neq 0 (
    timeout /t 1 /nobreak >nul
    goto wait_redis
)
echo [OK] Redis is ready
echo.

:: Check uv and Python environment
echo [5/7] Checking Python environment...
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing uv...
    powershell -Command "Invoke-WebRequest -Uri https://astral.sh/uv/install.ps1 -UseBasicParsing | Invoke-Expression"
    set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
)

:: Create virtual environment
if not exist .venv (
    echo [INFO] Creating virtual environment...
    uv venv
)

:: Check and install Python dependencies
echo [INFO] Checking Python dependencies...
call .venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment
    popd
    pause
    exit /b 1
)

python -c "import fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing dependencies (first time may take a few minutes)...
    uv pip install -e ".[dev]"
)

echo [OK] Python environment is ready
echo.

:: Run database migrations
echo [6/7] Running database migrations...
call alembic upgrade head
if %errorlevel% equ 0 (
    echo [OK] Database migration completed
) else (
    echo [WARNING] Database migration failed, please check configuration
)
echo.

:: Check frontend environment
echo [7/7] Checking frontend environment...
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed
    echo Please install Node.js 20+: https://nodejs.org/
    popd
    pause
    exit /b 1
)

cd frontend
if not exist node_modules (
    echo [INFO] Installing frontend dependencies (first time may take a few minutes)...
    npm install
)

cd ..
echo [OK] Frontend environment is ready
echo.

echo ==========================================
echo [OK] Development environment is ready!
echo ==========================================
echo.
echo Service Status:
echo   [Running] PostgreSQL   (port: 5432)
echo   [Running] Meilisearch  (port: 7700)
echo   [Running] Redis        (port: 6379)
echo.
echo Startup Commands:
echo.
echo   [Terminal 1 - Start Backend]
echo   call .venv\Scripts\activate
echo   uvicorn paper_acquisition_skills.main:app --reload
echo.
echo   [Terminal 2 - Start Frontend]
echo   cd frontend
echo   npm run dev
echo.
echo Access URLs:
echo   Frontend:      http://localhost:3000
echo   Backend API:   http://localhost:8000
echo   API Docs:      http://localhost:8000/docs
echo   Health Check:  http://localhost:8000/health
echo.
echo Common Commands:
echo   scripts\dev-stop.bat     Stop infrastructure services
echo   scripts\dev-logs.bat     View service logs
echo   scripts\dev-status.bat   View service status
echo.
popd
pause
