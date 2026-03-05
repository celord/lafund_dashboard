#!/bin/bash
set -e

echo "Installing Python dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt

echo "Installing Node dependencies..."
cd frontend && npm install && cd ..

echo "Setup complete! You can now:"
echo "- Backend: cd backend && uvicorn main:app --reload"
echo "- Frontend: cd frontend && npm start"
echo ""
echo "Or use make commands if available"
