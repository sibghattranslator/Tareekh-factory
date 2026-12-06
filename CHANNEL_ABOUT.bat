@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
title Tareekh Ki Kahani - channel description
cd /d "%~dp0"
python -m pip install --user --quiet google-api-python-client google-auth-oauthlib google-auth-httplib2
python "%~dp0factory\yt_channel.py"
pause
