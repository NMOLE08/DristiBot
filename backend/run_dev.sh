#!/bin/bash

# Drishtikosh Backend Development Server
echo "Starting Drishtikosh Backend..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Run the FastAPI server with auto-reload
echo "Starting uvicorn server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
