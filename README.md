# Options Trading Bot - Setup and Deployment Guide

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- pip (Python package manager)
- A Telegram account and bot token

### 2. Installation

#### Clone/Setup Repository
```bash
cd /Users/omkarsarode/option_buying_selling_bot
```

#### Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Configure Environment
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

**Required Configuration:**
- `TELEGRAM_BOT_TOKEN`: Get from BotFather on Telegram
- `TELEGRAM_CHAT_ID`: Your chat ID (get using /getid bot)

### 3. Running the Bot

#### Single Analysis Cycle
```bash
python main.py analyze
```

#### Run Telegram Bot (Polling Mode)
```bash
python main.py bot
```

#### Run with Scheduled Analysis
```bash
python main.py scheduled
```

---

## 📋 Features

✅ **Real-Time Price Fetching**
- Stock/Index prices using yfinance
- Automatic data validation
- Caching mechanism for efficiency

✅ **Options Chain Analysis**
- Liquid contract identification
- Bid-ask spread analysis
- Strike selection automation

✅ **Greeks Calculation**
- Delta (directional exposure)
- Gamma (delta acceleration)
- Theta (time decay)
- Vega (volatility sensitivity)
- Rho (interest rate sensitivity)

✅ **Technical Analysis**
- RSI, MACD, Bollinger Bands
- Moving Averages (20, 50, 200)
- Trend identification
- Support/Resistance levels
- Volume analysis

✅ **Strategy Generation**
- Bullish: Long Call, Bull Call Spread
- Bearish: Long Put, Bear Put Spread
- Neutral: Iron Butterfly, Short Strangle
- Risk management parameters

✅ **Telegram Integration**
- Real-time notifications
- Command-based analysis
- Daily summaries
- Error handling

---

## 🔧 Configuration

### Market Settings (config.py)
```python
MARKET_TIMEZONE = pytz.timezone('Asia/Kolkata')  # IST
MARKET_OPEN_TIME = time(9, 15)   # 9:15 AM
MARKET_CLOSE_TIME = time(15, 30) # 3:30 PM
```

### Trading Parameters
```python
DEFAULT_EXPIRY_DAYS = 7           # Weekly options
MIN_VOLUME_THRESHOLD = 100        # Min contract volume
MIN_OPEN_INTEREST = 1000          # Min open interest

# Greeks Targets
AGGRESSIVE_DELTA = 0.80
MODERATE_DELTA = 0.50
CONSERVATIVE_DELTA = 0.30
```

### Stocks & Indices to Monitor
```python
PREFERRED_STOCKS = [
    'TCS.NS', 'INFY.NS', 'WIPRO.NS', 'RELIANCE.NS', ...
]

INDICES = {
    'NIFTY50': {...},
    'BANKNIFTY': {...},
    'SENSEX': {...}
}
```

---

## 📊 Usage Examples

### Telegram Commands
```
/start              - Start the bot
/analyze TCS.NS     - Analyze TCS stock
/analyze NIFTY50    - Analyze NIFTY50 index
/daily              - Get daily summary
/help               - Show help message
```

### Python API Usage
```python
from data.price_fetcher import price_fetcher
from analysis.technical_analyzer import technical_analyzer
from analysis.greeks_calculator import greeks_calculator

# Fetch price
price_data = price_fetcher.get_stock_price("TCS.NS")
print(f"Current Price: ₹{price_data['price']}")

# Get historical data
hist_data = price_fetcher.get_historical_data("TCS.NS", period="3mo")

# Analyze
analysis = technical_analyzer.analyze_all_indicators(hist_data)
print(f"Trend: {analysis['trend']['trend']}")

# Calculate Greeks
greeks = greeks_calculator.calculate_all_greeks(
    spot_price=3500,
    strike_price=3500,
    time_to_expiry_days=7,
    implied_volatility=0.25,
    option_type='CALL'
)
print(f"Delta: {greeks['delta']}")
```

---

## 🐛 Troubleshooting

### Bot Not Responding
1. Check `TELEGRAM_BOT_TOKEN` is correct
2. Verify bot is running: `python main.py bot`
3. Check logs: `tail -f logs/bot.log`

### Data Fetching Failures
1. Verify internet connection
2. Check if market is open
3. Verify stock symbols are correct
4. Check yfinance API availability

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Verify installation
python -c "import telegram; print(telegram.__version__)"
```

### Permission Denied (macOS)
```bash
chmod +x cron/run_bot.sh
```

---

## ⏰ Scheduling (macOS/Linux)

### Using Cron for Daily Execution

#### 1. Create Execution Script
```bash
nano cron/run_bot.sh
```

**Content:**
```bash
#!/bin/bash
cd /Users/omkarsarode/option_buying_selling_bot
source venv/bin/activate
python main.py analyze >> logs/cron.log 2>&1
```

#### 2. Make Executable
```bash
chmod +x cron/run_bot.sh
```

#### 3. Add to Crontab
```bash
crontab -e
```

**Add these lines** (runs at market hours: 10 AM, 12 PM, 2 PM, 3 PM IST):
```cron
# Options Bot - Daily Analysis
0 10,12,14,15 * * 1-5 /Users/omkarsarode/option_buying_selling_bot/cron/run_bot.sh
```

**Note:** Cron uses system time, adjust if not in IST.

#### 4. Verify Cron Job
```bash
crontab -l  # List all cron jobs
```

### Using LaunchAgent (macOS Alternative)

Create `~/Library/LaunchAgents/com.optionsbot.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.optionsbot.scheduler</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/omkarsarode/option_buying_selling_bot/cron/run_bot.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <array>
        <dict>
            <key>Hour</key>
            <integer>10</integer>
            <key>Minute</key>
            <integer>0</integer>
            <key>Weekday</key>
            <integer>1</integer>
        </dict>
    </array>
    <key>StandardErrorPath</key>
    <string>/Users/omkarsarode/option_buying_selling_bot/logs/launchagent.log</string>
    <key>StandardOutPath</key>
    <string>/Users/omkarsarode/option_buying_selling_bot/logs/launchagent.log</string>
</dict>
</plist>
```

Load it:
```bash
launchctl load ~/Library/LaunchAgents/com.optionsbot.plist
```

---

## 🔐 Security

### Best Practices
1. **Never commit .env file** - Use .env.example instead
2. **Rotate API keys** regularly
3. **Use environment variables** for sensitive data
4. **Enable 2FA** on Telegram account
5. **Limit bot permissions** in Telegram settings
6. **Use HTTPS** for webhooks in production

### .gitignore
```
.env
.env.local
*.db
logs/*.log
*.pyc
__pycache__/
venv/
.DS_Store
```

---

## 📈 Performance Optimization

### Caching
- Prices cached for 60 seconds
- Technical indicators cached for 15 minutes
- Strategies cached per session

### API Optimization
- Batch requests where possible
- Use appropriate intervals
- Implement exponential backoff for retries
- Set timeouts (30 seconds default)

### Database
- Use SQLite for development
- PostgreSQL recommended for production
- Index frequently queried columns
- Archive old logs regularly

---

## 📊 Monitoring & Logs

### Log Locations
- **Main Log**: `logs/bot.log`
- **Cron Log**: `logs/cron.log` (if scheduled)
- **LaunchAgent Log**: `logs/launchagent.log` (macOS)

### Check Logs
```bash
# Real-time monitoring
tail -f logs/bot.log

# Search for errors
grep ERROR logs/bot.log

# Last 50 lines
tail -50 logs/bot.log

# Specific symbol analysis
grep "TCS.NS" logs/bot.log
```

### Log Format
```
2024-04-24 10:30:45 - OptionBot - INFO - Analyzing technical indicators
2024-04-24 10:30:46 - OptionBot - DEBUG - RSI calculated: 65.23
2024-04-24 10:30:47 - OptionBot - ERROR - Failed to fetch options chain
```

---

## 🚀 Deployment

### Docker Deployment (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py", "scheduled"]
```

Build and run:
```bash
docker build -t options-bot .
docker run -d --env-file .env options-bot
```

### Production Checklist
- [ ] All environment variables configured
- [ ] Database backed up
- [ ] Error notifications enabled
- [ ] Logging properly configured
- [ ] Cron jobs scheduled
- [ ] Monitoring set up
- [ ] Backup strategy in place

---

## 💡 Advanced Features

### Adding New Indicators
1. Add indicator calculation in `analysis/technical_analyzer.py`
2. Update `analyze_all_indicators()` method
3. Include in strategy generation

### Custom Strategies
1. Define in `analysis/strategy_generator.py`
2. Add greeks validation
3. Include risk management parameters

### Broker Integration
1. Implement broker API wrapper
2. Update `data/options_fetcher.py`
3. Add order placement capability

### Alert Customization
1. Modify message formatting in `telegram_bot/message_formatter.py`
2. Add custom emojis and styles
3. Create alert templates

---

## 📝 File Structure Reference

```
option_buying_selling_bot/
├── main.py                      # Entry point
├── config.py                    # Configuration
├── requirements.txt             # Dependencies
├── .env.example                 # Config template
├── ROADMAP.md                   # Project roadmap
├── README.md                    # This file
│
├── data/
│   ├── price_fetcher.py        # Stock/Index prices
│   └── options_fetcher.py      # Options chain
│
├── analysis/
│   ├── greeks_calculator.py    # Greeks calculation
│   ├── technical_analyzer.py   # Technical analysis
│   └── strategy_generator.py   # Strategy generation
│
├── telegram_bot/
│   ├── bot_handler.py          # Bot logic
│   └── message_formatter.py    # Message formatting
│
├── utils/
│   ├── logger.py               # Logging
│   ├── exceptions.py           # Exceptions
│   ├── constants.py            # Constants
│   └── helpers.py              # Utilities
│
├── cron/
│   └── run_bot.sh              # Cron script
│
└── logs/
    └── bot.log                 # Log file
```

---

## 📚 Additional Resources

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [yfinance Documentation](https://yfinance.readthedocs.io/)
- [Black-Scholes Model](https://en.wikipedia.org/wiki/Black%E2%80%93Scholes_model)
- [Technical Analysis](https://www.investopedia.com/terms/t/technicalanalysis.asp)

---

## 📞 Support & Troubleshooting

### Common Issues

**Q: Bot token not working?**
A: Ensure token is correct and bot is active on Telegram BotFather.

**Q: No data fetched?**
A: Check internet connection and verify symbols are correct.

**Q: Cron job not running?**
A: Verify crontab is set correctly: `crontab -l`

**Q: Memory leak?**
A: Clear cache regularly, check log file size, restart bot daily.

### Debug Mode
```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Run bot
python main.py bot
```

---

## 📋 TODO & Future Enhancements

- [ ] Database persistence
- [ ] Portfolio tracking
- [ ] Trade execution API
- [ ] Advanced risk management
- [ ] Machine learning predictions
- [ ] Web dashboard
- [ ] Multi-user support
- [ ] Alert customization
- [ ] Performance metrics
- [ ] Backtesting engine

---

**Last Updated**: April 24, 2024  
**Version**: 1.0.0  
**Status**: Production Ready
