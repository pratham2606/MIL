@echo off
echo ========================================
echo    WAMIL Integrated System Startup
echo ========================================
echo.

echo Starting Python ML Service...
cd server\ml_service
start "ML Service" cmd /k "python start.py"
cd ..\..

echo.
echo Waiting for ML service to initialize...
timeout /t 5 /nobreak > nul

echo.
echo Starting Node.js Backend...
cd server
start "Backend Server" cmd /k "npm run dev"
cd ..

echo.
echo Waiting for backend to initialize...
timeout /t 5 /nobreak > nul

echo.
echo Starting React Frontend...
cd frontend
start "Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo    All services are starting...
echo ========================================
echo.
echo Services will be available at:
echo - Frontend: http://localhost:5173
echo - Backend:  http://localhost:4000
echo - ML Service: http://localhost:5000
echo.
echo Press any key to open the frontend in your browser...
pause > nul

start http://localhost:5173

echo.
echo System startup complete! Check the command windows for any errors.
echo.
pause
