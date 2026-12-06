@echo off
chcp 65001 >nul
title Cập nhật Số hóa Lưu trữ
rem Chép tools\cap-nhat.ps1 ra thư mục tạm rồi chạy từ đó: trong lúc cập nhật, chính file này sẽ bị thay bằng bản mới.
copy /y "%~dp0tools\cap-nhat.ps1" "%TEMP%\sohoa-cap-nhat.ps1" >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\sohoa-cap-nhat.ps1" -Root "%~dp0." -Zip "%~1" & exit /b
