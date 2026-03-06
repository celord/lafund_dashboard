# Dev Container Setup Fix - How to Rebuild

## Issue
The dev container doesn't have Node.js and uvicorn installed.

## Solution

The configuration has been updated to ensure proper installation. Follow these steps:

### Step 1: Close the Dev Container

In VS Code:
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: "Dev Containers: Reopen Locally"
3. Press Enter

This closes the container and returns to your local machine.

### Step 2: Rebuild the Dev Container

In VS Code:
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: "Dev Containers: Rebuild and Reopen in Container"
3. Press Enter

The container will rebuild from scratch. This may take 3-5 minutes.

**What's happening during rebuild:**
- Downloads the Python 3.11 base image
- Installs Node.js 18 (via dev containers feature)
- Installs npm
- Installs Python dependencies (including uvicorn)
- Installs Node.js dependencies (npm packages)

### Step 3: Verify Installation

Once the container finishes rebuilding, open a terminal and run:

```bash
# Check Python
python3 --version
pip --version

# Check uvicorn
python -m uvicorn --version
# OR
uvicorn --version

# Check Node.js
node --version
npm --version
```

All commands should show version numbers without errors.

### Step 4: Start the Application

You now have two options:

**Option A: Using Make (Easier)**
```bash
# Terminal 1 - Start backend
make run-backend

# Terminal 2 - Start frontend
cd frontend && npm start
```

**Option B: Manual Commands**
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend
npm start
```

### Step 5: Verify Everything Works

1. Open browser to `http://localhost:3000`
2. You should see the LaFund Dashboard
3. Try adding a company
4. Check browser console (F12) for any errors
5. Check terminal output for API calls

---

## What Changed

### `.devcontainer/devcontainer.json`
- Added Node.js 18 as a dev container feature
- This ensures Node.js is installed automatically

### `.devcontainer/post-create.sh`
- Made more robust with better error checking
- Verifies Node.js installation
- Ensures uvicorn is explicitly installed
- Shows installation progress
- Displays helpful instructions after setup

---

## If You Still Have Issues

### Issue: "uvicorn: command not found"

**Solution:**
```bash
# Install uvicorn directly
pip install uvicorn[standard]

# Or reinstall all backend dependencies
pip install -r backend/requirements.txt
```

### Issue: "npm: command not found"

**Solution:**
```bash
# Rebuild container (follow steps above)
# Or manually install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs
```

### Issue: "React modules not found"

**Solution:**
```bash
# Reinstall npm packages
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

### Issue: Backend won't start ("Module not found")

**Solution:**
```bash
# Reinstall Python dependencies
pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload
```

---

## Verification Checklist

After rebuild, verify these files exist and work:

```bash
# Backend
✓ python3 works
✓ uvicorn works
✓ backend/requirements.txt installed
✓ backend/main.py runs

# Frontend
✓ node works
✓ npm works
✓ frontend/package.json dependencies installed
✓ frontend/src/App.js exists

# Ports
✓ 8000 available for backend
✓ 3000 available for frontend
```

---

## Quick Start After Rebuild

```bash
# Terminal 1
cd backend
uvicorn main:app --reload

# Terminal 2 (new terminal in VS Code)
cd frontend
npm start

# Visit http://localhost:3000
```

That's it! The dashboard should now work perfectly with all features.

---

## For Future Reference

If you ever need to:
- **Update Node.js version**: Edit `.devcontainer/devcontainer.json` and change `node:18` to `node:20` (or newer)
- **Update Python version**: Change `python:3.11` to `python:3.12` in the image name
- **Add new tools**: Add them to `.devcontainer/post-create.sh`
- **Add VS Code extensions**: Add to the `customizations.vscode.extensions` array

The dev container configuration will automatically apply these changes on next rebuild.
