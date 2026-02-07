@echo off
echo ========================================
echo   AI Video Conference System
echo ========================================
echo.
echo Installing dependencies...
pip install websockets
echo.
echo Starting backend server...
echo - HTTP Server: http://localhost:8080
echo - WebSocket: ws://localhost:8765
echo - Conference Page: http://localhost:8080/conference.html
echo.
echo Press Ctrl+C to stop all servers
echo.
python backend_server.py