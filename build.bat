@echo off
chcp 65001 >nul
setlocal

echo ========================================
echo   世界时钟 - 一键打包
echo ========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 没有找到 python，请先安装 Python 3.9 或更高版本
    echo        下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 检查依赖...
python -c "import PyInstaller" >nul 2>nul
if errorlevel 1 (
    echo       正在安装 pyinstaller 和 tzdata...
    python -m pip install pyinstaller tzdata
) else (
    echo       依赖已就绪
)

echo.
echo [2/3] 开始打包...
if exist "clock.ico" (
    python -m PyInstaller --noconfirm --clean --onefile --windowed --name "世界时钟" --icon "clock.ico" world_clock.py
) else (
    python -m PyInstaller --noconfirm --clean --onefile --windowed --name "世界时钟" world_clock.py
)

if errorlevel 1 (
    echo.
    echo [失败] 打包出错，请把上面的报错信息发给我
    pause
    exit /b 1
)

echo.
echo [3/3] 完成！
echo       可执行文件: dist\世界时钟.exe
echo.
pause
