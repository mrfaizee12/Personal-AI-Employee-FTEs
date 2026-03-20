@echo off
REM Start All AI Employee Services
REM Gold Tier - Complete Setup

echo ============================================================
echo   AI EMPLOYEE - GOLD TIER
echo   Starting All Services
echo ============================================================
echo.

cd /d "%~dp0"

echo Starting services...
echo.

REM Terminal 1: Facebook MCP Server
echo [1/4] Starting Facebook MCP Server...
start "Facebook MCP Server" python mcp_servers\facebook_mcp_simple.py --port 8812
timeout /t 2 /nobreak >nul

REM Terminal 2: Facebook Watcher
echo [2/4] Starting Facebook Watcher...
for /f "tokens=2 delims==" %%a in ('findstr "META_PAGE_ACCESS_TOKEN" .env') do set TOKEN=%%a
if not "%TOKEN%"=="" (
    start "Facebook Watcher" python watchers\facebook_watcher.py . --page-token "%TOKEN%" --interval 300
    echo       ✅ Facebook Watcher started
) else (
    echo       ⚠️  Facebook token not found, skipping watcher
)
timeout /t 2 /nobreak >nul

REM Terminal 3: Odoo MCP Server
echo [3/4] Starting Odoo MCP Server...
start "Odoo MCP Server" python mcp_servers\odoo_mcp_simple.py --port 8811
timeout /t 2 /nobreak >nul

REM Terminal 4: Orchestrator
echo [4/4] Starting Orchestrator...
start "Orchestrator" python orchestrator.py . --continuous --interval 60
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo   ✅ ALL SERVICES STARTED!
echo ============================================================
echo.
echo Running Services:
echo   1. Facebook MCP Server    (port 8812)
echo   2. Facebook Watcher       (every 5 min)
echo   3. Odoo MCP Server        (port 8811)
echo   4. Orchestrator           (every 60 sec)
echo.
echo Check system tray for running terminals
echo.
echo To stop all services:
echo   taskkill /F /IM python.exe
echo.
echo ============================================================

pause
