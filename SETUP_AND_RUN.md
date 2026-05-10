# 🚀 PROJECT SETUP & RUN GUIDE

## ⚡ QUICKEST WAY TO RUN

### Option 1: Double-Click to Run (Easiest)

1. **Go to project folder**: `c:\Users\Ekank\Downloads\(2) (1)23456`
2. **Double-click**: `RUN_PROJECT.bat`
3. **Wait** for 2 terminal windows to open
4. **Open browser** to: `http://localhost:5173`

That's it! ✅

---

### Option 2: Manual Commands (If Option 1 doesn't work)

#### Terminal 1: Start Backend
```bash
cd c:\Users\Ekank\Downloads\(2) (1)23456\medical-health-bot\backend
python app.py
```

**Wait until you see:**
```
Running on http://127.0.0.1:5000
```

#### Terminal 2: Start Frontend
```bash
cd c:\Users\Ekank\Downloads\(2) (1)23456\medical-health-bot
npm run dev
```

**Wait until you see:**
```
Local: http://localhost:5173/
```

#### Browser: Open Application
Go to: `http://localhost:5173`

---

## ✅ Pre-Setup Requirements

Before running, make sure you have:

### 1. **Python 3.8 or Higher**
```bash
python --version
```
If not installed: https://www.python.org/downloads/

### 2. **Node.js 16 or Higher**
```bash
node --version
npm --version
```
If not installed: https://nodejs.org/

### 3. **Firebase Credentials**
- File: `backend/firebase/serviceAccountKey.json`
- Should already exist in the project
- If missing, see STARTUP_TROUBLESHOOTING.md

### 4. **Environment Variables**
- File: `backend/.env`
- Already configured with:
  - `OPENROUTER_API_KEY` ✓
  - `FIREBASE_CREDENTIALS` ✓
  - All other settings ✓

---

## 🎯 Complete Setup Steps

### Step 1: Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Takes ~2-3 minutes**

If it fails, try:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Step 2: Install Node Dependencies

```bash
cd ..
npm install
```

**Takes ~2-5 minutes**

If stuck:
```bash
npm cache clean --force
npm install --legacy-peer-deps
```

### Step 3: Start Backend Server

```bash
cd backend
python app.py
```

**Should see:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

✅ **Leave this terminal open and running**

### Step 4: Start Frontend Server (New Terminal)

```bash
cd ..
npm run dev
```

**Should see:**
```
VITE v8.0.1 ready in XXX ms
➜ Local: http://localhost:5173/
➜ press h to show help
```

✅ **Leave this terminal open and running**

### Step 5: Open Application in Browser

Go to: **`http://localhost:5173`**

You should see the **Medical Health Bot** login page!

---

## 🧪 Verify Everything Works

### Test 1: Backend Health Check
```bash
curl http://localhost:5000/
```

Should return:
```json
{
  "message": "Medical Health Bot API is running 🚀",
  "version": "2.0"
}
```

### Test 2: Frontend Loads
- Open: `http://localhost:5173`
- Should see login page with Medical Health Bot logo

### Test 3: Chat Works
```bash
curl -X POST http://localhost:5000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello",
    "user_id": "test-user",
    "mode": "general"
  }'
```

Should get AI response

---

## 🔧 Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| `python: command not found` | Install Python: https://www.python.org/downloads/ |
| `npm: command not found` | Install Node.js: https://nodejs.org/ |
| Port 5000 in use | Kill process: `netstat -ano \| findstr :5000` then `taskkill /PID <PID> /F` |
| Port 5173 in use | Kill process: `netstat -ano \| findstr :5173` then `taskkill /PID <PID> /F` |
| Module not found | Run: `pip install -r requirements.txt` or `npm install` |
| Firebase error | Verify `backend/firebase/serviceAccountKey.json` exists |
| API key error | Check `backend/.env` has OPENROUTER_API_KEY |
| Blank page | Press F12 → Console to check for errors |

For detailed help: See **STARTUP_TROUBLESHOOTING.md**

---

## 📱 Using the Application

### First Time Setup

1. **Sign Up**
   - Click "Sign up with Google" or "Sign up with Email"
   - Complete Firebase authentication

2. **Create Profile**
   - Click "👤 My Profile" button
   - Fill in 5 tabs:
     - 👤 Personal (Age, Gender, Blood Type)
     - 🩺 Health (Height, Weight, Allergies, Conditions)
     - 📋 Medical History (Surgeries, Vaccines, Treatments)
     - ⚖️ BMI (Calculator)
     - ⚙️ Preferences (Language, Notifications)
   - Click "💾 Save Changes"

3. **Start Chatting**
   - Select a chat mode (General, Symptoms, Medicine, etc.)
   - Type your question
   - Bot responds with personalized advice!

---

## 📊 Available Endpoints

### Frontend
- **Home**: `http://localhost:5173`
- **Login**: `http://localhost:5173/#/login`
- **Chat**: `http://localhost:5173/#/chat`
- **Profile**: `http://localhost:5173/#/profile`

### Backend APIs
- **Health**: `http://localhost:5000/`
- **Chat**: `POST http://localhost:5000/api/chat/`
- **Profile**: `GET http://localhost:5000/api/auth/profile`
- **Personalization**: `GET http://localhost:5000/api/auth/profile/personalization`
- **Available Modes**: `GET http://localhost:5000/api/chat/modes`

---

## 💾 Important Files

### Backend Configuration
- `backend/.env` - Environment variables (API keys, Firebase)
- `backend/config.py` - Flask configuration
- `backend/app.py` - Main Flask application
- `backend/firebase/serviceAccountKey.json` - Firebase credentials

### Frontend Configuration
- `vite.config.ts` - Vite build configuration
- `tsconfig.json` - TypeScript configuration
- `package.json` - npm dependencies and scripts
- `src/firebase.ts` - Firebase client config

---

## ⚡ Performance Tips

- Keep both terminal windows open while developing
- Don't close terminals until you're done using the app
- Clear browser cache if seeing old content: Ctrl+Shift+Delete
- Check browser console (F12) for JavaScript errors
- Check terminal output for API errors

---

## 🎯 What to Expect

### Backend Terminal
```
* Running on http://127.0.0.1:5000
* Debug mode: on
* WARNING: This is a development server. Do not use it in production.
* Use a production WSGI server instead.
* Press CTRL+C to quit
```

### Frontend Terminal
```
VITE v8.0.1 ready in 234 ms

➜ Local: http://localhost:5173/
➜ Network: use --host to access from other machines
➜ press h to show help
```

### Browser
Should see:
- Login page with "Medical Health Bot" title
- Google Sign-in button
- Email/Password login option
- "👤 My Profile" button in top right

---

## 🆘 Still Stuck?

If the application doesn't start:

1. **Check terminal errors** - Copy the exact error message
2. **Verify Python/Node** - Run `python --version` and `node --version`
3. **Check ports** - Make sure 5000 and 5173 are not in use
4. **Review dependencies** - Run `pip install -r requirements.txt` again
5. **Check Firebase** - Verify `serviceAccountKey.json` exists

See **STARTUP_TROUBLESHOOTING.md** for detailed help.

---

## ✅ You're Ready!

You now have everything needed to run the **Medical Health Bot** with:
- ✅ User authentication
- ✅ Complete profile management
- ✅ AI personalization
- ✅ Safety warnings
- ✅ Beautiful UI

**Just run the project and start chatting!** 🚀

---

**Questions?** Check the documentation files in the project folder:
- STARTUP_TROUBLESHOOTING.md - Detailed troubleshooting
- AUTH_AND_PROFILE_FEATURES.md - Feature documentation
- PROFILE_SETUP_GUIDE.md - User guide
- DEVELOPER_QUICK_REFERENCE.md - Developer guide
