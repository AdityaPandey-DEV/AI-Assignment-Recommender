#!/bin/bash

# AI Assignment Recommender Startup Script

echo "🚀 Starting AI Assignment Recommender System..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16 or higher."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Install Node.js dependencies
echo "📥 Installing Node.js dependencies..."
cd frontend
npm install
cd ..

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️ Creating .env file from template..."
    cp env.example .env
    echo "📝 Please edit .env file with your API keys before running the application."
fi

echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "1. Edit .env file with your API keys"
echo "2. Run: ./start.sh run"
echo ""
echo "Available commands:"
echo "  ./start.sh run     - Start both backend and frontend"
echo "  ./start.sh backend - Start only backend"
echo "  ./start.sh frontend- Start only frontend"
echo "  ./start.sh setup   - Setup dependencies (this command)"

# Handle run command
if [ "$1" = "run" ]; then
    echo "🚀 Starting both backend and frontend..."
    
    # Start backend in background
    echo "🔧 Starting backend server..."
    cd backend
    python main.py &
    BACKEND_PID=$!
    cd ..
    
    # Wait a moment for backend to start
    sleep 3
    
    # Start frontend
    echo "🎨 Starting frontend server..."
    cd frontend
    npm start &
    FRONTEND_PID=$!
    cd ..
    
    echo "✅ Both servers are running!"
    echo "Backend: http://localhost:8000"
    echo "Frontend: http://localhost:3000"
    echo "API Docs: http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop both servers"
    
    # Wait for user to stop
    wait $BACKEND_PID $FRONTEND_PID

elif [ "$1" = "backend" ]; then
    echo "🔧 Starting backend server..."
    cd backend
    python main.py

elif [ "$1" = "frontend" ]; then
    echo "🎨 Starting frontend server..."
    cd frontend
    npm start
fi
