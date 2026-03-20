@echo off
REM Start Facebook Watcher - Comment Monitoring
REM This script monitors your Facebook posts for new comments

echo ============================================================
echo   FACEBOOK COMMENT MONITOR
echo ============================================================
echo.
echo This watcher will:
echo   - Check your Facebook posts every 5 minutes
echo   - Look for comments with keywords: urgent, invoice, payment, help
echo   - Create action files in /Needs_Action/ when comments found
echo   - Claude will draft responses for your approval
echo.
echo Starting Facebook Watcher...
echo.

cd /d "%~dp0"

REM Get page token from .env file
for /f "tokens=2 delims==" %%a in ('findstr "META_PAGE_ACCESS_TOKEN" .env') do set TOKEN=%%a

if "%TOKEN%"=="" (
    echo ERROR: META_PAGE_ACCESS_TOKEN not found in .env file!
    pause
    exit /b 1
)

python watchers\facebook_watcher.py . --page-token "%TOKEN%" --interval 300

pause
