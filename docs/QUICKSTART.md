# ⚡ Quick Start Guide - Axgent Docker

## 🚀 Start in 30 Seconds

```bash
cd "C:\Users\New User\Downloads\ai-agent\Axgent"
.\rebuild.ps1
```

Then open: **http://localhost:8001**

## 📋 Common Commands

### Start/Restart
```bash
.\rebuild.ps1
```

### View Logs
```bash
docker logs axgent-app
```

### Stop
```bash
docker stop axgent-app
```

### Check Status
```bash
docker ps --filter name=axgent-app
```

## ✅ Verify It's Working

### Test 1: Health Check
```bash
curl http://localhost:8001/health
```
Expected: `{"status":"ok","model":"llama-3.1-8b-instant"}`

### Test 2: Chat API
```bash
curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" -d "{\"message\":\"What is 5 + 3?\"}"
```
Expected: Response with "8"

### Test 3: Browser
Open: http://localhost:8001  
Expected: Chat interface

## 🔧 Troubleshooting

### Container Won't Start
```bash
docker logs axgent-app
```

### Port Already in Use
```bash
netstat -ano | findstr :8001
taskkill /PID <PID> /F
```

### Rebuild from Scratch
```bash
docker stop axgent-app
docker rm axgent-app
docker rmi axgent:latest
.\rebuild.ps1
```

## 📚 More Help

- `SUCCESS.md` - Complete success guide
- `TROUBLESHOOTING.md` - Detailed troubleshooting
- `README_DOCKER.md` - Docker reference

## 🎯 Current Status

✅ Container: Running  
✅ Health: Passing  
✅ Chat API: Working  
✅ Frontend: Accessible  

**Access:** http://localhost:8001
