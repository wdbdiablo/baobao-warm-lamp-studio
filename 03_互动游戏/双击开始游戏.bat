@echo off
chcp 65001 >nul
title 抱抱一家：暖灯假日 — 启动器
cd /d "%~dp0"
echo.
echo   ======================================================
echo     《抱抱一家：暖灯假日》暖灯小屋正在点亮中……
echo   ======================================================
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    echo   正在启动本地暖灯小服务器 ^(http://127.0.0.1:8765^)...
    echo   服务器就绪后浏览器将自动打开游戏。游玩时请保持本窗口开启，关闭窗口即退出。
    echo.
    start "" /b cmd /c "timeout /t 1 /nobreak >nul & start "" http://127.0.0.1:8765/index.html"
    python -m http.server 8765 --bind 127.0.0.1
    goto :eof
)

where py >nul 2>nul
if %errorlevel%==0 (
    echo   正在启动本地暖灯小服务器 ^(http://127.0.0.1:8765^)...
    start "" /b cmd /c "timeout /t 1 /nobreak >nul & start "" http://127.0.0.1:8765/index.html"
    py -m http.server 8765 --bind 127.0.0.1
    goto :eof
)

echo   未检测到 Python，直接以本地独立模式打开游戏页面……
start "" "%~dp0index.html"
timeout /t 2 >nul
