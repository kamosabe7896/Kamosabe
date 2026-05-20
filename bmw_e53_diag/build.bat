@echo off
REM ============================================================
REM   Kemosabe X5 — Windows .exe Derleme Scripti
REM ============================================================
echo.
echo === Kemosabe X5 Derleme ===
echo.

REM Python sanal ortam kontrolu
if not exist "venv\" (
    echo Sanal ortam olusturuluyor...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Bagimliliklar yukleniyor...
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

echo.
echo .exe olusturuluyor...
pyinstaller --clean --noconfirm kemosabe_x5.spec

echo.
if exist "dist\KemosabeX5.exe" (
    echo ========================================
    echo  BASARILI! 
    echo  Dosya: dist\KemosabeX5.exe
    echo  USB bellege kopyalayip kullanabilirsiniz.
    echo ========================================
) else (
    echo HATA: .exe olusturulamadi
)
pause
