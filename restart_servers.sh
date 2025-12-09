#!/bin/bash

# Define ports
BACKEND_PORT=8000
FRONTEND_PORT=3000

echo "🔄 Restarting Drishtikosh Servers..."

# Function to kill process on a port
kill_port() {
    local port=$1
    local pid=$(lsof -t -i:$port)
    if [ -n "$pid" ]; then
        echo "⚠️  Killing process $pid on port $port..."
        kill -9 $pid
        sleep 2
    else
        echo "✅ Port $port is free."
    fi
}

# Kill existing processes
kill_port $BACKEND_PORT
kill_port $FRONTEND_PORT

# Start Backend
echo "🚀 Starting Backend on port $BACKEND_PORT..."
cd backend
# Activate venv if it exists, otherwise assume system python
if [ -d "venv" ]; then
    source venv/bin/activate
fi
nohup uvicorn app.main:app --reload --host 0.0.0.0 --port $BACKEND_PORT > ../server.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend started with PID $BACKEND_PID"
cd ..

# Start Frontend
echo "🚀 Starting Frontend on port $FRONTEND_PORT..."
cd frontend
nohup python3 -m http.server $FRONTEND_PORT > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ Frontend started with PID $FRONTEND_PID"
cd ..

echo "🎉 Servers restarted successfully!"
echo "Backend logs: tail -f server.log"
echo "Frontend logs: tail -f frontend.log"
