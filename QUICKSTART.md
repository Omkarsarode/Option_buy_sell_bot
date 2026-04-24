# Quick Start Guide - Options Trading Bot

## ⚡ 5-Minute Setup

### Step 1: Clone/Access Repository
```bash
cd /Users/omkarsarode/option_buying_selling_bot
```

### Step 2: Install Python Dependencies
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install all requirements
pip install -r requirements.txt
```

### Step 3: Configure Telegram Bot
1. **Get Bot Token:**
   - Open Telegram and search for `@BotFather`
   - Send `/newbot`
   - Follow the steps to create your bot
   - Copy the HTTP API token

2. **Get Your Chat ID:**
   - Add the bot to your Telegram
   - Send any message to the bot
   - Go to: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   - Find your `"id"` in the chat object

3. **Configure .env:**
   ```bash
   cp .env.example .env
   nano .env
   ```
   
   Update with your values:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   ENVIRONMENT=development
   ```

### Step 4: Test the Bot
```bash
# Run single analysis
python main.py analyze

# Expected output: Analysis logs, no errors
```

### Step 5: Run the Bot
```bash
# Start bot (it will respond to Telegram commands)
python main.py bot

# In another terminal, send Telegram commands:
# /start
# /analyze TCS.NS
# /daily
# /help
```

---

## 📱 Telegram Commands

Once the bot is running, send these commands in Telegram:

```
/start              - Initialize bot
/analyze TCS.NS     - Get analysis for TCS stock
/analyze NIFTY50    - Get analysis for NIFTY50 index
/daily              - Get summary of top opportunities
/help               - Show help
```

---

## 🔍 Understanding the Output

### Price Alert
```
📊 Stock: TCS.NS
├ Current Price: ₹3,456.50
├ Open: ₹3,450.00
├ High: ₹3,480.00
├ Low: ₹3,440.00
└ Change: 📈 +0.19% (₹6.50)
```

### Technical Analysis
```
RSI (65.23)
  OVERBOUGHT

MACD
  Line: 0.0145
  Signal: BULLISH

Bollinger Bands
  Position: ABOVE_MIDDLE
  Bands: ₹3,400.50 - ₹3,510.25

Trend: 📈 UPTREND
```

### Strategy Recommendation
```
Strategy: Bull Call Spread
Outlook: BULLISH

📍 Strike: ₹3,500.00
💰 Price: ₹45.00

Max Profit: ₹55.00
Max Loss: ₹45.00
RR Ratio: 1.22

Strategy: Buy ATM Call + Sell OTM Call for limited risk
```

---

## 🛠️ Daily Automation

### Option 1: Cron Job (Recommended for macOS)

```bash
# Make script executable
chmod +x cron/run_bot.sh

# Open crontab editor
crontab -e

# Add this line (runs at 10 AM, 12 PM, 2 PM, 3 PM every weekday)
0 10,12,14,15 * * 1-5 /Users/omkarsarode/option_buying_selling_bot/cron/run_bot.sh

# Verify it's added
crontab -l
```

### Option 2: Run 24/7 Bot Server

```bash
# Terminal 1: Keep bot running
python main.py bot

# Bot will respond to Telegram commands in real-time
# Logs appear in logs/bot.log
```

---

## 🧪 Testing

### Run Unit Tests
```bash
# Run all tests
python -m pytest test_bot.py -v

# Run specific test
python -m pytest test_bot.py::TestGreeksCalculator::test_atm_call_delta -v
```

### Manual Testing
```bash
# Test data fetching
python -c "from data.price_fetcher import price_fetcher; print(price_fetcher.get_stock_price('TCS.NS'))"

# Test Greeks calculation
python -c "from analysis.greeks_calculator import greeks_calculator; print(greeks_calculator.calculate_all_greeks(3500, 3500, 7, 0.25, 'CALL'))"

# Test strategy generation
python -c "from analysis.strategy_generator import strategy_generator; print('Generator ready')"
```

---

## 📊 Monitoring

### Check Logs
```bash
# Real-time monitoring
tail -f logs/bot.log

# See recent errors
grep ERROR logs/bot.log | tail -20

# Count successful analyses
grep "Analysis completed" logs/bot.log | wc -l
```

### Log Examples
```
2024-04-24 10:30:45 - OptionBot - INFO - Starting Analysis Cycle
2024-04-24 10:30:46 - OptionBot - INFO - Fetching price data for TCS.NS
2024-04-24 10:30:47 - OptionBot - INFO - Current price: ₹3456.50
2024-04-24 10:30:48 - OptionBot - INFO - Performing technical analysis
2024-04-24 10:30:49 - OptionBot - INFO - Strategy: Bull Call Spread
2024-04-24 10:30:50 - OptionBot - INFO - Analysis Cycle Complete
```

---

## 🚀 Common Use Cases

### 1. Analyze a Single Stock
```bash
python -c "
from data.price_fetcher import price_fetcher
from analysis.technical_analyzer import technical_analyzer

df = price_fetcher.get_historical_data('TCS.NS', period='3mo')
analysis = technical_analyzer.analyze_all_indicators(df)
print(f\"Trend: {analysis['trend']['trend']}\")
print(f\"RSI: {analysis['rsi']['value']:.2f}\")
"
```

### 2. Calculate Option Greeks
```bash
python -c "
from analysis.greeks_calculator import greeks_calculator

greeks = greeks_calculator.calculate_all_greeks(
    spot_price=3500,
    strike_price=3500,
    time_to_expiry_days=7,
    implied_volatility=0.25,
    option_type='CALL'
)
print(f\"Delta: {greeks['delta']:.4f}\")
print(f\"Theta: {greeks['theta']:.6f}\")
print(f\"Vega: {greeks['vega']:.4f}\")
"
```

### 3. Get Daily Summary
```bash
python main.py analyze

# Analyzes configured stocks and prints summary
```

---

## ❌ Troubleshooting

### Bot Not Responding in Telegram

**Problem:** Bot doesn't reply to commands
```bash
# Solution 1: Check token
grep TELEGRAM_BOT_TOKEN .env

# Solution 2: Verify bot is running
ps aux | grep "python main.py"

# Solution 3: Check logs for errors
tail -50 logs/bot.log

# Solution 4: Test with simple command
curl https://api.telegram.org/botYOUR_TOKEN/getMe
```

### Data Fetching Fails

**Problem:** "No data available for symbol"
```bash
# Solution 1: Verify symbol format
# Correct: TCS.NS (Indian), AAPL (US)

# Solution 2: Check internet connection
ping -c 5 google.com

# Solution 3: Test yfinance directly
python -c "import yfinance; print(yfinance.Ticker('TCS.NS').info)"
```

### Import Errors

**Problem:** "ModuleNotFoundError"
```bash
# Solution: Reinstall packages
pip install --upgrade -r requirements.txt

# Verify installation
pip list | grep pandas
```

### Memory Issues

**Problem:** Bot uses too much memory
```bash
# Solution 1: Check memory usage
ps aux | grep python

# Solution 2: Restart bot
# Kill the process and restart

# Solution 3: Clear cache
python -c "from data.price_fetcher import price_fetcher; price_fetcher.clear_cache()"
```

---

## 📈 Performance Tips

1. **Cache prices** - Enabled by default (60s TTL)
2. **Limit symbols** - Analyze top 5-10 stocks instead of all
3. **Batch requests** - Fetch multiple symbols in one call
4. **Schedule analysis** - Run at market hours only (9:15 AM - 3:30 PM IST)
5. **Archive logs** - Keep logs < 100 MB

---

## 🔐 Security Checklist

- [ ] Changed default passwords
- [ ] Environment variables set in .env (never commit)
- [ ] Bot token is private
- [ ] Limited bot permissions in Telegram
- [ ] Running in virtual environment
- [ ] Regular backups of database
- [ ] Monitoring enabled

---

## 📚 Next Steps

1. **Understand Greeks:** Read about Delta, Gamma, Theta, Vega
2. **Learn Strategies:** Study Bull Calls, Bear Puts, Spreads
3. **Add Indicators:** Customize technical analysis
4. **Test Trading:** Use dry run mode before real trades
5. **Monitor:** Check logs regularly

---

## 💡 Pro Tips

- Run analysis at **10 AM, 12 PM, 2 PM, 3 PM IST** for best signals
- Use **Bull Call Spread** when moderately bullish (safer)
- Use **Short Strangle** in neutral markets with high IV
- Check **Greeks impact** before entering trades
- Always use **stop losses** (configured: 1%)
- Target **profit at 3%** (configurable)

---

## 🆘 Getting Help

### Check These Resources
1. **Logs** - `tail -f logs/bot.log`
2. **Code Comments** - Read the docstrings
3. **Config** - Review `config.py` for settings
4. **Tests** - Run `test_bot.py` to verify components

### Common Questions

**Q: How often should I run analysis?**
A: Cron job at market hours (10 AM, 12 PM, 2 PM, 3 PM)

**Q: What symbols are supported?**
A: Any NSE/BSE symbol (TCS.NS, INFY.NS, NIFTY50, BANKNIFTY, etc.)

**Q: Can I run multiple instances?**
A: Yes, but use different chat IDs to avoid conflicts

**Q: How accurate are the Greeks?**
A: Uses Black-Scholes model, accurate for 1-60 DTE options

**Q: What IV should I use?**
A: Auto-calculated from option prices or use broker provided IV

---

## 📊 Next Phase: Production

When ready for production:

1. [ ] Switch ENVIRONMENT to `production`
2. [ ] Set LOG_LEVEL to `INFO`
3. [ ] Configure PostgreSQL database
4. [ ] Set up daily backups
5. [ ] Enable error notifications
6. [ ] Monitor system resources
7. [ ] Set up health checks
8. [ ] Document your modifications

---

**Congratulations!** Your bot is ready to analyze options 🚀

For detailed documentation, see `README.md` and `ROADMAP.md`
