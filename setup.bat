@echo off
REM Travel Planner AI - Windows Setup Script

echo 🌍 Setting up Travel Planner AI Development Environment
echo ==================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✅ Python is installed
python --version

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo ⚡ Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📚 Installing dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo ⚙️ Creating .env file from template...
    copy .env.example .env
    echo 📝 Please edit .env file and add your OpenAI API key
) else (
    echo ✅ .env file already exists
)

REM Create necessary directories
echo 📁 Creating additional directories...
if not exist logs mkdir logs
if not exist flask_session mkdir flask_session

echo.
echo 🎉 Setup completed successfully!
echo.
echo Next steps:
echo 1. Edit .env file and add your OpenAI API key
echo 2. Activate virtual environment:
echo    venv\Scripts\activate
echo 3. Run the application:
echo    python app.py
echo.
echo The application will be available at http://localhost:5000
echo.
pause