@echo off
title AI-EOS - One-Click Startup

echo ============================================================
echo 🚀 AI-EOS - Artificial Intelligence Enterprise Operating System
echo ============================================================
echo.
echo Starting all services...
echo.

REM # بدء Database (Docker)
echo [1/3] Starting Database (PostgreSQL + Redis)...
cd /d "D:\Factory 5\ai-eos\infra\docker"
docker-compose up -d
echo ✅ Database started
echo.

REM # بدء Backend
echo [2/3] Starting Backend...
start "AI-EOS Backend" powershell -NoExit -Command "cd 'D:\Factory 5\ai-eos\services\template-service'; Write-Host '🚀 AI-EOS Backend' -ForegroundColor Green; python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8001"
echo ✅ Backend started on http://localhost:8001
echo.

REM # بدء Frontend
echo [3/3] Starting Frontend...
start "AI-EOS Frontend" powershell -NoExit -Command "cd 'D:\Factory 5\ai-eos\apps\web'; Write-Host '🚀 AI-EOS Frontend' -ForegroundColor Green; pnpm run dev"
echo ✅ Frontend started on http://localhost:5173
echo.

REM # فتح المتصفح
timeout /t 5 /nobreak > nul
start http://localhost:5173

echo.
echo ============================================================
echo ✅ AI-EOS is running!
echo ============================================================
echo.
echo 🔗 Backend:  http://localhost:8001
echo 🔗 Frontend: http://localhost:5173
echo 🔗 Swagger:  http://localhost:8001/docs
echo.
echo 🔐 Login: admin / admin123
echo.
echo 📝 To stop: Close the PowerShell windows
echo ============================================================