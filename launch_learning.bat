@echo off
title Launching LearningOS

echo =====================================================
echo   LEARNING OS LAUNCHER -- Powered by Kindred Edge AI
echo =====================================================

:: --- BACKEND CHECK (always-on kindred-server) ---
powershell -NoProfile -Command "try { $r = Invoke-RestMethod 'http://192.168.12.180/health/edu' -TimeoutSec 3; if ($r.status -eq 'ok') { exit 0 } else { exit 1 } } catch { exit 1 }"
if %ERRORLEVEL%==0 (
    echo [OK] kindred-server EDU API reachable at http://192.168.12.180/api
) else (
    echo [WARN] kindred-server EDU API unreachable at http://192.168.12.180/health/edu
    echo [WARN] See KINDRED_SERVER.md for SSH/service troubleshooting.
)

:: --- FRONTEND ---
cd /d "%~dp0"
start "" /min cmd /c "pnpm dev"

exit /b 0
