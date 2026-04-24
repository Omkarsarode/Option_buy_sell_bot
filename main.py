"""
Main entry point for the Options Trading Bot
Handles daily execution, scheduling, and bot startup
"""

import asyncio
import sys
from datetime import datetime, time
from utils.logger import logger, setup_logger
from utils.exceptions import BotException
from utils.helpers import is_market_open
from config import config
from telegram_bot.bot_handler import get_bot

# Setup logging
setup_logger('OptionBot', config.LOG_FILE, log_level=getattr(logger, 'level', 'INFO'))


class BotApplication:
    """Main bot application"""
    
    def __init__(self):
        """Initialize application"""
        self.bot = get_bot()
        self.logger = logger
    
    async def run_analysis_cycle(self):
        """Run a single analysis cycle"""
        try:
            from data.price_fetcher import price_fetcher
            from analysis.technical_analyzer import technical_analyzer
            from analysis.strategy_generator import strategy_generator
            
            self.logger.info("=" * 60)
            self.logger.info("Starting Analysis Cycle")
            self.logger.info("=" * 60)
            
            # Check if market is open
            if not is_market_open() and not config.DRY_RUN:
                self.logger.info("Market is closed, skipping analysis")
                return True
            
            # List of symbols to analyze
            symbols = list(config.PREFERRED_STOCKS)[:5]  # Analyze top 5
            
            self.logger.info(f"Analyzing {len(symbols)} symbols: {symbols}")
            
            successful_analyses = 0
            failed_analyses = 0
            
            for symbol in symbols:
                try:
                    self.logger.info(f"\n--- Analyzing {symbol} ---")
                    
                    # 1. Fetch price data
                    self.logger.info(f"Fetching price data for {symbol}")
                    price_data = price_fetcher.get_stock_price(symbol)
                    
                    if not price_data:
                        self.logger.warning(f"No price data for {symbol}")
                        failed_analyses += 1
                        continue
                    
                    self.logger.info(f"Current price: ₹{price_data['price']}")
                    
                    # 2. Fetch historical data
                    self.logger.info(f"Fetching historical data for {symbol}")
                    hist_data = price_fetcher.get_historical_data(symbol, period="3mo")
                    
                    if hist_data is None or hist_data.empty:
                        self.logger.warning(f"No historical data for {symbol}")
                        failed_analyses += 1
                        continue
                    
                    self.logger.info(f"Got {len(hist_data)} historical bars")
                    
                    # 3. Perform technical analysis
                    self.logger.info(f"Performing technical analysis")
                    technical_analysis = technical_analyzer.analyze_all_indicators(hist_data)
                    
                    if not technical_analysis:
                        self.logger.warning(f"Technical analysis failed for {symbol}")
                        failed_analyses += 1
                        continue
                    
                    self.logger.info(f"Technical indicators calculated")
                    self.logger.info(f"  - Trend: {technical_analysis.get('trend', {}).get('trend', 'N/A')}")
                    self.logger.info(f"  - RSI: {technical_analysis.get('rsi', {}).get('value', 'N/A'):.2f}")
                    
                    # 4. Generate strategy
                    self.logger.info(f"Generating trading strategy")
                    strategy = strategy_generator.generate_strategy(
                        symbol,
                        price_data['price'],
                        technical_analysis,
                        []
                    )
                    
                    if strategy:
                        self.logger.info(f"Strategy: {strategy.get('strategy_name', 'Unknown')}")
                        self.logger.info(f"Outlook: {strategy.get('outlook', 'Unknown')}")
                        successful_analyses += 1
                    else:
                        self.logger.warning(f"No strategy generated for {symbol}")
                        failed_analyses += 1
                
                except Exception as e:
                    self.logger.error(f"Error analyzing {symbol}: {e}", exc_info=True)
                    failed_analyses += 1
                    continue
            
            # Summary
            self.logger.info("\n" + "=" * 60)
            self.logger.info(f"Analysis Cycle Complete")
            self.logger.info(f"Successful: {successful_analyses}/{len(symbols)}")
            self.logger.info(f"Failed: {failed_analyses}/{len(symbols)}")
            self.logger.info("=" * 60)
            
            return True
        
        except Exception as e:
            self.logger.error(f"Fatal error in analysis cycle: {e}", exc_info=True)
            return False
    
    async def run_bot(self):
        """Run the Telegram bot"""
        try:
            self.logger.info("Starting Telegram bot...")
            
            if not config.TELEGRAM_BOT_TOKEN:
                self.logger.error("TELEGRAM_BOT_TOKEN not configured")
                return False
            
            # Initialize and run bot with polling
            await self.bot.run_polling()
            return True
        
        except Exception as e:
            self.logger.error(f"Error running bot: {e}", exc_info=True)
            return False
    
    async def run_scheduled(self):
        """Run bot with scheduled analysis"""
        try:
            from apscheduler.schedulers.asyncio import AsyncIOScheduler
            from apscheduler.triggers.cron import CronTrigger
            
            self.logger.info("Starting with scheduled analysis...")
            
            # Create scheduler
            scheduler = AsyncIOScheduler()
            
            # Schedule analysis during market hours
            # Run at 10 AM, 12 PM, 2 PM, 3 PM IST (every market day)
            scheduler.add_job(
                self.run_analysis_cycle,
                CronTrigger(hour='10,12,14,15', minute=0, day_of_week='0-4')
            )
            
            scheduler.start()
            
            self.logger.info("Scheduler started, running bot...")
            
            # Run bot in parallel
            await self.bot.run_polling()
            
        except ImportError:
            self.logger.warning("APScheduler not installed, running without scheduling")
            await self.run_analysis_cycle()
            await self.run_bot()
        except Exception as e:
            self.logger.error(f"Error in scheduled execution: {e}", exc_info=True)
            return False


async def main():
    """Main entry point"""
    try:
        logger.info("=" * 60)
        logger.info(f"Options Trading Bot Starting")
        logger.info(f"Time: {datetime.now()}")
        logger.info(f"Environment: {config.__class__.__name__}")
        logger.info("=" * 60)
        
        app = BotApplication()
        
        # Parse command line arguments
        if len(sys.argv) > 1:
            command = sys.argv[1].lower()
            
            if command == 'analyze':
                # Run single analysis cycle
                logger.info("Running single analysis cycle...")
                success = await app.run_analysis_cycle()
                sys.exit(0 if success else 1)
            
            elif command == 'bot':
                # Run bot only
                logger.info("Running Telegram bot...")
                await app.run_bot()
            
            elif command == 'scheduled':
                # Run with scheduling
                logger.info("Running with scheduling...")
                await app.run_scheduled()
            
            else:
                logger.error(f"Unknown command: {command}")
                print("\nUsage: python main.py [analyze|bot|scheduled]")
                print("  analyze   - Run single analysis cycle")
                print("  bot       - Run Telegram bot with polling")
                print("  scheduled - Run with scheduled analysis")
                sys.exit(1)
        
        else:
            # Default: run both bot and scheduled analysis
            logger.info("Running with scheduled analysis...")
            await app.run_scheduled()
    
    except KeyboardInterrupt:
        logger.info("Bot interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
        sys.exit(0)
