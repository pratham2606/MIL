#!/bin/bash

echo "========================================"
echo "    WAMIL Integrated System Startup"
echo "========================================"
echo

echo "Starting Python ML Service..."
cd server/ml_service
gnome-terminal --title="ML Service" -- bash -c "python start.py; exec bash" &
cd ../..

echo
echo "Waiting for ML service to initialize..."
sleep 5

echo
echo "Starting Node.js Backend..."
cd server
gnome-terminal --title="Backend Server" -- bash -c "npm run dev; exec bash" &
cd ..

echo
echo "Waiting for backend to initialize..."
sleep 5

echo
echo "Starting React Frontend..."
cd frontend
gnome-terminal --title="Frontend" -- bash -c "npm run dev; exec bash" &
cd ..

echo
echo "========================================"
echo "    All services are starting..."
echo "========================================"
echo
echo "Services will be available at:"
echo "- Frontend: http://localhost:5173"
echo "- Backend:  http://localhost:4000"
echo "- ML Service: http://localhost:5000"
echo

# Try to open browser (works on most Linux distributions)
if command -v xdg-open &> /dev/null; then
    echo "Opening frontend in browser..."
    xdg-open http://localhost:5173 &
elif command -v open &> /dev/null; then
    echo "Opening frontend in browser..."
    open http://localhost:5173 &
else
    echo "Please manually open http://localhost:5173 in your browser"
fi

echo
echo "System startup complete! Check the terminal windows for any errors."
echo
echo "Press Ctrl+C to stop all services..."
echo

# Wait for user to stop
trap 'echo "Stopping all services..."; pkill -f "python start.py"; pkill -f "npm run dev"; exit' INT
wait
