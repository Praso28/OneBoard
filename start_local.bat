@echo off
echo Starting OneBoard Infrastructure...
docker-compose up -d postgres nats qdrant

echo Waiting for infrastructure to be ready...
timeout /t 5 /nobreak

echo Starting Backend API...
start cmd /k "cd backend && call venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo Starting General Worker Service...
start cmd /k "cd backend && call venv\Scripts\activate && python worker_service.py --role *"

echo Starting Frontend...
start cmd /k "cd frontend && npm start"

echo All services started! Check http://localhost:3000
