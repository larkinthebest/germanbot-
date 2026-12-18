#!/bin/bash
set -e

echo "🇩🇪 German Daily Bot"
echo "━━━━━━━━━━━━━━━━━━━━"

# Check .env
if [ ! -f ".env" ]; then
    echo "❌ .env not found!"
    echo "   Run: cp .env.example .env  and fill in your values."
    exit 1
fi

# Create venv if missing
if [ ! -d "venv" ]; then
    echo "⚙️  Creating virtual environment..."
    python3 -m venv venv
    echo "📦 Installing dependencies..."
    venv/bin/pip install --quiet -r requirements.txt
    echo "✅ Setup complete."
fi

echo "🚀 Starting bot... Press Ctrl+C to stop."
echo ""
venv/bin/python bot.py
