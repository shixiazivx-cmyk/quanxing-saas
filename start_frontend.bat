@echo off
chcp 65001 >nul
title 全幸 SaaS - 前端控制台

echo ==========================================
echo        正在启动 全幸 智能前端服务...
echo ==========================================

:: 激活虚拟环境
call .venv\Scripts\activate.bat

:: 延迟 2 秒后自动打开浏览器（给 Streamlit 启动的时间）
start "" cmd /c "timeout /t 2 >nul && start http://localhost:8501"

:: 启动 Streamlit 前端
streamlit run frontend.py

:: 如果服务异常退出，暂停窗口以便查看报错
pause