#!/bin/bash
set -e

echo "========================================"
echo "  VoxRAG — Build Script"
echo "========================================"

# 1. Build frontend
echo ""
echo "[1/2] Building React frontend..."
cd frontend
npm install
npm run build
cd ..
echo "✅ Frontend built → frontend/dist/"

# 2. Install Python backend dependencies
echo ""
echo "[2/2] Installing Python dependencies..."
cd backend
pip install -r requirements.txt
cd ..
echo "✅ Python dependencies installed"

echo ""
echo "========================================"
echo "  Build complete!"
echo "========================================"
