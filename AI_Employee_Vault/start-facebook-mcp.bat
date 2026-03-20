@echo off
REM Start Facebook MCP Server
REM This script starts the Facebook MCP HTTP server for AI Employee

echo ============================================================
echo   FACEBOOK MCP SERVER STARTER
echo ============================================================
echo.

cd /d "%~dp0"

echo Starting Facebook MCP Server on port 8812...
echo.

python mcp_servers\facebook_mcp_simple.py --port 8812

pause
