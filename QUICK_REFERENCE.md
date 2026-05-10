# 🚀 QUICK REFERENCE - RUN THE PROJECT IN 60 SECONDS

## ⚡ THE FASTEST WAY

### Windows Users - Easiest Method:
1. Go to: `c:\Users\Ekank\Downloads\(2) (1)23456`
2. **Double-click**: `RUN_PROJECT.bat`
3. Wait for 2 terminal windows
4. Open browser: `http://localhost:5173`

✅ **Done!**

---

## 🖥️ MANUAL METHOD (If batch file doesn't work)

### Open Terminal 1 (Backend)
```bash
cd c:\Users\Ekank\Downloads\(2) (1)23456\medical-health-bot\backend
pip install -r requirements.txt
python app.py
```

**Wait for:** `Running on http://127.0.0.1:5000`

### Open Terminal 2 (Frontend)
```bash
cd c:\Users\Ekank\Downloads\(2) (1)23456\medical-health-bot
npm install
npm run dev
```

**Wait for:** `Local: http://localhost:5173/`

### Open Browser
Go to: `http://localhost:5173`

---

## ✅ VERIFICATION CHECKLIST

- [ ] Backend running at `http://localhost:5000`
- [ ] Frontend running at `http://localhost:5173`
- [ ] Login page visible in browser
- [ ] No red errors in terminal

If any of these fail, see **STARTUP_TROUBLESHOOTING.md**

---

## 🎯 ONCE RUNNING

1. **Sign up** with email or Google
2. **Click "👤 My Profile"**
3. **Fill in your information** (15 minutes)
4. **Click "💾 Save"**
5. **Start chatting!** Bot gives personalized advice

---

## 🆘 QUICK FIXES

| Issue | Fix |
|-------|-----|
| Port 5000 in use | `netstat -ano \| findstr :5000` then `taskkill /PID [ID] /F` |
| Python not found | Install from https://www.python.org |
| npm not found | Install from https://nodejs.org |
| Module errors | Run `pip install -r requirements.txt` or `npm install` |

More help in: **STARTUP_TROUBLESHOOTING.md**

---

## 📚 DOCUMENTATION

- **SETUP_AND_RUN.md** - Detailed setup guide
- **STARTUP_TROUBLESHOOTING.md** - Troubleshooting help
- **START_HERE.md** - Feature overview
- **AUTH_AND_PROFILE_FEATURES.md** - API documentation

---

**Ready? Go run the project!** 🚀💪
