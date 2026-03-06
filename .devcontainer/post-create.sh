#!/bin/bash
set -e

echo "========================================"
echo "LaFund Dashboard - Dev Container Setup"
echo "========================================"
echo ""

# Update package list
echo "Updating package list..."
apt-get update

# Ensure Node.js is installed (feature may have already done this)
echo "Checking Node.js installation..."
if ! command -v node &> /dev/null; then
  echo "Installing Node.js 18..."
  curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
  apt-get install -y nodejs
else
  echo "✓ Node.js already installed: $(node --version)"
fi

# Ensure npm is installed
echo "Checking npm installation..."
if ! command -v npm &> /dev/null; then
  echo "Installing npm..."
  apt-get install -y npm
else
  echo "✓ npm already installed: $(npm --version)"
fi

echo ""
echo "Installing Python dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt

# Verify uvicorn is installed
echo "Verifying uvicorn installation..."
if ! python -m pip show uvicorn > /dev/null 2>&1; then
  echo "Installing uvicorn..."
  pip install uvicorn[standard]
else
  echo "✓ uvicorn already installed"
fi

echo ""
echo "Installing Node.js dependencies..."
cd frontend
npm install
npm list react react-dom
cd ..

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
echo "  Or use Makefile commands:"
echo "    make dev-setup    # Re-run setup"
echo "    make run-backend  # Start FastAPI"
echo "    make test         # Run tests"
echo ""
"
