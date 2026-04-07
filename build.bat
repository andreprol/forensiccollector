@echo off
chcp 65001 >nul 2>&1
REM ============================================
REM Forensic Collector - Script de Build (Windows)
REM ============================================
REM
REM IMPORTANTE: Execute este script de uma das seguintes formas:
REM   1. Clique duplo no arquivo build.bat
REM   2. No CMD: build.bat
REM   3. No PowerShell: .\build.bat
REM   4. No PowerShell: cmd /c build.bat
REM
REM NAO funciona no Git Bash/MINGW64. Use CMD ou PowerShell.
REM ============================================

echo ========================================
echo   Forensic Collector - Build Script
echo ========================================
echo.

REM Verificar se Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no PATH!
    echo Instale Python 3.10+ e marque "Add Python to PATH"
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Atualizando pip...
python -m pip install --upgrade pip
echo.

echo [2/4] Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias!
    echo Tente manualmente: pip install -r requirements.txt
    pause
    exit /b 1
)
echo.

echo [3/4] Instalando PyInstaller...
pip install pyinstaller
echo.

echo [4/4] Compilando executavel...
pyinstaller --noconfirm --onefile --windowed ^
    --name "ForensicCollector" ^
    --add-data "modules;modules" ^
    --add-data "assets;assets" ^
    --hidden-import customtkinter ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import reportlab ^
    --hidden-import pymediainfo ^
    --hidden-import PyPDF2 ^
    --collect-all customtkinter ^
    main.py

if errorlevel 1 (
    echo.
    echo [ERRO] Falha na compilacao!
    echo Veja o arquivo COMANDOS_MANUAIS.txt para instrucoes alternativas.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Build concluido com sucesso!
echo   Executavel em: dist\ForensicCollector.exe
echo ========================================
echo.
pause
