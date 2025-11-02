@echo off
REM Run the VMSS Monitoring API locally for development

echo =========================================
echo Azure VMSS Monitoring - Local Development
echo =========================================
echo.

REM Check if .env exists
if not exist "..\backend\.env" (
    echo Creating .env file from template...
    copy "..\backend\.env.example" "..\backend\.env"
    echo.
    echo Please edit backend\.env and add your Azure credentials:
    echo   - AZURE_SUBSCRIPTION_ID
    echo   - APPLICATIONINSIGHTS_CONNECTION_STRING (optional)
    echo.
    echo Press any key after editing the .env file...
    pause
)

REM Check if virtual environment exists
if not exist "..\backend\venv" (
    echo Creating virtual environment...
    cd ..\backend
    python -m venv venv
    cd ..\scripts
)

REM Activate virtual environment
echo Activating virtual environment...
call ..\backend\venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
cd ..\backend
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt

REM Run the application
echo.
echo =========================================
echo Starting VMSS Monitoring API...
echo =========================================
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo Press Ctrl+C to stop
echo.

python app.py
