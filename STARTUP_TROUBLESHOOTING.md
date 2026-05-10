# 🔧 Startup Troubleshooting Guide

## ❌ Project Not Running? Follow These Steps

---

## ✅ Pre-Flight Checklist

Before running, verify:

- [ ] Python 3.8+ installed: `python --version`
- [ ] Node.js 16+ installed: `node --version` and `npm --version`
- [ ] In correct directory: `c:\Users\Ekank\Downloads\(2) (1)23456\medical-health-bot`
- [ ] Firebase credentials file exists: `backend/firebase/serviceAccountKey.json`
- [ ] `.env` file exists in backend folder with API keys

---

## 🚀 Step-by-Step Startup Guide

### **Step 1: Install Python Dependencies**

```bash
cd backend
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed flask flask-cors requests python-dotenv pandas ...
```

**If you see errors**, try:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

### **Step 2: Verify Firebase Setup**

Check that Firebase credentials are present:
```bash
# Check file exists
dir firebase/serviceAccountKey.json

# You should see the file listed
```

If missing, you need to:
1. Go to Firebase Console (https://console.firebase.google.com)
2. Select your project
3. Go to Settings → Service Accounts
4. Click "Generate New Private Key"
5. Save as `backend/firebase/serviceAccountKey.json`

---

### **Step 3: Install Frontend Dependencies**

```bash
cd ..
npm install
```

**Expected output:**
```
added XXX packages, and audited XXX packages in Xs
```

**If stuck**, try:
```bash
npm cache clean --force
npm install --legacy-peer-deps
```

---

### **Step 4: Start Backend (Terminal 1)**

```bash
cd backend
python app.py
```

**Expected output:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
 * Press CTRL+C to quit
```

**If errors appear:**

#### Error: "ModuleNotFoundError: No module named 'flask'"
- Solution: Run `pip install -r requirements.txt`

#### Error: "No such file or directory: 'firebase/serviceAccountKey.json'"
- Solution: Download Firebase credentials (see Step 2)

#### Error: "Port 5000 already in use"
- Solution: Kill the process using port 5000:
  - Windows: `netstat -ano | findstr :5000` then `taskkill /PID <PID> /F`

#### Error: "OPENROUTER_API_KEY not found"
- Solution: Add to `backend/.env`:
  ```
  OPENROUTER_API_KEY=sk-or-v1-YOUR_API_KEY_HERE
  ```
  Replace with your actual OpenRouter API key from https://openrouter.ai/keys

---

### **Step 5: Start Frontend (Terminal 2)**

```bash
npm run dev
```

**Expected output:**
```
VITE v8.0.1  ready in XXX ms

➜  Local:   http://localhost:5173/
➜  press h to show help
```

**If errors appear:**

#### Error: "Command not found: npm"
- Solution: Install Node.js from https://nodejs.org

#### Error: "Port 5173 already in use"
- Solution: Kill the process:
  ```bash
  netstat -ano | findstr :5173
  taskkill /PID <PID> /F
  ```

#### Error: "Module not found"
- Solution: Run `npm install` again
  ```bash
  npm cache clean --force
  npm install
  ```

---

## ✅ Verify Both Servers Are Running

### Check Backend
```bash
curl http://localhost:5000/
```

Expected response:
```json
{
  "message": "Medical Health Bot API is running 🚀",
  "version": "2.0",
  "endpoints": [...]
}
```

### Check Frontend
Open browser to: `http://localhost:5173`

Should see login page with "Medical Health Bot" header

---

## 🧪 Quick Test After Startup

Once both servers running:

```bash
# Test chat endpoint
curl -X POST http://localhost:5000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello",
    "user_id": "test",
    "mode": "general"
  }'

# Should see a response from the AI
```

---

## 📋 Checklist Before You Continue

- [ ] Backend running at `http://localhost:5000`
- [ ] Frontend running at `http://localhost:5173`
- [ ] No error messages in terminals
- [ ] Can access login page in browser
- [ ] Both terminals are open and active

---

## 🆘 Still Not Working?

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Python not found" | Install Python from python.org |
| "npm not found" | Install Node.js from nodejs.org |
| "Port already in use" | Kill process using: `taskkill /PID <PID> /F` |
| "Module not found" | Run `pip install -r requirements.txt` |
| "Firebase error" | Check serviceAccountKey.json exists and is valid |
| "API key missing" | Add OPENROUTER_API_KEY to .env file |
| "CORS error" | Make sure backend CORS is configured for localhost:5173 |
| "Blank page" | Check browser console for errors (F12) |

---

## 🔍 Debug Mode

### Enable Detailed Logging

**Backend**: Modify `backend/app.py`:
```python
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)  # debug=True already enabled
```

**Frontend**: Check browser console (F12 → Console tab)

### View Logs

**Backend logs:**
```bash
# Check for errors
tail -f backend/logs/app.log
```

**Frontend logs:**
- Open browser DevTools: Press F12
- Click "Console" tab
- Look for red error messages

---

## 📞 Support Checklist

If still stuck, provide:

1. Full error message from terminal
2. Output of `python --version`
3. Output of `node --version`
4. Output of `npm --version`
5. Current directory (where you're running commands from)
6. Browser console errors (F12 → Console)
7. Whether backend terminal shows any errors

---

## ✨ Success Indicators

You'll know everything is working when:

✅ Backend terminal shows: `Running on http://127.0.0.1:5000`  
✅ Frontend terminal shows: `Local: http://localhost:5173/`  
✅ No red error messages in either terminal  
✅ Browser loads `http://localhost:5173` successfully  
✅ See login page with chat interface  
✅ Can send a test message and get a response  

---

## 🚀 You're Ready!

Once all checks pass, you can:

1. **Sign up** with email or Google
2. **Go to Profile** and add your information
3. **Start chatting** with personalized responses!

---

**If you still have issues, please share the exact error message and I'll help you fix it!** 💪
