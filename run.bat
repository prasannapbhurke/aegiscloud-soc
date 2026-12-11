@echo off
title AegisCloud SOC - Cloud Cybersecurity Log Monitoring & Threat Detection System
color 0B
cls

echo ===============================================================================
echo     AEGISCLOUD SOC -- CLOUD CYBERSECURITY MONITORING & THREAT DETECTION
echo ===============================================================================
echo.
echo  [*] Verifying Python environment...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  [!] ERROR: Python is not detected in your system PATH.
    echo      Please install Python 3.10+ and ensure "Add Python to PATH" is checked.
    echo.
    pause
    exit /b 1
)

echo  [*] Python is detected.
echo  [*] Checking database and compiling documentation PDF if needed...
python -c "import os; from core.engine import SOCEngine; SOCEngine(); os.system('python generate_pdf.py') if not os.path.exists('Cybersecurity_System_Guide.pdf') else None"

echo  [*] Starting AegisCloud SOC SIEM Server on http://localhost:8501 ...
echo.
echo  ===============================================================================
echo    STATUS: SOC ENGINE ACTIVE
echo    DASHBOARD URL: http://localhost:8501
echo    DOCUMENTATION: Cybersecurity_System_Guide.pdf (Included in project folder)
echo  ===============================================================================
echo.
echo  Opening dashboard in your default browser...
timeout /t 2 /nobreak >nul
start "" http://localhost:8501

python -m streamlit run app.py --server.port=8501 --server.headless=true

if %errorlevel% neq 0 (
    echo.
    echo  [!] Application stopped or encountered an issue.
    pause
)
