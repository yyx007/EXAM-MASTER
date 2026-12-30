@echo off
setlocal
cd /d "%~dp0" || goto failed
docker compose version || goto failed
if exist .git (
    git pull --ff-only || goto failed
)
docker compose up -d --build --wait || goto failed
docker compose port web 32220 || goto failed
echo Deployment complete. Open the address above in your browser.
pause
exit /b 0

:failed
echo Deployment failed. Check the error above.
pause
exit /b 1
