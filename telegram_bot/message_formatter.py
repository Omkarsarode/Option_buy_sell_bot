"""
Message formatting for Telegram bot
Formats analysis and strategy results into readable messages
"""

from typing import Dict, Optional
from utils.constants import EMOJIS, MESSAGE_TEMPLATES
from utils.helpers import format_price, format_percentage


class MessageFormatter:
    """Formats bot messages for Telegram"""
    
    @staticmethod
    def format_price_alert(symbol: str, price_data: Dict) -> str:
        """Format price data alert message"""
        msg = f"{EMOJIS['chart']} *Stock: {symbol}*\n"
        msg += f"├ Current Price: {format_price(price_data.get('price', 0))}\n"
        
        if price_data.get('open'):
            change = price_data['price'] - price_data['open']
            change_pct = (change / price_data['open']) * 100
            emoji = EMOJIS['bull'] if change >= 0 else EMOJIS['bear']
            
            msg += f"├ Open: {format_price(price_data['open'])}\n"
            msg += f"├ High: {format_price(price_data.get('high', 0))}\n"
            msg += f"├ Low: {format_price(price_data.get('low', 0))}\n"
            msg += f"└ Change: {emoji} {format_percentage(change_pct)} ({format_price(change)})\n"
        
        return msg
    
    @staticmethod
    def format_technical_analysis(symbol: str, analysis: Dict) -> str:
        """Format technical analysis message"""
        msg = f"\n{EMOJIS['chart']} *Technical Analysis: {symbol}*\n\n"
        
        # RSI
        rsi = analysis.get('rsi', {})
        if rsi:
            msg += f"*RSI ({rsi.get('value', 'N/A'):.2f})*\n"
            msg += f"  {rsi.get('signal', 'NEUTRAL')}\n\n"
        
        # MACD
        macd = analysis.get('macd', {})
        if macd:
            msg += f"*MACD*\n"
            msg += f"  Line: {macd.get('macd', 0):.4f}\n"
            msg += f"  Signal: {macd.get('interpretation', 'NEUTRAL')}\n\n"
        
        # Bollinger Bands
        bb = analysis.get('bollinger_bands', {})
        if bb:
            msg += f"*Bollinger Bands*\n"
            msg += f"  Position: {bb.get('position', 'N/A')}\n"
            msg += f"  Bands: {format_price(bb.get('lower_band', 0))} - {format_price(bb.get('upper_band', 0))}\n\n"
        
        # Trend
        trend = analysis.get('trend', {})
        if trend:
            trend_emoji = EMOJIS['bull'] if trend.get('trend') == 'UPTREND' else EMOJIS['bear']
            msg += f"*Trend: {trend_emoji} {trend.get('trend', 'UNKNOWN')}*\n"
        
        return msg
    
    @staticmethod
    def format_greeks(symbol: str, strike: float, greeks: Dict, option_type: str) -> str:
        """Format Greeks message"""
        msg = f"\n{EMOJIS['target']} *Greeks Analysis: {symbol} {option_type} {strike}*\n\n"
        
        msg += f"*Delta:* {greeks.get('delta', 0):.4f}\n"
        msg += f"  (Directional Exposure)\n\n"
        
        msg += f"*Gamma:* {greeks.get('gamma', 0):.6f}\n"
        msg += f"  (Delta Acceleration)\n\n"
        
        theta = greeks.get('theta', 0)
        theta_emoji = "✅" if theta > 0 else "❌"
        msg += f"*Theta:* {theta_emoji} {theta:.6f}\n"
        msg += f"  (Time Decay - Daily)\n\n"
        
        vega = greeks.get('vega', 0)
        vega_emoji = "⬆️" if vega > 0 else "⬇️"
        msg += f"*Vega:* {vega_emoji} {vega:.4f}\n"
        msg += f"  (IV Sensitivity)\n\n"
        
        return msg
    
    @staticmethod
    def format_strategy(symbol: str, strategy: Dict) -> str:
        """Format strategy recommendation message"""
        msg = f"\n{EMOJIS['target']} *Strategy: {strategy.get('strategy_name', 'Unknown')}*\n\n"
        
        msg += f"📊 *Outlook:* {strategy.get('outlook', 'NEUTRAL')}\n\n"
        
        if 'option' in strategy:
            option = strategy['option']
            msg += f"📍 *Strike:* {format_price(option.get('strike', 0))}\n"
            msg += f"💰 *Price:* {format_price(option.get('ltp', 0))}\n"
        
        if strategy.get('max_profit'):
            msg += f"📈 *Max Profit:* {format_price(strategy.get('max_profit', 0))}\n"
        
        if strategy.get('max_loss'):
            msg += f"📉 *Max Loss:* {format_price(strategy.get('max_loss', 0))}\n"
        
        if strategy.get('risk_reward_ratio'):
            msg += f"⚖️ *RR Ratio:* {strategy.get('risk_reward_ratio', 0):.2f}\n"
        
        msg += f"\n💡 *Strategy:* {strategy.get('description', '')}\n"
        
        return msg
    
    @staticmethod
    def format_daily_summary(symbols_analysis: Dict[str, Dict]) -> str:
        """Format daily summary message"""
        msg = f"{EMOJIS['chart']} *Daily Options Alert Summary*\n\n"
        
        bullish_count = sum(1 for a in symbols_analysis.values() 
                          if a.get('signal', '') in ['STRONG_BUY', 'BUY'])
        bearish_count = sum(1 for a in symbols_analysis.values() 
                           if a.get('signal', '') in ['STRONG_SELL', 'SELL'])
        neutral_count = len(symbols_analysis) - bullish_count - bearish_count
        
        msg += f"📈 Bullish: {bullish_count}\n"
        msg += f"📉 Bearish: {bearish_count}\n"
        msg += f"➡️ Neutral: {neutral_count}\n\n"
        
        msg += "*Top Opportunities:*\n\n"
        
        # Sort by signal strength
        sorted_analysis = sorted(
            symbols_analysis.items(),
            key=lambda x: x[1].get('strength', 'MODERATE'),
            reverse=True
        )
        
        for symbol, analysis in sorted_analysis[:5]:
            signal = analysis.get('signal', 'NEUTRAL')
            emoji = EMOJIS['bull'] if 'BUY' in signal else EMOJIS['bear'] if 'SELL' in signal else '➡️'
            msg += f"{emoji} *{symbol}*: {signal}\n"
        
        return msg
    
    @staticmethod
    def format_error_message(error_msg: str) -> str:
        """Format error message"""
        return f"{EMOJIS['error']} *Error*\n{error_msg}"
    
    @staticmethod
    def format_help_message() -> str:
        """Format help message"""
        msg = f"{EMOJIS['info']} *Options Trading Bot - Help*\n\n"
        msg += "*Commands:*\n"
        msg += "/start - Start the bot\n"
        msg += "/analyze SYMBOL - Analyze a stock/index\n"
        msg += "/daily - Get daily summary\n"
        msg += "/help - Show this help message\n\n"
        msg += "*Symbols:* TCS.NS, INFY.NS, SBIN.NS, NIFTY50, BANKNIFTY, etc.\n"
        return msg


class AnalysisReport:
    """Generates comprehensive analysis reports"""
    
    @staticmethod
    def generate_full_report(symbol: str, price_data: Dict, 
                            technical_analysis: Dict,
                            greeks_analysis: Dict,
                            strategy: Dict) -> str:
        """Generate full analysis report"""
        formatter = MessageFormatter()
        
        report = f"{'='*50}\n"
        report += f"COMPREHENSIVE ANALYSIS: {symbol}\n"
        report += f"{'='*50}\n\n"
        
        # Price section
        report += formatter.format_price_alert(symbol, price_data)
        
        # Technical section
        report += formatter.format_technical_analysis(symbol, technical_analysis)
        
        # Greeks section
        if greeks_analysis:
            report += formatter.format_greeks(
                symbol,
                greeks_analysis.get('strike_price', 0),
                greeks_analysis,
                'CALL'  # or determine dynamically
            )
        
        # Strategy section
        report += formatter.format_strategy(symbol, strategy)
        
        report += f"\n{'='*50}\n"
        
        return report


if __name__ == "__main__":
    formatter = MessageFormatter()
    print(formatter.format_help_message())
