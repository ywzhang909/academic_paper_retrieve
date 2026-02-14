@echo off
chcp 65001 >nul

echo ==========================================
echo Paper Acquisition Skills - Dev Environment
echo ==========================================
echo.

pushd "%~dp0.."

if not exist .env.example goto err_no_env_example

echo [1/7] Checking Docker status...
docker info >nul 2>&1
if %errorlevel% neq 0 goto err_docker

echo [OK] Docker is running
echo.

echo [2/7] Checking environment configuration...
if exist .env goto step2_env_exists
if not exist .env.example goto step2_err_no_example
copy .env.example .env >nul
echo [OK] Created .env file from .env.example
goto step2_done

:step2_env_exists
echo [OK] .env file already exists
goto step2_done

:step2_err_no_example
echo [ERROR] .env.example not found
goto error_end

:step2_done
echo.

echo [3/7] Starting infrastructure services...
echo Starting PostgreSQL, Meilisearch, Redis...
docker-compose -f docker-compose.infra.yml up -d
if %errorlevel% neq 0 goto err_docker_compose
echo [OK] Infrastructure services started
echo.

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

echo [5/7] Checking Python environment...
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing uv...
    powershell -Command "Invoke-WebRequest -Uri https://astral.sh/uv/install.ps1 -UseBasicParsing | Invoke-Expression"
    set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
)

if not exist .venv (
    echo [INFO] Creating virtual environment...
    uv venv
)

echo [INFO] Checking Python dependencies...
set "PATH=%CD%\.venv\Scripts;%PATH%"
python -c "import fastapi"
if %errorlevel% neq 0 (
    echo [INFO] Installing dependencies...
    uv pip install -e ".[dev]"
)

echo [OK] Python environment is ready
echo.

echo [6/7] Running database migrations...
call alembic upgrade head
if %errorlevel% equ 0 (
    echo [OK] Database migration completed
) else (
    echo [WARNING] Database migration failed, please check configuration
)
echo.

echo [7/7] Checking frontend environment...
where node >nul 2>&1
if %errorlevel% neq 0 goto err_no_node

cd frontend
if not exist node_modules (
    echo [INFO] Installing frontend dependencies...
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
exit /b 0

:err_no_env_example
echo [ERROR] Cannot find .env.example in %CD%
goto error_end

:err_docker
echo [ERROR] Docker is not running
echo Please start Docker Desktop
goto error_end

:err_docker_compose
echo [ERROR] Failed to start infrastructure services
goto error_end

:err_no_node
echo [ERROR] Node.js is not installed
echo Please install Node.js 20+: https://nodejs.org/
goto error_end

:error_end
popd
pause
exit /b 1
