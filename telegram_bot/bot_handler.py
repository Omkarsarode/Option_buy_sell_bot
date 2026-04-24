"""
Telegram bot handler and command processing
"""

import logging
from typing import Optional, Dict, Any
from telegram import Update, BotCommand
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ContextTypes, ConversationHandler
)
from datetime import datetime

from utils.logger import logger
from utils.exceptions import BotException
from config import config
from data.price_fetcher import price_fetcher
from data.options_fetcher import options_fetcher
from analysis.technical_analyzer import technical_analyzer
from analysis.greeks_calculator import greeks_calculator
from analysis.strategy_generator import strategy_generator
from telegram_bot.message_formatter import MessageFormatter, AnalysisReport


class TelegramBot:
    """Telegram bot handler"""
    
    def __init__(self):
        """Initialize bot"""
        self.formatter = MessageFormatter()
        self.token = config.TELEGRAM_BOT_TOKEN
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.app = None
        
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN not configured")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        try:
            welcome_msg = (
                f"🤖 *Welcome to Options Trading Bot*\n\n"
                f"This bot analyzes options chains and provides trading strategies.\n\n"
                f"Use /help to see available commands."
            )
            await update.message.reply_text(welcome_msg, parse_mode='Markdown')
        except Exception as e:
            logger.error(f"Error in start command: {e}")
            await update.message.reply_text(
                self.formatter.format_error_message(str(e)),
                parse_mode='Markdown'
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        try:
            help_msg = self.formatter.format_help_message()
            await update.message.reply_text(help_msg, parse_mode='Markdown')
        except Exception as e:
            logger.error(f"Error in help command: {e}")
    
    async def analyze_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /analyze SYMBOL command"""
        try:
            if not context.args:
                await update.message.reply_text(
                    "Usage: /analyze SYMBOL\nExample: /analyze TCS.NS",
                    parse_mode='Markdown'
                )
                return
            
            symbol = context.args[0].upper()
            
            # Send processing message
            processing_msg = await update.message.reply_text(
                f"📊 Analyzing {symbol}...",
                parse_mode='Markdown'
            )
            
            # Fetch price data
            try:
                price_data = price_fetcher.get_stock_price(symbol)
            except Exception as e:
                logger.error(f"Failed to fetch price for {symbol}: {e}")
                await processing_msg.edit_text(
                    self.formatter.format_error_message(f"Failed to fetch price data for {symbol}"),
                    parse_mode='Markdown'
                )
                return
            
            if not price_data:
                await processing_msg.edit_text(
                    self.formatter.format_error_message(f"No data found for {symbol}"),
                    parse_mode='Markdown'
                )
                return
            
            # Send price data
            price_msg = self.formatter.format_price_alert(symbol, price_data)
            await processing_msg.edit_text(price_msg, parse_mode='Markdown')
            
            # Fetch historical data for technical analysis
            try:
                hist_data = price_fetcher.get_historical_data(symbol, period="3mo")
                if hist_data is not None and not hist_data.empty:
                    # Perform technical analysis
                    technical_analysis = technical_analyzer.analyze_all_indicators(hist_data)
                    
                    # Send technical analysis
                    tech_msg = self.formatter.format_technical_analysis(symbol, technical_analysis)
                    await update.message.reply_text(tech_msg, parse_mode='Markdown')
                    
                    # Generate strategy
                    try:
                        strategy = strategy_generator.generate_strategy(
                            symbol,
                            price_data['price'],
                            technical_analysis,
                            []  # Empty options list for now
                        )
                        
                        if strategy:
                            strategy_msg = self.formatter.format_strategy(symbol, strategy)
                            await update.message.reply_text(strategy_msg, parse_mode='Markdown')
                    except Exception as e:
                        logger.error(f"Strategy generation error: {e}")
                
            except Exception as e:
                logger.error(f"Technical analysis error for {symbol}: {e}")
                await update.message.reply_text(
                    f"⚠️ Could not perform technical analysis",
                    parse_mode='Markdown'
                )
        
        except Exception as e:
            logger.error(f"Error in analyze command: {e}")
            await update.message.reply_text(
                self.formatter.format_error_message(str(e)),
                parse_mode='Markdown'
            )
    
    async def daily_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /daily command"""
        try:
            await update.message.reply_text(
                "📊 Generating daily summary...",
                parse_mode='Markdown'
            )
            
            # Analyze configured symbols
            symbols_to_analyze = list(config.PREFERRED_STOCKS)[:5]  # Top 5
            
            analysis_results = {}
            
            for symbol in symbols_to_analyze:
                try:
                    price_data = price_fetcher.get_stock_price(symbol)
                    hist_data = price_fetcher.get_historical_data(symbol, period="1mo")
                    
                    if hist_data is not None and not hist_data.empty:
                        tech_analysis = technical_analyzer.analyze_all_indicators(hist_data)
                        
                        # Get signal
                        signal_result = technical_analyzer.get_trading_signal(tech_analysis)
                        analysis_results[symbol] = signal_result
                
                except Exception as e:
                    logger.warning(f"Failed to analyze {symbol}: {e}")
                    continue
            
            # Format summary
            if analysis_results:
                summary_msg = self.formatter.format_daily_summary(analysis_results)
                await update.message.reply_text(summary_msg, parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "⚠️ Could not generate daily summary",
                    parse_mode='Markdown'
                )
        
        except Exception as e:
            logger.error(f"Error in daily command: {e}")
            await update.message.reply_text(
                self.formatter.format_error_message(str(e)),
                parse_mode='Markdown'
            )
    
    async def send_alert(self, message: str):
        """Send alert message to configured chat"""
        try:
            if not self.app or not self.chat_id:
                logger.warning("Bot not initialized or chat_id not set")
                return False
            
            # This would be used with webhook mode
            logger.info(f"Alert message prepared: {message[:50]}...")
            return True
        
        except Exception as e:
            logger.error(f"Error sending alert: {e}")
            return False
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle bot errors"""
        logger.error(f"Update {update} caused error {context.error}")
    
    async def initialize(self):
        """Initialize bot application"""
        try:
            logger.info("Initializing Telegram bot...")
            
            self.app = Application.builder().token(self.token).build()
            
            # Add command handlers
            self.app.add_handler(CommandHandler("start", self.start_command))
            self.app.add_handler(CommandHandler("help", self.help_command))
            self.app.add_handler(CommandHandler("analyze", self.analyze_command))
            self.app.add_handler(CommandHandler("daily", self.daily_command))
            
            # Add error handler
            self.app.add_error_handler(self.error_handler)
            
            # Set bot commands
            await self.app.bot.set_my_commands([
                BotCommand("start", "Start the bot"),
                BotCommand("analyze", "Analyze a stock (e.g., /analyze TCS.NS)"),
                BotCommand("daily", "Get daily summary"),
                BotCommand("help", "Show help message"),
            ])
            
            logger.info("Bot initialized successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error initializing bot: {e}")
            return False
    
    async def run_polling(self):
        """Run bot with polling"""
        try:
            if not self.app:
                if not await self.initialize():
                    return False
            
            logger.info("Starting bot with polling...")
            await self.app.run_polling()
            return True
        
        except Exception as e:
            logger.error(f"Error running bot: {e}")
            return False
    
    async def start(self):
        """Start bot in webhook mode (for production)"""
        try:
            if not self.app:
                if not await self.initialize():
                    return False
            
            logger.info("Starting bot with webhook...")
            await self.app.bot.set_webhook("https://your-domain/webhook")
            return True
        
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            return False


# Global bot instance
telegram_bot = None


def get_bot() -> TelegramBot:
    """Get or create bot instance"""
    global telegram_bot
    if telegram_bot is None:
        telegram_bot = TelegramBot()
    return telegram_bot


if __name__ == "__main__":
    import asyncio
    
    # Run bot
    bot = get_bot()
    asyncio.run(bot.run_polling())
