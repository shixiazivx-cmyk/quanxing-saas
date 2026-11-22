@echo off
chcp 65001 >nul
title Doc Audit SaaS Server

echo ==========================================
echo        正在启动 Doc Audit SaaS 服务...
echo ==========================================

:: 激活虚拟环境
call .venv\Scripts\activate.bat

:: 延迟 2 秒后自动打开浏览器（确保服务已经启动完毕）
start "" cmd /c "timeout /t 2 >nul && start http://127.0.0.1:8000/docs"

:: 启动 Uvicorn 服务
uvicorn app.main:app --reload

:: 如果服务异常退出，暂停窗口以便查看报错
pause