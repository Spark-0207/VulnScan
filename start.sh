#!/bin/bash

echo "Starting VulnScan Application..."
echo ""

echo "[1/2] Starting Backend Server..."
cd backend
python3 app.py &
BACKEND_PID=$!

sleep 5

echo "[2/2] Starting Frontend Server..."
cd ../frontend
npm start &
FRONTEND_PID=$!

echo ""
echo "VulnScan is running!"
echo "Backend: http://localhost:5000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
