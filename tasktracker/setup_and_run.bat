@echo off
echo.
echo  TaskTracker - Quick Setup
echo  =========================
echo.

echo [1/3] Installing Django...
pip install -r requirements.txt

echo.
echo [2/3] Setting up database...
python manage.py migrate

echo.
echo [3/3] Setup complete!
echo.
echo  Starting server at http://127.0.0.1:8000
echo  Press Ctrl+C to stop
echo.
python manage.py runserver
pause
