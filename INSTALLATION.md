# Installation & Setup Guide

## System Requirements

- **OS:** macOS 10.14+, Linux (Ubuntu 18.04+), or Windows 10+
- **Python:** 3.10 or higher
- **RAM:** Minimum 2GB (4GB+ recommended)
- **Disk Space:** 500 MB for dependencies
- **Internet:** Required for data fetching and Telegram

## Step-by-Step Installation

### 1. Verify Python Installation

```bash
# Check Python version
python3 --version
# Should be 3.10 or higher

# Verify pip
python3 -m pip --version
```

If Python is not installed:
- **macOS:** `brew install python3`
- **Ubuntu:** `sudo apt-get install python3`
- **Windows:** Download from python.org

### 2. Navigate to Project Directory

```bash
cd /Users/omkarsarode/option_buying_selling_bot
```

### 3. Create Virtual Environment

```bash
# Create venv
python3 -m venv venv

# Activate venv
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` prefix in your terminal.

### 4. Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

### 5. Install Dependencies

```bash
# Install all requirements
pip install -r requirements.txt

# Verify installation
pip list
```

Expected packages:
- python-telegram-bot
- yfinance
- pandas
- numpy
- scipy
- ta / pandas-ta
- APScheduler
- And others...

### 6. Verify Installations

```bash
# Test imports
python3 -c "import telegram; print(f'Telegram Bot: {telegram.__version__}')"
python3 -c "import yfinance; print('yfinance: OK')"
python3 -c "import pandas; print(f'Pandas: {pandas.__version__}')"
python3 -c "import numpy; print(f'NumPy: {numpy.__version__}')"
```

All should print without errors.

### 7. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit configuration
nano .env
# OR
vim .env
# OR
code .env  # If using VS Code
```

**Required Configuration:**

```ini
# Get from BotFather on Telegram (@BotFather)
TELEGRAM_BOT_TOKEN=YOUR_TOKEN_HERE

# Get your chat ID using: https://api.telegram.org/botYOUR_TOKEN/getUpdates
TELEGRAM_CHAT_ID=YOUR_CHAT_ID_HERE

# Environment mode
ENVIRONMENT=development

# Logging level
LOG_LEVEL=INFO
```

### 8. Test the Installation

```bash
# Test single analysis
python3 main.py analyze

# Expected output:
# ============================================================
# Options Trading Bot Starting
# Starting Analysis Cycle
# Analyzing 5 symbols: ['TCS.NS', ...]
# ============================================================
```

If successful, you should see:
- No errors
- Analysis logs for each symbol
- "Analysis Cycle Complete" message

### 9. Launch the Bot

```bash
# In a new terminal, activate venv first
source venv/bin/activate

# Start the bot
python3 main.py bot

# Expected output:
# Initializing Telegram bot...
# Bot initialized successfully
# Starting bot with polling...
```

The bot should now respond to Telegram commands!

### 10. Test Telegram Commands

In your Telegram chat with the bot, send:

```
/start
/analyze TCS.NS
/help
```

You should receive responses from the bot.

---

## 🐛 Troubleshooting Installation

### Problem: Python not found

```bash
# Solution 1: Check if python3 is available
which python3

# Solution 2: Use python alias
python --version

# Solution 3: Install Python
# macOS: brew install python3
# Ubuntu: sudo apt-get install python3
# Windows: Download from python.org
```

### Problem: pip command not found

```bash
# Use python module instead
python3 -m pip install --upgrade pip

# Or on some systems
python -m pip install --upgrade pip
```

### Problem: Virtual environment not activating

```bash
# Make sure you're in the right directory
cd /Users/omkarsarode/option_buying_selling_bot

# Try different activation method
# macOS/Linux:
source venv/bin/activate

# Windows (PowerShell):
venv\Scripts\Activate.ps1

# Windows (Command Prompt):
venv\Scripts\activate.bat
```

### Problem: Module not found after installation

```bash
# Check if venv is activated (should see (venv) in terminal)
which python
# Should show: /Users/omkarsarode/option_buying_selling_bot/venv/bin/python

# Reinstall requirements
pip install --upgrade -r requirements.txt

# Check installed packages
pip list | grep telegram
pip list | grep yfinance
```

### Problem: Permission denied on .sh file

```bash
# Make the script executable
chmod +x cron/run_bot.sh

# Verify
ls -l cron/run_bot.sh
# Should show 'x' permission
```

### Problem: .env file not found

```bash
# Create from example
cp .env.example .env

# Verify
ls -la | grep env
# Should show .env file

# Edit it
nano .env
```

### Problem: Telegram bot not responding

```bash
# 1. Verify token in .env
grep TELEGRAM_BOT_TOKEN .env

# 2. Test token with curl
curl https://api.telegram.org/botYOUR_TOKEN/getMe

# 3. Check if bot is running
ps aux | grep "python3 main.py"

# 4. Check logs
tail -20 logs/bot.log

# 5. Make sure you're using correct chat ID
# Get from: https://api.telegram.org/botYOUR_TOKEN/getUpdates
```

### Problem: Data not fetching

```bash
# 1. Check internet connection
ping -c 3 google.com

# 2. Test yfinance directly
python3 -c "import yfinance; ticker = yfinance.Ticker('TCS.NS'); print(ticker.info)"

# 3. Check symbol format
# Correct: TCS.NS (Indian), AAPL (US), ^NSEI (Index)

# 4. View logs for errors
grep ERROR logs/bot.log
```

### Problem: Memory usage too high

```bash
# 1. Check memory
ps aux | grep python

# 2. Clear cache
python3 -c "from data.price_fetcher import price_fetcher; price_fetcher.clear_cache()"

# 3. Restart bot
# Kill process: kill <PID>
# Restart: python3 main.py bot

# 4. Limit symbols analyzed
# Edit config.py: PREFERRED_STOCKS = PREFERRED_STOCKS[:5]
```

---

## 📋 Verification Checklist

After installation, verify:

- [x] Python 3.10+ installed: `python3 --version`
- [x] Virtual environment created: `ls venv/`
- [x] venv activated: `echo $VIRTUAL_ENV`
- [x] Dependencies installed: `pip list | grep telegram`
- [x] .env file created: `ls .env`
- [x] .env has required tokens
- [x] Code can import modules: `python3 -c "import telegram"`
- [x] Single analysis runs: `python3 main.py analyze`
- [x] Bot starts: `python3 main.py bot`
- [x] Bot responds to /start

---

## 🚀 Quick Start After Installation

### Option A: One-time Analysis
```bash
source venv/bin/activate
python3 main.py analyze
# Runs analysis, prints results, exits
```

### Option B: Interactive Bot
```bash
source venv/bin/activate
python3 main.py bot
# Bot runs 24/7, responds to Telegram commands
# Press Ctrl+C to stop
```

### Option C: Scheduled (Advanced)
```bash
source venv/bin/activate
python3 main.py scheduled
# Bot runs with scheduled analysis at market hours
```

---

## 📱 Setting Up Telegram Bot

### Step 1: Create Bot with BotFather
1. Open Telegram
2. Search for `@BotFather`
3. Send `/newbot`
4. Follow instructions to name your bot
5. Copy the HTTP API token

Example token: `123456789:ABCDEfghIjklMnoPqRStUvWxYz-1234567890`

### Step 2: Get Your Chat ID
1. Add the bot to your Telegram (search by its name)
2. Send any message to the bot
3. Go to: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
4. Replace `<YOUR_TOKEN>` with your actual token
5. Find `"id"` in the response

Example response:
```json
{
  "ok": true,
  "result": [
    {
      "update_id": 123456789,
      "message": {
        "message_id": 1,
        "date": 1234567890,
        "chat": {
          "id": 987654321,  <-- This is your chat ID
          "type": "private",
          "first_name": "Your Name"
        }
      }
    }
  ]
}
```

### Step 3: Update .env
```bash
nano .env
```

Edit these lines:
```ini
TELEGRAM_BOT_TOKEN=123456789:ABCDEfghIjklMnoPqRStUvWxYz-1234567890
TELEGRAM_CHAT_ID=987654321
```

### Step 4: Test Bot
```bash
python3 main.py bot
```

In Telegram, send: `/start`

You should get a response!

---

## ⏰ Setting Up Cron (Daily Execution)

### macOS/Linux

```bash
# Make script executable
chmod +x cron/run_bot.sh

# Edit crontab
crontab -e

# Add line for market hours (9:15 AM - 3:30 PM IST)
# Runs at: 10 AM, 12 PM, 2 PM, 3 PM
0 10,12,14,15 * * 1-5 /Users/omkarsarode/option_buying_selling_bot/cron/run_bot.sh

# Save (Ctrl+O, Enter, Ctrl+X in nano)

# Verify it's added
crontab -l
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (daily at specific time)
4. Set action: Start program
5. Program: `C:\path\to\venv\Scripts\python.exe`
6. Arguments: `main.py analyze`
7. Start in: `C:\path\to\option_buying_selling_bot`

---

## 📊 After Installation

### Verify Everything Works

```bash
# 1. Test price fetching
python3 << 'EOF'
from data.price_fetcher import price_fetcher
data = price_fetcher.get_stock_price('TCS.NS')
print(f"TCS Price: ₹{data['price']}")
EOF

# 2. Test Greeks
python3 << 'EOF'
from analysis.greeks_calculator import greeks_calculator
g = greeks_calculator.calculate_all_greeks(3500, 3500, 7, 0.25)
print(f"Delta: {g['delta']:.4f}")
EOF

# 3. Test technical analysis
python3 << 'EOF'
from data.price_fetcher import price_fetcher
from analysis.technical_analyzer import technical_analyzer
df = price_fetcher.get_historical_data('TCS.NS', '3mo')
analysis = technical_analyzer.analyze_all_indicators(df)
print(f"Trend: {analysis['trend']['trend']}")
EOF
```

### Check Logs

```bash
# View latest logs
tail -f logs/bot.log

# Search for specific symbol
grep "TCS.NS" logs/bot.log

# Check for errors
grep ERROR logs/bot.log | tail -20
```

---

## 🔄 Updating Dependencies

```bash
# Check for outdated packages
pip list --outdated

# Update all packages
pip install --upgrade -r requirements.txt

# Update specific package
pip install --upgrade python-telegram-bot

# Freeze current state (for reproducibility)
pip freeze > requirements.txt
```

---

## 💾 Backup

```bash
# Create backup of configuration
cp .env .env.backup

# Create backup of code
tar -czf option_bot_backup.tar.gz \
  --exclude=venv \
  --exclude=__pycache__ \
  --exclude=logs \
  --exclude=.git \
  .
```

---

## 🆘 Support

If installation fails:

1. **Check Python version:** `python3 --version` (need 3.10+)
2. **Check pip:** `python3 -m pip --version`
3. **Check venv:** `source venv/bin/activate`
4. **Reinstall:** `pip install --force-reinstall -r requirements.txt`
5. **Check logs:** `tail -100 logs/bot.log`
6. **Clean and restart:**
   ```bash
   deactivate
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

---

## ✅ Installation Complete!

You should now be ready to:
- ✅ Run analysis: `python3 main.py analyze`
- ✅ Start bot: `python3 main.py bot`
- ✅ Schedule jobs: `crontab -e`
- ✅ Monitor: `tail -f logs/bot.log`

**Next:** See QUICKSTART.md for usage examples!

---

**Date:** April 24, 2024  
**Version:** 1.0.0  
**Status:** ✅ Ready for Production
