@echo off
echo ========================================
echo  StockFlow Pro - GitHub Upload
echo ========================================
echo.

echo Checking Git installation...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Git is not installed!
    echo.
    echo Please install Git first:
    echo 1. Visit: https://git-scm.com/download/win
    echo 2. Download and install Git for Windows
    echo 3. Restart PowerShell and run this script again
    echo.
    pause
    exit /b 1
)

echo ✅ Git is installed!
echo.

echo Setting up Git repository...
git init

echo Adding remote repository...
git remote add origin https://github.com/HilikiahManyasi/StockFlow-Pro.git

echo Staging all files...
git add .

echo Creating commit...
git commit -m "Initial commit: Complete StockFlow Pro inventory management system

Features:
- Django 4.2 backend with PostgreSQL (Supabase)
- Professional dashboard with analytics  
- Complete inventory management system
- Sales tracking and reporting
- Responsive Bootstrap 5 design
- User authentication and admin panel
- Excel export functionality
- Demo version for offline presentation
- Kenyan business focused (KES currency)
- Cloud database configuration
- Mobile-friendly responsive design"

echo Setting main branch...
git branch -M main

echo Pushing to GitHub...
echo ⚠️  You will need to enter your GitHub credentials:
echo    Username: HilikiahManyasi
echo    Password: Use Personal Access Token (not regular password)
echo.
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  🎉 SUCCESS! Repository uploaded!
    echo ========================================
    echo.
    echo Your project is now available at:
    echo https://github.com/HilikiahManyasi/StockFlow-Pro
    echo.
    echo Next steps:
    echo 1. Visit the repository URL above
    echo 2. Add screenshots to showcase features
    echo 3. Star your own repository ⭐
    echo 4. Share with friends and potential employers!
    echo.
) else (
    echo.
    echo ❌ Upload failed. Common solutions:
    echo 1. Check your internet connection
    echo 2. Verify GitHub username/token
    echo 3. Make sure repository exists on GitHub
    echo.
    echo For detailed help, see: GITHUB_SETUP.md
    echo.
)

pause