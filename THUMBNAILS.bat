@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
python -m pip install --user --quiet google-api-python-client google-auth-oauthlib google-auth-httplib2
echo.
echo   TAREEKH KI KAHANI - new thumbnails for the videos that are already on the channel
echo   Only the pictures change. Titles, texts and dates stay as they are.
echo.
python factory\yt_details.py --thumbs
pause
