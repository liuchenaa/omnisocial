@echo off
chcp 65001 >nul
title OmniSocial
cd /d "%~dp0"

echo ==================================
echo   OmniSocial v2.0
echo ==================================

:: 查找 Python
set PYTHON=
:: 1. 同目录下的 Python
if exist "%~dp0python\python.exe" set PYTHON=%~dp0python\python.exe
:: 2. 系统 PATH
if "%PYTHON%"=="" where python >nul 2>&1 && set PYTHON=python
:: 3. 常见安装路径
for %%p in (
    C:\Python314\python.exe
    C:\Python313\python.exe
    C:\Python312\python.exe
    C:\Python311\python.exe
    "%LocalAppData%\Programs\Python\Python314\python.exe"
    "%LocalAppData%\Programs\Python\Python313\python.exe"
    "%LocalAppData%\Programs\Python\Python312\python.exe"
    "%LocalAppData%\Programs\Python\Python311\python.exe"
    "%AppData%\Python\Python314\python.exe"
    "%AppData%\Python\Python313\python.exe"
) do (
    if "%PYTHON%"=="" if exist %%p set PYTHON=%%p
)

if "%PYTHON%"=="" (
    echo [ERROR] 找不到 Python，请安装后重试
    echo 下载: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python: %PYTHON%
echo.

:: 安装依赖
if not exist ".deps_installed" (
    echo [1/2] 安装依赖...
    "%PYTHON%" -m pip install -r requirements.txt -q
    if errorlevel 1 (
        echo [ERROR] 安装失败，请检查网络后删除 .deps_installed 重试
        pause
        exit /b 1
    )
    echo. > .deps_installed
    echo [OK] 依赖安装完成
)

:: 启动
echo [2/2] 启动服务器...
echo 浏览器将打开 http://127.0.0.1:8000
echo 关闭此窗口即可停止服务
echo.
start "" http://127.0.0.1:8000
"%PYTHON%" -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
