@echo off
echo Building Docker image...
docker build -t axgent:latest .

echo Stopping old container...
docker stop axgent-app 2>nul
docker rm axgent-app 2>nul

echo Starting new container...
docker run -d -p 8001:8001 --name axgent-app --env-file .env axgent:latest

echo Done! Check logs with: docker logs axgent-app
pause
