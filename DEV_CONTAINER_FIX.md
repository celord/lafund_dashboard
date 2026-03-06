# Dev Container Setup Fix - How to Rebuild

## Issue
The dev container didn't have Node.js and uvicorn properly installed.

## Solution - Fixed!

The configuration has been simplified to work reliably without external feature dependencies. Here's how to rebuild:

### Step 1: Close the Current Dev Container

In VS Code:
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: "Dev Containers: Reopen Locally"
3. Press Enter

This closes the container and returns to your local machine.

### Step 2: Rebuild the Dev Container

In VS Code:
1. Click the green button in the bottom-left corner that says "><"
2. Select "Reopen in Container"
3. OR press `Ctrl+Shift+P` and select "Dev Containers: Rebuild and Reopen in Container"

The container will rebuild from scratch. This takes **2-4 minutes**.

**During rebuild, you'll see:**
```
Installing Node.js 18 and npm...
✓ Node.js version: v18.x.x
✓ npm version: 9.x.x
Installing Python dependencies...
✓ Python dependencies installed
Installing Node.js frontend dependencies...
✓ Frontend dependencies installed
✓ Setup Complete!
```

### Step 3: Verify Installation

Once rebuild completes, open a terminal and run:

```bash
# Check Node.js
node --version    # Should show v18.x.x
npm --version     # Should show 9.x.x

# Check Python
python3 --version # Should show 3.11.x
pip --version     # Should show 23.x or higher

# Check uvicorn
python -m pip show uvicorn  # Should show it's installed
```

All commands should work without errors.

### Step 4: Start the Application

Open **two separate terminals** in VS Code:

**Terminal 1 - Start Backend:**
```bash
cd backend
uvicorn main:app --reload
```

You should see:
```
Uvicorn running on http://127.0.0.1:8000
Press CTRL+C to quit
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
npm start
```

You should see React starting up and the browser opening to `http://localhost:3000`

### Step 5: Test the Dashboard

1. Open your browser to `http://localhost:3000`
2. You should see the LaFund Dashboard
3. Try adding a company (e.g., "Google", "OpenAI")
4. Click on a company to expand it
5. Try adding a launch video URL
6. If everything works, you're all set! ✅

---

## What Was Fixed

### `.devcontainer/devcontainer.json`
- Removed the external Node.js feature that wasn't accessible
- Simplified to just use the Python base image
- Install Node.js in the post-create script instead

### `.devcontainer/post-create.sh`
- Installs Node.js 18 directly from NodeSource
- Cleans up output (using `-qq` flags)
- Verifies installations with version checks
- Much faster and more reliable

---

## Troubleshooting

### Issue: Rebuild still fails

**Try this:**
1. Delete the container: `docker container prune`
2. Delete the image: `docker image rm mcr.microsoft.com/devcontainers/python:3.11-bullseye`
3. Rebuild: `Ctrl+Shift+P` → "Dev Containers: Rebuild and Reopen in Container"

### Issue: "uvicorn: command not found"

**Solution:**
```bash
# In the container terminal:
pip install uvicorn[standard]

# Or reinstall all backend requirements:
pip install -r backend/requirements.txt
```

### Issue: "npm: command not found"

**Solution:**
```bash
# Node.js should be installed automatically
# If not, manually install:
apt-get update
apt-get install -y nodejs npm

# Verify:
node --version
npm --version
```

### Issue: "Module not found" errors when starting backend

**Solution:**
```bash
# Reinstall Python dependencies:
pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt

# Then start again:
cd backend
uvicorn main:app --reload
```

### Issue: Frontend shows "npm ERR!" messages

**Solution:**
```bash
# In the frontend directory:
cd frontend

# Clear cache and reinstall:
rm -rf node_modules package-lock.json
npm install

# Then start:
npm start
```

### Issue: Ports already in use (8000 or 3000)

**Solution:**
```bash
# Find process using port 8000:
lsof -i :8000
# Kill it:
kill -9 <PID>

# Find process using port 3000:
lsof -i :3000
# Kill it:
kill -9 <PID>

# Then restart your applications
```

---

## Quick Reference

### Start Dev Container
1. Open `/home/cesar/Dev/full_stack/lafund_dashboard` folder in VS Code
2. Click green `><` button, select "Reopen in Container"
3. Wait for setup to complete

### Start Backend
```bash
cd backend
uvicorn main:app --reload
# Access at: http://localhost:8000/docs (API docs)
```

### Start Frontend
```bash
cd frontend
npm start
# Access at: http://localhost:3000 (Dashboard)
```

### Run Tests
```bash
pytest backend/
pytest backend/test_twitter.py -v
```

### Stop Services
- Backend: `Ctrl+C` in terminal
- Frontend: `Ctrl+C` in terminal

---

## What's Installed

After rebuild, your container has:

- **Python 3.11** ✓
- **Node.js 18** ✓
- **npm 9** ✓
- **uvicorn** ✓
- **FastAPI** ✓
- **React 18** ✓
- **Tailwind CSS** ✓
- **All dependencies** from `requirements.txt` and `package.json` ✓

---

## File Locations

```
lafund_dashboard/
├── .devcontainer/
│   ├── devcontainer.json    ← Updated config
│   └── post-create.sh       ← Updated setup script
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── ...
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
└── DEV_CONTAINER_FIX.md     ← This file
```

---

## Need More Help?

**Check these files for additional context:**
- `SETUP.md` - Original setup guide
- `QUICKSTART.md` - Feature overview
- `README.md` - Project overview

**Still having issues?**
- Check terminal output for specific error messages
- Look at the problem in context (what were you trying to do?)
- The error message usually tells you what's wrong

Good luck! 🚀

