@echo off
where py >nul 2>nul
if errorlevel 1 (
    python "%~dp0evaluate.py" %*
) else (
    py -3 "%~dp0evaluate.py" %*
)
exit /b %ERRORLEVEL%
