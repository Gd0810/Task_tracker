#!/bin/bash
# ============================================================
#  TaskTracker — Quick Setup Script
#  Run this once to set up the project
# ============================================================

echo ""
echo "🎯 TaskTracker Setup"
echo "===================="
echo ""

# 1. Install dependencies
echo "📦 Installing Django..."
pip install -r requirements.txt

echo ""
echo "🗄️  Setting up database..."
python manage.py migrate

echo ""
echo "👤 Creating superuser (admin)..."
echo "   You can skip this and register via the web UI instead."
echo ""
python manage.py createsuperuser --username admin --email admin@example.com || true

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Starting development server..."
echo "   Open: http://127.0.0.1:8000"
echo "   Admin: http://127.0.0.1:8000/admin"
echo ""
python manage.py runserver
