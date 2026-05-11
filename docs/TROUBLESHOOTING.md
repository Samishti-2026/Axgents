# 🔧 Troubleshooting Guide - Axgent Docker Application

## Current Status

Based on testing:
- ✅ Container is running
- ✅ Health endpoint works: `http://localhost:8001/health`
- ✅ Chat API works: `POST http://localhost:8001/chat`
- ✅ Frontend HTML is served correctly
- ✅ CSS/JS assets are accessible
- ❌ Browser shows "Internal Server Error"

## Quick Fixes

### Option 1: Rebuild and Restart
Run the rebuild script:
```cmd
rebuild.bat
```

### Option 2: Manual Rebuild
```cmd
docker build -t axgent:latest .
docker stop axgent-app
docker rm axgent-app
docker run -d -p 8001:8001 --name axgent-app -e GROQ_API_KEY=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 axgent:latest
```

### Option 3: Check Browser Console
1. Open http://localhost:8001 in your browser
2. Press F12 to open Developer Tools
3. Go to the "Console" tab
4. Look for JavaScript errors (red text)
5. Go to the "Network" tab
6. Refresh the page (F5)
7. Look for failed requests (red status codes)

## Common Issues & Solutions

### Issue 1: "Internal Server Error" in Browser

**Possible Causes:**
1. JavaScript error in the frontend
2. Asset loading failure
3. CORS issue
4. API endpoint mismatch

**Solutions:**

**A. Check Browser Console for JS Errors**
```
1. Open browser DevTools (F12)
2. Check Console tab for errors
3. Check Network tab for failed requests
```

**B. Verify Assets Load**
Test these URLs in your browser:
- http://localhost:8001/ (should show HTML)
- http://localhost:8001/assets/index-B49LGo7P.js (should download JS)
- http://localhost:8001/assets/index-BLVy_ygP.css (should show CSS)

**C. Test API Endpoints**
```cmd
curl http://localhost:8001/health
curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" -d "{\"message\":\"test\"}"
```

### Issue 2: Container Not Running

**Check Status:**
```cmd
docker ps -a | findstr axgent
```

**View Logs:**
```cmd
docker logs axgent-app
```

**Restart Container:**
```cmd
docker restart axgent-app
```

### Issue 3: Port Already in Use

**Find Process Using Port 8001:**
```cmd
netstat -ano | findstr :8001
```

**Kill Process (replace PID):**
```cmd
taskkill /PID <PID> /F
```

**Or Use Different Port:**
```cmd
docker run -d -p 8002:8001 --name axgent-app -e GROQ_API_KEY=your_key axgent:latest
```
Then access: http://localhost:8002

### Issue 4: API Key Issues

**Verify Environment Variable:**
```cmd
docker exec axgent-app env | findstr GROQ
```

**Update API Key:**
```cmd
docker stop axgent-app
docker rm axgent-app
docker run -d -p 8001:8001 --name axgent-app -e GROQ_API_KEY=your_new_key axgent:latest
```

## Diagnostic Commands

### Check Container Health
```cmd
docker ps --filter name=axgent-app
docker inspect axgent-app | findstr Health
```

### View Real-time Logs
```cmd
docker logs -f axgent-app
```

### Check File Structure Inside Container
```cmd
docker exec axgent-app ls -la /app/
docker exec axgent-app ls -la /app/frontend/dist/
docker exec axgent-app ls -la /app/frontend/dist/assets/
```

### Test Endpoints from Inside Container
```cmd
docker exec axgent-app curl http://localhost:8001/health
```

### Access Container Shell
```cmd
docker exec -it axgent-app /bin/bash
```

## Browser-Specific Issues

### Clear Browser Cache
1. Press Ctrl+Shift+Delete
2. Select "Cached images and files"
3. Click "Clear data"
4. Refresh page (Ctrl+F5)

### Try Different Browser
- Chrome
- Firefox
- Edge
- Try incognito/private mode

### Disable Browser Extensions
Some extensions can interfere with web apps:
1. Open browser in incognito mode
2. Or disable all extensions temporarily

## Network Issues

### Check if Localhost Works
```cmd
ping localhost
```

### Try 127.0.0.1 Instead
http://127.0.0.1:8001

### Check Firewall
Windows Firewall might be blocking:
1. Open Windows Defender Firewall
2. Click "Allow an app through firewall"
3. Find Docker Desktop
4. Ensure both Private and Public are checked

## Docker Desktop Issues

### Restart Docker Desktop
1. Right-click Docker Desktop icon in system tray
2. Click "Restart"
3. Wait for Docker to fully restart
4. Try accessing the app again

### Check Docker Resources
1. Open Docker Desktop
2. Go to Settings > Resources
3. Ensure adequate CPU and Memory allocated
4. Recommended: 2 CPU, 4GB RAM minimum

### Update Docker Desktop
1. Check for updates in Docker Desktop
2. Update if available
3. Restart Docker

## Complete Reset

If nothing works, try a complete reset:

```cmd
REM Stop and remove container
docker stop axgent-app
docker rm axgent-app

REM Remove image
docker rmi axgent:latest

REM Clean Docker system
docker system prune -a

REM Rebuild from scratch
docker build -t axgent:latest .

REM Run container
docker run -d -p 8001:8001 --name axgent-app -e GROQ_API_KEY=your_key axgent:latest

REM Check logs
docker logs axgent-app
```

## Verification Checklist

After any fix, verify:

- [ ] Container is running: `docker ps | findstr axgent`
- [ ] Health check passes: `curl http://localhost:8001/health`
- [ ] Chat API works: `curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" -d "{\"message\":\"test\"}"`
- [ ] Frontend HTML loads: `curl http://localhost:8001/`
- [ ] Assets load: `curl http://localhost:8001/assets/index-BLVy_ygP.css`
- [ ] Browser shows UI (not error)
- [ ] Can send chat messages
- [ ] Tools work (calculator, web search)

## Getting Help

### Collect Diagnostic Information

```cmd
REM Container status
docker ps -a > diagnostic.txt

REM Container logs
docker logs axgent-app >> diagnostic.txt

REM Container inspect
docker inspect axgent-app >> diagnostic.txt

REM System info
docker info >> diagnostic.txt
```

### What to Include When Asking for Help
1. Browser console errors (screenshot)
2. Network tab showing failed requests
3. Container logs (`docker logs axgent-app`)
4. Docker version (`docker --version`)
5. Operating System version
6. What you've already tried

## Known Working Configuration

This configuration is verified working:
- **OS:** Windows 11
- **Docker Desktop:** 29.4.0
- **Container:** axgent:latest
- **Port:** 8001
- **API Key:** Set via environment variable
- **Health Check:** Passing
- **Chat API:** Working
- **Assets:** Loading correctly

## Next Steps

1. **Check Browser Console** - This is the most likely place to find the actual error
2. **Try Different Browser** - Rule out browser-specific issues
3. **Clear Cache** - Old cached files can cause problems
4. **Rebuild Container** - Use `rebuild.bat` for a fresh start
5. **Check Logs** - `docker logs axgent-app` for backend errors

## Success Indicators

When working correctly, you should see:
- Clean white UI with chat interface
- "LangChain AI Agent" title
- Input box at the bottom
- No error messages
- Ability to type and send messages

---

**Last Updated:** May 8, 2026  
**Status:** Troubleshooting browser display issue  
**Backend:** ✅ Working  
**Container:** ✅ Running  
**Browser:** ❌ Showing error  
