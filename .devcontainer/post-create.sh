#!/bin/bash
set -e

echo "========================================"
echo "LaFund Dashboard - Dev Container Setup"
echo "========================================"
echo ""

# Update package list (ignore GPG key errors from old repositories)
echo "📦 Updating package list..."
apt-get update -qq --allow-unauthenticated 2>/dev/null || apt-get update -qq -o Acquire::AllowInsecureRepositories=true 2>/dev/null || true

# Remove problematic yarn repository if it exists
rm -f /etc/apt/sources.list.d/yarn.list 2>/dev/null || true

# Update again
apt-get update -qq 2>/dev/null || true

# Install curl first if not present
echo "📦 Ensuring curl is installed..."
apt-get install -y -qq curl --allow-unauthenticated 2>/dev/null || apt-get install -y -qq curl || true

# Install Node.js 18 and npm
echo "📦 Installing Node.js 18 and npm..."
curl -fsSL https://deb.nodesource.com/setup_18.x 2>/dev/null | bash - >/dev/null 2>&1 || true
apt-get update -qq 2>/dev/null || true
apt-get install -y -qq nodejs 2>/dev/null || apt-get install -y nodejs || true

# Verify Node.js installation
if command -v node &> /dev/null; then
  echo "✓ Node.js version: $(node --version)"
  echo "✓ npm version: $(npm --version)"
else
  echo "⚠ Warning: Node.js not found, continuing with Python setup..."
fi

echo ""
echo "📦 Installing Python dependencies..."
pip install --upgrade pip setuptools wheel >/dev/null 2>&1 || pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt >/dev/null 2>&1 || pip install -r backend/requirements.txt

echo "✓ Python dependencies installed"

# Try to install frontend dependencies
if command -v npm &> /dev/null; then
  echo ""
  echo "📦 Installing Node.js frontend dependencies..."
  cd frontend
  npm install >/dev/null 2>&1 || npm install
  cd ..
  echo "✓ Frontend dependencies installed"
else
  echo ""
  echo "⚠ npm not found - skipping frontend dependencies"
  echo "  You can install manually with: cd frontend && npm install"
fi

echo ""
echo "========================================"
echo "✓ Setup Complete!"
echo "========================================"
echo ""
echo "You can now run:"
echo ""
echo "  Backend (FastAPI):"
echo "    cd backend && uvicorn main:app --reload"
echo ""
echo "  Frontend (React):"
echo "    cd frontend && npm start"
echo ""
echo "Access the app at: http://localhost:3000"
echo ""


# Update package list
echo "📦 Updating package list..."
apt-get update -qq

# Install Node.js 18 and npm
echo "📦 Installing Node.js 18 and npm..."
apt-get install -y -qq curl
curl -fsSL https://deb.nodesource.com/setup_18.x | bash - > /dev/null 2>&1
apt-get install -y -qq nodejs

# Verify installations
echo ""
echo "✓ Node.js version: $(node --version)"
echo "✓ npm version: $(npm --version)"

echo ""
echo "📦 Installing Python dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r backend/requirements.txt > /dev/null 2>&1

echo "✓ Python dependencies installed"

echo ""
echo "📦 Installing Node.js frontend dependencies..."
cd frontend
npm install > /dev/null 2>&1
cd ..

echo "✓ Frontend dependencies installed"

echo ""
echo "========================================"
echo "✓ Setup Complete!"
echo "========================================"
echo ""
echo "You can now run:"
echo ""
echo "  Backend (FastAPI):"
echo "    cd backend && uvicorn main:app --reload"
echo ""
echo "  Frontend (React):"
echo "    cd frontend && npm start"
echo ""
echo "Access the app at: http://localhost:3000"
echo ""
"
