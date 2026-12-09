@echo off
echo Loading .env...
for /f "tokens=1,* delims==" %%a in ('findstr /v /b "#" .env') do set "%%a=%%b"

echo Starting AI Service (FastAPI / Uvicorn on port 8000)...
cd ai-service
call .venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
