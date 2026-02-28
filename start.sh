#!/bin/bash
echo "Starting Data Pipeline Project..."

# Start Pipeline in background
echo "Starting Pipeline..."
python3 -u pipeline.py > pipeline.log 2>&1 &
PIPELINE_PID=$!
echo "Pipeline running with PID $PIPELINE_PID"

# Start Web Server
echo "Starting Dashboard Server..."
python3 app.py > app.log 2>&1 &
SERVER_PID=$!
echo "Server running with PID $SERVER_PID"

echo ""
echo "Project is running!"
echo "Dashboard: http://localhost:8000"
echo "Monitor logs with: tail -f pipeline.log"
echo ""
echo "Press CTRL+C to stop everything."

# Wait for user interrupt
trap "kill $PIPELINE_PID $SERVER_PID; exit" INT
wait
