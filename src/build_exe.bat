@echo off
echo ========================================
echo Building BulkImageAudioMerger.exe
echo ========================================
echo.

REM Check if pyinstaller is installed
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

echo Building executable...
echo.

REM Build the executable with PyInstaller
pyinstaller --onefile ^
    --name BulkImageAudioMerger ^
    --console ^
    --icon BulkImageAudioMerger.ico ^
    --copy-metadata imageio ^
    --copy-metadata imageio-ffmpeg ^
    --copy-metadata moviepy ^
    --copy-metadata pillow ^
    --copy-metadata tqdm ^
    --copy-metadata proglog ^
    --hidden-import=imageio ^
    --hidden-import=imageio.core ^
    --hidden-import=imageio.plugins ^
    --hidden-import=imageio_ffmpeg ^
    --hidden-import=PIL ^
    --hidden-import=PIL._imaging ^
    --hidden-import=importlib.metadata ^
    --exclude-module=numpy.distutils ^
    --exclude-module=numpy.f2py ^
    --exclude-module=numpy.testing ^
    --exclude-module=scipy ^
    --exclude-module=matplotlib ^
    --exclude-module=pandas ^
    --exclude-module=tkinter ^
    --exclude-module=PyQt5 ^
    --exclude-module=PyQt6 ^
    --exclude-module=PySide2 ^
    --exclude-module=PySide6 ^
    --exclude-module=wx ^
    --exclude-module=pytest ^
    --exclude-module=setuptools ^
    --exclude-module=pip ^
    --exclude-module=wheel ^
    --clean ^
    BulkImageAudioMerger.py

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo The executable can be found in the 'dist' folder.
echo.

pause
