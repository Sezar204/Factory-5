# ============================================================
# 🚀 AI-EOS One-Click Startup Script
# ============================================================

param(
    [switch]$Stop,
    [switch]$Help
)

if ($Help) {
    Write-Host ""
    Write-Host "🚀 AI-EOS One-Click Startup Script"
    Write-Host "===================================="
    Write-Host ""
    Write-Host "Usage:"
    Write-Host "  .\run.ps1          - Start all services"
    Write-Host "  .\run.ps1 -Stop    - Stop all services"
    Write-Host "  .\run.ps1 -Help    - Show this help"
    Write-Host ""
    exit 0
}

# ============================================================
# إيقاف جميع الخدمات
# ============================================================
if ($Stop) {
    Write-Host ""
    Write-Host "⏹️  Stopping all services..." -ForegroundColor Yellow
    
    # إيقاف Backend
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
    
    # إيقاف Frontend
    Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*ai-eos*" } | Stop-Process -Force
    
    # إيقاف Docker Compose
    docker-compose -f "D:\Factory 5\ai-eos\infra\docker\docker-compose.yml" down 2>$null
    
    Write-Host "✅ All services stopped" -ForegroundColor Green
    exit 0
}

# ============================================================
# بدء Backend
# ============================================================
function Start-Backend {
    Write-Host ""
    Write-Host "🚀 Starting Backend..." -ForegroundColor Cyan
    
    $backendDir = "D:\Factory 5\ai-eos\services\template-service"
    
    # فتح نافذة جديدة لـ Backend
    Start-Process powershell -ArgumentList @"
cd "$backendDir"
Write-Host "🚀 AI-EOS Backend" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8001
"@ -WindowStyle Normal
    
    Write-Host "✅ Backend started on http://localhost:8001" -ForegroundColor Green
}

# ============================================================
# بدء Frontend
# ============================================================
function Start-Frontend {
    Write-Host ""
    Write-Host "🚀 Starting Frontend..." -ForegroundColor Cyan
    
    $frontendDir = "D:\Factory 5\ai-eos\apps\web"
    
    # فتح نافذة جديدة لـ Frontend
    Start-Process powershell -ArgumentList @"
cd "$frontendDir"
Write-Host "🚀 AI-EOS Frontend" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
pnpm run dev
"@ -WindowStyle Normal
    
    Write-Host "✅ Frontend started on http://localhost:5173" -ForegroundColor Green
}

# ============================================================
# بدء Database (Docker)
# ============================================================
function Start-Database {
    Write-Host ""
    Write-Host "🚀 Starting Database..." -ForegroundColor Cyan
    
    $dockerDir = "D:\Factory 5\ai-eos\infra\docker"
    
    # تشغيل Docker Compose
    $process = Start-Process -FilePath "docker-compose" -ArgumentList "-f $dockerDir\docker-compose.yml up -d" -Wait -PassThru -NoNewWindow
    
    if ($process.ExitCode -eq 0) {
        Write-Host "✅ Database started (PostgreSQL + Redis)" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Database may already be running" -ForegroundColor Yellow
    }
}

# ============================================================
# فتح المتصفح
# ============================================================
function Open-Browser {
    Write-Host ""
    Write-Host "🌐 Opening browser..." -ForegroundColor Cyan
    
    Start-Sleep -Seconds 3
    Start-Process "http://localhost:5173"
}

# ============================================================
# شاشة الترحيب
# ============================================================
function Show-Welcome {
    Clear-Host
    Write-Host ""
    Write-Host "╔═══════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║                                                                   ║" -ForegroundColor Cyan
    Write-Host "║   🚀 AI-EOS - Artificial Intelligence Enterprise Operating System  ║" -ForegroundColor Cyan
    Write-Host "║                                                                   ║" -ForegroundColor Cyan
    Write-Host "║   Human-Centered Decision Intelligence Platform                   ║" -ForegroundColor Cyan
    Write-Host "║                                                                   ║" -ForegroundColor Cyan
    Write-Host "╚═══════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "📋 Starting all services..." -ForegroundColor Yellow
    Write-Host ""
}

# ============================================================
# الوظيفة الرئيسية
# ============================================================
function Main {
    Show-Welcome
    
    # بدء Database
    Start-Database
    
    # بدء Backend
    Start-Backend
    
    # بدء Frontend
    Start-Frontend
    
    # انتظار قليل ثم فتح المتصفح
    Start-Sleep -Seconds 5
    Open-Browser
    
    Write-Host ""
    Write-Host "╔═══════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
    Write-Host "║                                                                   ║" -ForegroundColor Green
    Write-Host "║   ✅ AI-EOS is running!                                           ║" -ForegroundColor Green
    Write-Host "║                                                                   ║" -ForegroundColor Green
    Write-Host "║   🔗 Backend:  http://localhost:8001                             ║" -ForegroundColor Green
    Write-Host "║   🔗 Frontend: http://localhost:5173                             ║" -ForegroundColor Green
    Write-Host "║   🔗 Swagger:  http://localhost:8001/docs                        ║" -ForegroundColor Green
    Write-Host "║                                                                   ║" -ForegroundColor Green
    Write-Host "║   🔐 Login: admin / admin123                                     ║" -ForegroundColor Green
    Write-Host "║                                                                   ║" -ForegroundColor Green
    Write-Host "╚═══════════════════════════════════════════════════════════════════╝" -ForegroundColor Green
    Write-Host ""
    Write-Host "📝 To stop all services, run: .\run.ps1 -Stop" -ForegroundColor Yellow
    Write-Host ""
}

# تشغيل
Main