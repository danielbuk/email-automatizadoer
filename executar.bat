@echo off
chcp 65001 >nul
title Upload DICON.PDF para GitHub

echo.
echo ========================================
echo    UPLOAD DICON.PDF PARA GITHUB
echo ========================================
echo.

echo Instalando dependências...
pip install -r requirements.txt

echo.
echo Executando upload...
python upload_dicon.py

echo.
pause
