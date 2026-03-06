#!/bin/bash
set -e

echo "========================================"
echo "LaFund Dashboard - Dev Container Setup"
echo "========================================"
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
