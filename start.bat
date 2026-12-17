@echo off
setlocal EnableExtensions EnableDelayedExpansion
title Pharmacy Fantasy Launcher

:: Absolute project directory (this file lives at the repo root)
set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"

echo ========================================================
echo       Pharmacy Fantasy - Service Launcher
echo ========================================================
echo.

call :ENSURE_ENV_FILES
call :LOAD_ROOT_ENV
call :APPLY_LOCAL_URLS

echo Select startup option:
echo   [1] Hybrid: Postgres+Redis in Docker, API+Frontend in CMD  [Default]
echo   [2] Hybrid + notification worker window
echo   [3] Start Backend API only (http://127.0.0.1:8000)
echo   [4] Start Frontend only (Next.js on http://localhost:3000)
echo   [5] Start notification worker only
echo   [6] Start Infra only (Postgres + Redis in Docker)
echo   [7] Start API + Frontend (migrate, assume DB/Redis already up)
echo   [8] Docker Compose up -d (quick start, no rebuild)
echo   [9] Docker full stack (build + start all 5 containers)
echo   [10] Docker update stack (rebuild + recreate, keep data)
echo   [11] Hybrid: DB+Redis in Docker, API on 0.0.0.0 + Frontend
echo   [12] Docker clean rebuild (down + build --no-cache + up -d)
echo   [13] Run Alembic migrations
echo   [14] Seed local demo users and catalogue
echo   [15] Docker Compose down (keep volumes)
echo.
if not "%~1"=="" (
    set "CHOICE=%~1"
    echo Using startup option from command line: !CHOICE!
) else (
    set /p CHOICE="Enter choice (1-15, press Enter for 1): "
)

if "%CHOICE%"=="" set CHOICE=1

if "%CHOICE%"=="1" goto START_HYBRID
if "%CHOICE%"=="2" goto START_HYBRID_WORKER
if "%CHOICE%"=="3" goto START_FASTAPI_ONLY
if "%CHOICE%"=="4" goto START_FRONTEND
if "%CHOICE%"=="5" goto START_WORKER_ONLY
if "%CHOICE%"=="6" goto START_INFRA_ONLY
if "%CHOICE%"=="7" goto START_API_AND_FRONTEND
if "%CHOICE%"=="8" goto START_DOCKER_QUICK
if "%CHOICE%"=="9" goto START_DOCKER_FULL
if "%CHOICE%"=="10" goto START_DOCKER_UPDATE
if "%CHOICE%"=="11" goto START_HYBRID_PUBLIC
if "%CHOICE%"=="12" goto START_DOCKER_CLEAN
if "%CHOICE%"=="13" goto RUN_MIGRATIONS_MENU
if "%CHOICE%"=="14" goto RUN_SEED_MENU
if "%CHOICE%"=="15" goto STOP_DOCKER

echo Invalid choice. Starting hybrid stack by default...
goto START_HYBRID

:START_HYBRID
set "LAUNCH_WORKER=0"
set "API_BIND_HOST=127.0.0.1"
goto HYBRID_COMMON

:START_HYBRID_WORKER
set "LAUNCH_WORKER=1"
set "API_BIND_HOST=127.0.0.1"
goto HYBRID_COMMON

:START_HYBRID_PUBLIC
set "LAUNCH_WORKER=0"
set "API_BIND_HOST=0.0.0.0"
goto HYBRID_COMMON

:HYBRID_COMMON
echo.
echo ========================================================
echo   Hybrid mode - Docker DB/Redis + local CMD apps
echo ========================================================
echo.
echo   Docker:   postgres (:15432), redis (:6379)
echo   CMD:      FastAPI (:8000), Next.js (:3000)
if "%LAUNCH_WORKER%"=="1" echo   CMD:      notification worker
echo.
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES
call :LOAD_ROOT_ENV
call :APPLY_LOCAL_URLS
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL

echo [1/6] Stopping Docker app containers so host ports stay free...
docker compose stop backend worker frontend >nul 2>&1

echo [2/6] Starting Postgres + Redis in Docker...
docker compose up -d postgres redis
if errorlevel 1 (
    echo [ERROR] Failed to start postgres/redis containers.
    goto END_FAIL
)

echo [3/6] Waiting for postgres + redis health...
call :WAIT_DB_REDIS_HEALTH
if errorlevel 1 (
    echo [ERROR] postgres/redis did not become healthy.
    goto END_FAIL
)

echo [4/6] Applying database migrations...
call :APPLY_LOCAL_URLS
call :RUN_MIGRATIONS_LOCAL
if errorlevel 1 (
    echo [ERROR] Alembic migrations failed.
    goto END_FAIL
)

echo [5/6] Launching local backend API + frontend...
call :LAUNCH_FASTAPI
call :LAUNCH_FRONTEND
if "%LAUNCH_WORKER%"=="1" call :LAUNCH_WORKER

echo [6/6] Hybrid services requested.
call :DOCKER_STATUS
goto DISPLAY_HYBRID_INFO

:START_FASTAPI_ONLY
echo.
echo Launching Backend FastAPI Server...
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL
call :APPLY_LOCAL_URLS
set "API_BIND_HOST=127.0.0.1"
call :LAUNCH_FASTAPI
goto DISPLAY_INFO

:START_FRONTEND
echo.
echo Launching Frontend Next.js App...
call :ENSURE_FRONTEND_DEPS
if errorlevel 1 goto END_FAIL
call :LAUNCH_FRONTEND
goto DISPLAY_INFO

:START_WORKER_ONLY
echo.
echo Launching notification worker...
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL
call :APPLY_LOCAL_URLS
call :LAUNCH_WORKER
goto DISPLAY_INFO

:START_INFRA_ONLY
echo.
echo ========================================================
echo   [6] Infra only - Postgres + Redis
echo ========================================================
echo.
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES

echo [1/2] Starting Postgres + Redis...
docker compose up -d postgres redis
if errorlevel 1 (
    echo [ERROR] Failed to start postgres/redis containers.
    goto END_FAIL
)

echo [2/2] Waiting for postgres + redis health...
call :WAIT_DB_REDIS_HEALTH
if errorlevel 1 (
    echo [WARNING] postgres/redis health check timed out; showing status anyway.
)

call :DOCKER_STATUS
echo.
echo ========================================================
echo   Infra is up
echo ========================================================
echo   - Postgres:       localhost:15432
echo   - Redis:          localhost:6379
echo.
echo   Next: option [13] migrations, then [7], [3] or [4].
echo ========================================================
echo.
pause
exit /b 0

:START_API_AND_FRONTEND
echo.
echo ========================================================
echo   [7] Backend API + Frontend (no Docker infra start)
echo ========================================================
echo.
echo   Backend:  python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
echo   Frontend: npm run dev
echo.
call :ENSURE_ENV_FILES
call :LOAD_ROOT_ENV
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL
call :ENSURE_FRONTEND_DEPS
if errorlevel 1 goto END_FAIL
call :APPLY_LOCAL_URLS
echo [1/3] Applying database migrations...
call :RUN_MIGRATIONS_LOCAL
if errorlevel 1 (
    echo [ERROR] Alembic migrations failed. Start Postgres first with option 6.
    goto END_FAIL
)
set "API_BIND_HOST=127.0.0.1"
echo [2/3] Launching Backend FastAPI Server (:8000)...
call :LAUNCH_FASTAPI
echo.
echo [3/3] Launching Frontend Next.js App (:3000)...
call :LAUNCH_FRONTEND
goto DISPLAY_INFO

:START_DOCKER_QUICK
echo.
echo [Docker] Quick start (compose up -d, no rebuild)...
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES
docker compose up -d
if errorlevel 1 (
    echo [ERROR] docker compose up failed.
    goto END_FAIL
)
call :WAIT_API_HEALTH
if errorlevel 1 (
    echo [WARNING] API health check timed out. Showing container status anyway.
)
call :RUN_MIGRATIONS_DOCKER
call :DOCKER_STATUS
goto DISPLAY_DOCKER_INFO

:START_DOCKER_FULL
echo.
echo ========================================================
echo   [9] Full Docker stack - build + start all containers
echo ========================================================
echo.
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES

echo [1/5] Stopping any previous Pharmacy Fantasy containers...
docker compose down --remove-orphans >nul 2>&1

echo [2/5] Building images (backend, worker, frontend)...
echo       This can take several minutes on first run.
docker compose build
if errorlevel 1 (
    echo [ERROR] docker compose build failed.
    goto END_FAIL
)

echo [3/5] Starting all services in detached mode...
docker compose up -d --remove-orphans
if errorlevel 1 (
    echo [ERROR] docker compose up failed.
    goto END_FAIL
)

echo [4/5] Waiting for API health (up to ~3 minutes)...
call :WAIT_API_HEALTH
if errorlevel 1 (
    echo [WARNING] API health check timed out. Showing container status anyway.
)

echo [5/5] Applying database migrations...
call :RUN_MIGRATIONS_DOCKER

call :DOCKER_STATUS
goto DISPLAY_DOCKER_INFO

:START_DOCKER_UPDATE
echo.
echo ========================================================
echo   [10] Update Docker stack from option [9]
echo ========================================================
echo.
echo   Rebuilds images with latest code, recreates containers,
echo   and keeps Postgres/Redis volumes (no full wipe).
echo.
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES

echo [1/4] Building updated images (uses cache when possible)...
docker compose build
if errorlevel 1 (
    echo [ERROR] docker compose build failed.
    goto END_FAIL
)

echo [2/4] Recreating containers with new images...
docker compose up -d --force-recreate --remove-orphans
if errorlevel 1 (
    echo [ERROR] docker compose up failed.
    goto END_FAIL
)

echo [3/4] Waiting for API health (up to ~3 minutes)...
call :WAIT_API_HEALTH
if errorlevel 1 (
    echo [WARNING] API health check timed out. Showing container status anyway.
)

echo [4/4] Applying database migrations...
call :RUN_MIGRATIONS_DOCKER

call :DOCKER_STATUS
goto DISPLAY_DOCKER_INFO

:START_DOCKER_CLEAN
echo.
echo ========================================================
echo   [12] Docker clean rebuild (no-cache)
echo ========================================================
echo.
echo   Steps:
echo     1) docker compose down
echo     2) docker compose build --no-cache
echo     3) docker compose up -d
echo   Volumes are kept. This does not wipe database data.
echo.
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
call :REQUIRE_COMPOSE_FILE
if errorlevel 1 goto END_FAIL
call :ENSURE_ENV_FILES

echo [1/5] docker compose down...
docker compose down
if errorlevel 1 (
    echo [ERROR] docker compose down failed.
    goto END_FAIL
)

echo [2/5] docker compose build --no-cache...
echo       This rebuilds all images from scratch and can take a long time.
docker compose build --no-cache
if errorlevel 1 (
    echo [ERROR] docker compose build --no-cache failed.
    goto END_FAIL
)

echo [3/5] docker compose up -d...
docker compose up -d
if errorlevel 1 (
    echo [ERROR] docker compose up -d failed.
    goto END_FAIL
)

echo [4/5] Waiting for API health (up to ~3 minutes)...
call :WAIT_API_HEALTH
if errorlevel 1 (
    echo [WARNING] API health check timed out. Showing container status anyway.
)

echo [5/5] Applying database migrations...
call :RUN_MIGRATIONS_DOCKER

call :DOCKER_STATUS
goto DISPLAY_DOCKER_INFO

:RUN_MIGRATIONS_MENU
echo.
echo Running Alembic migrations...
call :CHECK_DOCKER
if errorlevel 1 goto MIGRATE_LOCAL_FALLBACK
docker compose ps --status running --services 2>nul | findstr /I /C:"backend" >nul
if not errorlevel 1 (
    call :RUN_MIGRATIONS_DOCKER
    if errorlevel 1 goto END_FAIL
    echo [OK] Migrations applied in the backend container.
    pause
    exit /b 0
)

:MIGRATE_LOCAL_FALLBACK
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL
call :APPLY_LOCAL_URLS
call :RUN_MIGRATIONS_LOCAL
if errorlevel 1 goto END_FAIL
echo [OK] Local migrations applied.
pause
exit /b 0

:RUN_SEED_MENU
echo.
echo Seeding local demo data...
echo This is for local development only. Do not use in production.
call :CHECK_DOCKER >nul
docker compose ps --status running --services 2>nul | findstr /I /C:"backend" >nul
if not errorlevel 1 (
    docker compose exec backend python -m app.scripts.seed_demo_data
    if errorlevel 1 goto END_FAIL
    echo [OK] Demo seed completed in the backend container.
    pause
    exit /b 0
)
call :ENSURE_LOCAL_RUNTIME
if errorlevel 1 goto END_FAIL
call :APPLY_LOCAL_URLS
pushd "%PROJECT_DIR%backend"
"%PYTHON_EXE%" -m app.scripts.seed_demo_data
set "SEED_ERR=!errorlevel!"
popd
if not "!SEED_ERR!"=="0" goto END_FAIL
echo [OK] Local demo seed completed.
pause
exit /b 0

:STOP_DOCKER
echo.
echo Stopping Docker Compose services (volumes kept)...
call :CHECK_DOCKER
if errorlevel 1 goto END_FAIL
docker compose down
if errorlevel 1 goto END_FAIL
echo [OK] Stack stopped.
pause
exit /b 0

:ENSURE_ENV_FILES
if not exist "%PROJECT_DIR%.env" (
    if exist "%PROJECT_DIR%.env.example" (
        echo [INFO] Creating .env from .env.example...
        copy "%PROJECT_DIR%.env.example" "%PROJECT_DIR%.env" >nul
        echo [OK] Created .env - replace placeholder secrets before any shared use.
    ) else (
        echo [WARNING] .env missing and no .env.example found.
    )
)
if not exist "%PROJECT_DIR%backend\.env.local" (
    if exist "%PROJECT_DIR%backend\.env.local.example" (
        echo [INFO] Creating backend\.env.local from backend\.env.local.example...
        copy "%PROJECT_DIR%backend\.env.local.example" "%PROJECT_DIR%backend\.env.local" >nul
        echo [OK] Created backend\.env.local
    )
)
if not exist "%PROJECT_DIR%frontend\.env.local" (
    echo [INFO] Creating frontend\.env.local for local GraphQL...
    if exist "%PROJECT_DIR%frontend\.env.local.example" (
        copy "%PROJECT_DIR%frontend\.env.local.example" "%PROJECT_DIR%frontend\.env.local" >nul
    ) else (
        > "%PROJECT_DIR%frontend\.env.local" echo NEXT_PUBLIC_GRAPHQL_ENDPOINT=http://localhost:8000/graphql
        >> "%PROJECT_DIR%frontend\.env.local" echo NEXT_PUBLIC_GRAPHQL_URL=http://localhost:8000/graphql
    )
    echo [OK] Created frontend\.env.local
) else (
    findstr /I /C:"localhost:8000/graphql" /C:"127.0.0.1:8000/graphql" "%PROJECT_DIR%frontend\.env.local" >nul
    if errorlevel 1 (
        echo [INFO] Pointing frontend\.env.local at http://localhost:8000/graphql...
        if exist "%PROJECT_DIR%frontend\.env.local.example" (
            copy /Y "%PROJECT_DIR%frontend\.env.local.example" "%PROJECT_DIR%frontend\.env.local" >nul
        ) else (
            > "%PROJECT_DIR%frontend\.env.local" echo NEXT_PUBLIC_GRAPHQL_ENDPOINT=http://localhost:8000/graphql
            >> "%PROJECT_DIR%frontend\.env.local" echo NEXT_PUBLIC_GRAPHQL_URL=http://localhost:8000/graphql
        )
        echo [OK] Updated frontend\.env.local
    )
)
exit /b 0

:LOAD_ROOT_ENV
if not exist "%PROJECT_DIR%.env" exit /b 0
for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%PROJECT_DIR%.env") do (
    if not "%%A"=="" set "%%A=%%B"
)
exit /b 0

:APPLY_LOCAL_URLS
if not defined POSTGRES_PASSWORD set "POSTGRES_PASSWORD=change-me-local-only"
set "_need_host_db=0"
if not defined DATABASE_URL set "_need_host_db=1"
echo !DATABASE_URL! | findstr /I /C:"@postgres:" >nul
if not errorlevel 1 set "_need_host_db=1"
echo !DATABASE_URL! | findstr /I /C:"localhost:5432" /C:"127.0.0.1:5432" >nul
if not errorlevel 1 set "_need_host_db=1"
if "!_need_host_db!"=="1" (
    set "DATABASE_URL=postgresql+asyncpg://pharmacy:!POSTGRES_PASSWORD!@127.0.0.1:15432/pharmacy_fantasy"
)
set "REDIS_URL=redis://127.0.0.1:6379/0"
set "NEXT_PUBLIC_GRAPHQL_ENDPOINT=http://localhost:8000/graphql"
exit /b 0

:CHECK_DOCKER
where docker >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not on PATH.
    echo         Install Docker Desktop, then re-run this script.
    exit /b 1
)
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker daemon is not running.
    echo         Start Docker Desktop, wait until it is ready, then re-run.
    exit /b 1
)
docker compose version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] "docker compose" is unavailable.
    echo         Update Docker Desktop to a version with Compose V2.
    exit /b 1
)
echo [OK] Docker is available.
exit /b 0

:REQUIRE_COMPOSE_FILE
if not exist "%PROJECT_DIR%docker-compose.yml" (
    echo [ERROR] docker-compose.yml not found in %PROJECT_DIR%
    exit /b 1
)
exit /b 0

:WAIT_API_HEALTH
set /a _tries=0
:WAIT_API_LOOP
set /a _tries+=1
curl.exe -fsS "http://127.0.0.1:8000/health" >nul 2>&1
if not errorlevel 1 (
    echo [OK] API is healthy via http://127.0.0.1:8000/health
    exit /b 0
)
if !_tries! GEQ 36 (
    exit /b 1
)
timeout /t 5 /nobreak >nul
goto WAIT_API_LOOP

:WAIT_DB_REDIS_HEALTH
set /a _tries=0
:WAIT_DB_REDIS_LOOP
set /a _tries+=1
set "_db_ok=0"
set "_redis_ok=0"
docker compose exec -T postgres pg_isready -U pharmacy -d pharmacy_fantasy >nul 2>&1
if not errorlevel 1 set "_db_ok=1"
docker compose exec -T redis redis-cli ping 2>nul | findstr /I /C:"PONG" >nul
if not errorlevel 1 set "_redis_ok=1"
if "!_db_ok!"=="1" if "!_redis_ok!"=="1" (
    echo [OK] postgres and redis are healthy
    exit /b 0
)
if !_tries! GEQ 30 (
    echo [WARN] postgres_ok=!_db_ok! redis_ok=!_redis_ok!
    exit /b 1
)
timeout /t 2 /nobreak >nul
goto WAIT_DB_REDIS_LOOP

:DOCKER_STATUS
echo.
echo Container status:
docker compose ps
echo.
exit /b 0

:RESOLVE_PYTHON
set "PYTHON_EXE="
if exist "%PROJECT_DIR%backend\.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%PROJECT_DIR%backend\.venv\Scripts\python.exe"
    exit /b 0
)
if exist "%PROJECT_DIR%backend\venv\Scripts\python.exe" (
    set "PYTHON_EXE=%PROJECT_DIR%backend\venv\Scripts\python.exe"
    exit /b 0
)
if exist "%PROJECT_DIR%.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%PROJECT_DIR%.venv\Scripts\python.exe"
    exit /b 0
)
where python >nul 2>&1
if not errorlevel 1 (
    for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do (
        if not defined PYTHON_EXE set "PYTHON_EXE=%%P"
    )
)
if not defined PYTHON_EXE if exist "%LocalAppData%\Programs\Python\Python3127\python.exe" (
    set "PYTHON_EXE=%LocalAppData%\Programs\Python\Python3127\python.exe"
)
if not defined PYTHON_EXE (
    echo [ERROR] Python was not found. Install Python 3.12+ and re-run.
    exit /b 1
)
exit /b 0

:ENSURE_LOCAL_RUNTIME
call :RESOLVE_PYTHON
if errorlevel 1 exit /b 1
"%PYTHON_EXE%" -c "import fastapi,uvicorn,sqlalchemy,alembic,asyncpg,redis,pydantic_settings" >nul 2>&1
if not errorlevel 1 (
    echo [OK] Backend Python runtime: !PYTHON_EXE!
    exit /b 0
)
echo [INFO] Backend packages missing. Creating backend\.venv and installing...
call :RESOLVE_PYTHON
set "BASE_PYTHON=!PYTHON_EXE!"
if exist "%LocalAppData%\Programs\Python\Python3127\python.exe" (
    set "BASE_PYTHON=%LocalAppData%\Programs\Python\Python3127\python.exe"
)
"!BASE_PYTHON!" -m venv "%PROJECT_DIR%backend\.venv"
if errorlevel 1 (
    echo [ERROR] Failed to create backend\.venv
    exit /b 1
)
"%PROJECT_DIR%backend\.venv\Scripts\python.exe" -m pip install --upgrade pip
pushd "%PROJECT_DIR%backend"
"%PROJECT_DIR%backend\.venv\Scripts\python.exe" -m pip install -e ".[dev]"
set "PIP_ERR=!errorlevel!"
popd
if not "!PIP_ERR!"=="0" (
    echo [ERROR] pip install failed in backend\.venv
    exit /b 1
)
set "PYTHON_EXE=%PROJECT_DIR%backend\.venv\Scripts\python.exe"
echo [OK] Created backend\.venv
exit /b 0

:ENSURE_FRONTEND_DEPS
if not exist "%PROJECT_DIR%frontend\package.json" (
    echo [ERROR] Frontend package.json not found under frontend\
    exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm was not found. Install Node.js 20+ and re-run.
    exit /b 1
)
if not exist "%PROJECT_DIR%frontend\node_modules\next\package.json" (
    echo [INFO] Installing frontend dependencies...
    pushd "%PROJECT_DIR%frontend"
    call npm install
    set "NPM_ERR=!errorlevel!"
    popd
    if not "!NPM_ERR!"=="0" (
        echo [ERROR] npm install failed.
        exit /b 1
    )
)
echo [OK] Frontend dependencies are present.
exit /b 0

:RUN_MIGRATIONS_LOCAL
if not defined PYTHON_EXE call :RESOLVE_PYTHON
call :APPLY_LOCAL_URLS
pushd "%PROJECT_DIR%backend"
"%PYTHON_EXE%" -m alembic upgrade head
set "MIG_ERR=!errorlevel!"
popd
if not "!MIG_ERR!"=="0" exit /b 1
echo [OK] Alembic upgrade head completed.
exit /b 0

:RUN_MIGRATIONS_DOCKER
docker compose exec -T backend alembic upgrade head
if errorlevel 1 (
    echo [WARNING] Could not apply migrations in the backend container.
    echo           Run later with: docker compose exec backend alembic upgrade head
    exit /b 1
)
echo [OK] Alembic upgrade head completed in Docker.
exit /b 0

:LAUNCH_FASTAPI
if not defined API_BIND_HOST set "API_BIND_HOST=127.0.0.1"
if not defined PYTHON_EXE call :RESOLVE_PYTHON
set "BACKEND_DIR=%PROJECT_DIR%backend"
start "Pharmacy Fantasy - Backend API (:8000)" cmd /k "cd /d "%BACKEND_DIR%" && set "DATABASE_URL=%DATABASE_URL%" && set "REDIS_URL=%REDIS_URL%" && set "SECRET_KEY=%SECRET_KEY%" && set "ALLOWED_ORIGINS=%ALLOWED_ORIGINS%" && "%PYTHON_EXE%" -m uvicorn app.main:app --reload --host %API_BIND_HOST% --port 8000"
exit /b 0

:LAUNCH_WORKER
if not defined PYTHON_EXE call :RESOLVE_PYTHON
set "BACKEND_DIR=%PROJECT_DIR%backend"
start "Pharmacy Fantasy - Notification Worker" cmd /k "cd /d "%BACKEND_DIR%" && set "DATABASE_URL=%DATABASE_URL%" && set "REDIS_URL=%REDIS_URL%" && "%PYTHON_EXE%" -m app.workers.notification_worker & echo. & echo [NOTE] This worker module currently has no long-running loop. The window stays open so you can read the output. & pause"
exit /b 0

:LAUNCH_FRONTEND
call :ENSURE_FRONTEND_DEPS
if errorlevel 1 exit /b 1
set "FRONTEND_DIR=%PROJECT_DIR%frontend"
start "Pharmacy Fantasy - Frontend (Next.js :3000)" cmd /k "cd /d "%FRONTEND_DIR%" && set "NEXT_PUBLIC_GRAPHQL_ENDPOINT=http://localhost:8000/graphql" && npm run dev"
exit /b 0

:DISPLAY_INFO
echo.
echo ========================================================
echo   Services are starting in dedicated CMD windows!
echo ========================================================
echo   - Backend API:    http://127.0.0.1:8000
echo   - GraphQL:        http://127.0.0.1:8000/graphql
echo   - Health Check:   http://127.0.0.1:8000/health
echo   - Frontend App:   http://localhost:3000
echo ========================================================
echo   Press any key or close this window when done.
echo.
pause
exit /b 0

:DISPLAY_HYBRID_INFO
echo.
echo ========================================================
echo   Hybrid mode is up
echo ========================================================
echo   Docker:
echo   - Postgres:       localhost:15432
echo   - Redis:          localhost:6379
echo.
echo   Local CMD windows:
echo   - Backend API:    http://127.0.0.1:8000
echo   - GraphQL:        http://127.0.0.1:8000/graphql
echo   - Health Check:   http://127.0.0.1:8000/health
echo   - Frontend App:   http://localhost:3000
echo.
echo   Notes:
echo   - Docker backend/worker/frontend were stopped to free ports.
echo   - Local API uses Postgres on 15432 and Redis on 6379.
echo   - Stop Docker data services later with: docker compose stop postgres redis
echo ========================================================
echo   Press any key or close this window when done.
echo.
pause
exit /b 0

:DISPLAY_DOCKER_INFO
echo.
echo ========================================================
echo   Docker stack is up
echo ========================================================
echo   Services: postgres, redis, backend, worker, frontend
echo.
echo   App URLs:
echo   - Frontend:       http://localhost:3000
echo   - GraphQL:        http://127.0.0.1:8000/graphql
echo   - Health:         http://127.0.0.1:8000/health
echo.
echo   Host ports:
echo   - Postgres:       localhost:15432
echo   - Redis:          localhost:6379
echo   - Backend:        localhost:8000
echo   - Frontend:       localhost:3000
echo.
echo   Useful commands (from project root):
echo   - Status:         docker compose ps
echo   - Logs (all):     docker compose logs -f
echo   - Logs (backend): docker compose logs -f backend
echo   - Stop:           docker compose down
echo   - Seed:           start.bat then option 14
echo ========================================================
echo.
pause
exit /b 0

:END_FAIL
echo.
echo [FAILED] Fix the error above, then re-run start.bat.
echo.
pause
exit /b 1
