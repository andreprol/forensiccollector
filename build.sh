#!/bin/bash
# ============================================
# Forensic Collector - Script de Build (Linux/macOS - para testes)
# ============================================

echo "[1/3] Instalando dependencias..."
pip install -r requirements.txt

echo "[2/3] Compilando executavel..."
pyinstaller --noconfirm --onefile --windowed \
    --name "ForensicCollector" \
    --add-data "modules:modules" \
    --add-data "assets:assets" \
    --hidden-import customtkinter \
    --hidden-import PIL \
    --hidden-import PIL._tkinter_finder \
    --hidden-import reportlab \
    --hidden-import pymediainfo \
    --hidden-import PyPDF2 \
    --collect-all customtkinter \
    main.py

echo "[3/3] Build concluido!"
echo "Executavel em: dist/ForensicCollector"
