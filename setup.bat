@echo off
REM Abdi Smart Shop - Windows Setup Script
REM This batch file automates the setup process on Windows

echo 🏪 Welcome to Abdi Smart Shop Setup!
echo ==================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📚 Installing dependencies...
pip install -r requirements.txt

REM Database migrations
echo 🗄️  Setting up database...
python manage.py makemigrations
python manage.py migrate

REM Create superuser
echo 👤 Creating admin user...
echo Please create an admin account:
python manage.py createsuperuser

REM Collect static files
echo 📁 Collecting static files...
python manage.py collectstatic --noinput

REM Load sample data (optional)
set /p load_sample="🎯 Would you like to load sample data? (y/n): "
if /i "%load_sample%"=="y" (
    if exist "fixtures\sample_data.json" (
        python manage.py loaddata fixtures/sample_data.json
        echo ✅ Sample data loaded successfully!
    ) else (
        echo ⚠️  Sample data file not found, skipping...
    )
)

REM Run tests
echo 🧪 Running tests...
python manage.py test

echo.
echo 🎉 Setup completed successfully!
echo ================================
echo To start the development server, run:
echo   python manage.py runserver
echo.
echo Then visit: http://127.0.0.1:8000/
echo Admin panel: http://127.0.0.1:8000/admin/
echo.
echo Happy inventory managing! 📊

pause