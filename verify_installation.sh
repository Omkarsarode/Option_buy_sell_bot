#!/bin/bash

# Installation Verification Script
# Checks if everything is set up correctly

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Options Trading Bot - Installation Verification         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd /Users/omkarsarode/option_buying_selling_bot

# Check Python version
echo "🔍 Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "  ✅ $PYTHON_VERSION found"
else
    echo "  ❌ Python3 not found"
    exit 1
fi

# Check virtual environment
echo ""
echo "🔍 Checking Virtual Environment..."
if [ -d "venv" ]; then
    echo "  ✅ Virtual environment exists"
else
    echo "  ❌ Virtual environment not found"
    exit 1
fi

# Activate venv and check packages
echo ""
echo "🔍 Checking Installed Packages..."
source venv/bin/activate

# Test core imports
python3 << 'EOF'
import sys

packages = {
    'telegram': 'Telegram Bot API',
    'pandas': 'Data Analysis',
    'numpy': 'Numerical Computing',
    'scipy': 'Scientific Computing',
    'yfinance': 'Stock Data Fetcher',
    'requests': 'HTTP Client',
    'dotenv': 'Environment Config',
    'pytz': 'Timezone Support',
    'apscheduler': 'Scheduling'
}

failed = []
for pkg, desc in packages.items():
    try:
        __import__(pkg)
        print(f"  ✅ {pkg:<20} - {desc}")
    except ImportError as e:
        print(f"  ❌ {pkg:<20} - {desc}")
        failed.append(pkg)

if failed:
    print(f"\n❌ {len(failed)} package(s) failed to import: {', '.join(failed)}")
    sys.exit(1)
else:
    print("\n✅ All packages installed successfully!")
EOF

# Check project structure
echo ""
echo "🔍 Checking Project Structure..."
files_to_check=(
    "main.py"
    "config.py"
    "requirements.txt"
    ".env.example"
    "README.md"
    "ROADMAP.md"
    "data/price_fetcher.py"
    "analysis/greeks_calculator.py"
    "analysis/technical_analyzer.py"
    "analysis/strategy_generator.py"
    "telegram_bot/bot_handler.py"
    "utils/logger.py"
    "cron/run_bot.sh"
)

missing=0
for file in "${files_to_check[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file"
        missing=$((missing + 1))
    fi
done

# Check logs directory
echo ""
echo "🔍 Checking Logs Directory..."
if [ -d "logs" ]; then
    echo "  ✅ logs/ directory exists"
else
    echo "  ℹ️  Creating logs/ directory..."
    mkdir -p logs
    echo "  ✅ logs/ directory created"
fi

# Final summary
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
if [ $missing -eq 0 ]; then
    echo "║           ✅ Installation Complete!                       ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
    echo "📍 Next Steps:"
    echo ""
    echo "  1. Configure Environment:"
    echo "     $ cp .env.example .env"
    echo "     $ nano .env"
    echo ""
    echo "  2. Get Telegram Token:"
    echo "     - Open Telegram, find @BotFather"
    echo "     - Send: /newbot"
    echo "     - Copy the token to .env (TELEGRAM_BOT_TOKEN)"
    echo ""
    echo "  3. Get Your Chat ID:"
    echo "     - Send any message to your bot"
    echo "     - Visit: https://api.telegram.org/bot<TOKEN>/getUpdates"
    echo "     - Copy the ID to .env (TELEGRAM_CHAT_ID)"
    echo ""
    echo "  4. Test the Bot:"
    echo "     $ source venv/bin/activate"
    echo "     $ python main.py analyze"
    echo ""
    echo "  5. Run the Bot:"
    echo "     $ python main.py bot"
    echo ""
    exit 0
else
    echo "║      ⚠️  Installation Issues Found                        ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
    echo "❌ Missing $missing file(s). Please verify your setup."
    exit 1
fi
