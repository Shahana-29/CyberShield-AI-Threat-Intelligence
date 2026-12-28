@echo off
if not exist venv\Scripts\python.exe (
  echo Virtual environment not found. Run setup commands from README.md first.
  pause
  exit /b 1
)
venv\Scripts\python.exe app.py
pause
