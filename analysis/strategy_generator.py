"""
Strategy generation module
Generates options trading strategies based on analysis
"""

from typing import Dict, List, Optional
from utils.logger import logger
from utils.exceptions import StrategyGenerationException
from utils.constants import Strategy, Trend
from config import config


class StrategyGenerator:
    """Generates trading strategies based on market analysis"""
    
    def __init__(self):
        """Initialize strategy generator"""
        self.max_strategies = config.MAX_POSITION_SIZE
    
    def generate_strategy(self, symbol: str, spot_price: float,
                         technical_analysis: Dict,
                         available_options: List[Dict]) -> Optional[Dict]:
        """
        Generate trading strategy based on analysis
        
        Args:
            symbol: Stock symbol
            spot_price: Current spot price
            technical_analysis: Technical analysis results
            available_options: List of available option contracts
            
        Returns:
            Dict with strategy recommendation or None
        """
        try:
            logger.info(f"Generating strategy for {symbol} at ₹{spot_price}")
            
            # Get trend
            trend_data = technical_analysis.get('trend', {})
            trend = trend_data.get('trend', Trend.SIDEWAYS.value)
            
            # Get technical signals
            rsi = technical_analysis.get('rsi', {})
            macd = technical_analysis.get('macd', {})
            bb = technical_analysis.get('bollinger_bands', {})
            
            # Determine strategy based on trend
            if trend == Trend.UPTREND.value:
                strategies = self._generate_bullish_strategies(
                    symbol, spot_price, available_options, rsi, macd, bb
                )
            elif trend == Trend.DOWNTREND.value:
                strategies = self._generate_bearish_strategies(
                    symbol, spot_price, available_options, rsi, macd, bb
                )
            else:
                strategies = self._generate_neutral_strategies(
                    symbol, spot_price, available_options, rsi, macd, bb
                )
            
            if not strategies:
                logger.warning(f"No strategies generated for {symbol}")
                return self._no_signal_strategy(symbol, spot_price)
            
            # Sort by risk-reward and select best
            best_strategy = strategies[0]
            
            logger.info(f"Generated strategy for {symbol}: {best_strategy['strategy_name']}")
            
            return best_strategy
            
        except Exception as e:
            logger.error(f"Error generating strategy: {e}")
            raise StrategyGenerationException(f"Strategy generation failed: {str(e)}")
    
    def _generate_bullish_strategies(self, symbol: str, spot_price: float,
                                     options: List[Dict],
                                     rsi: Dict, macd: Dict, bb: Dict) -> List[Dict]:
        """Generate bullish strategies"""
        strategies = []
        
        # Strategy 1: Long Call (if not too overbought)
        if rsi.get('value', 50) < config.RSI_OVERBOUGHT:
            atm_call = self._find_option(options, spot_price, 'CALL', 0)
            if atm_call:
                strategies.append({
                    'strategy_name': 'Long Call',
                    'strategy_type': Strategy.LONG_CALL.value,
                    'outlook': 'BULLISH',
                    'option': atm_call,
                    'quantity': 1,
                    'entry_price': atm_call.get('ltp', 0),
                    'profit_target': atm_call.get('ltp', 0) * 1.5,
                    'stop_loss': atm_call.get('ltp', 0) * 0.5,
                    'max_profit': 'Unlimited',
                    'max_loss': atm_call.get('ltp', 0),
                    'break_even': spot_price + atm_call.get('ltp', 0),
                    'probability': 0.55,
                    'risk_reward_ratio': 2.0,
                    'description': 'Buy Call option for bullish outlook'
                })
        
        # Strategy 2: Bull Call Spread (limited capital)
        atm_call = self._find_option(options, spot_price, 'CALL', 0)
        otm_call = self._find_option(options, spot_price, 'CALL', 1)
        
        if atm_call and otm_call:
            net_debit = atm_call.get('ltp', 0) - otm_call.get('ltp', 0)
            max_profit = otm_call.get('strike', 0) - atm_call.get('strike', 0) - net_debit
            
            strategies.append({
                'strategy_name': 'Bull Call Spread',
                'strategy_type': Strategy.BULL_CALL_SPREAD.value,
                'outlook': 'BULLISH',
                'options': [atm_call, otm_call],
                'actions': ['BUY', 'SELL'],
                'quantity': 1,
                'net_debit': net_debit,
                'profit_target': spot_price + max_profit * 0.7,
                'stop_loss': spot_price - net_debit,
                'max_profit': max_profit,
                'max_loss': net_debit,
                'break_even': spot_price + net_debit,
                'probability': 0.60,
                'risk_reward_ratio': max_profit / net_debit if net_debit > 0 else 0,
                'description': 'Buy ATM Call + Sell OTM Call for limited risk'
            })
        
        # Strategy 3: Call Ratio Spread (for high IV)
        # ... additional strategies
        
        return strategies
    
    def _generate_bearish_strategies(self, symbol: str, spot_price: float,
                                     options: List[Dict],
                                     rsi: Dict, macd: Dict, bb: Dict) -> List[Dict]:
        """Generate bearish strategies"""
        strategies = []
        
        # Strategy 1: Long Put
        if rsi.get('value', 50) > config.RSI_OVERSOLD:
            atm_put = self._find_option(options, spot_price, 'PUT', 0)
            if atm_put:
                strategies.append({
                    'strategy_name': 'Long Put',
                    'strategy_type': Strategy.LONG_PUT.value,
                    'outlook': 'BEARISH',
                    'option': atm_put,
                    'quantity': 1,
                    'entry_price': atm_put.get('ltp', 0),
                    'profit_target': atm_put.get('ltp', 0) * 1.5,
                    'stop_loss': atm_put.get('ltp', 0) * 0.5,
                    'max_profit': atm_put.get('strike', 0) - atm_put.get('ltp', 0),
                    'max_loss': atm_put.get('ltp', 0),
                    'break_even': spot_price - atm_put.get('ltp', 0),
                    'probability': 0.55,
                    'risk_reward_ratio': 2.0,
                    'description': 'Buy Put option for bearish outlook'
                })
        
        # Strategy 2: Bear Put Spread
        atm_put = self._find_option(options, spot_price, 'PUT', 0)
        otm_put = self._find_option(options, spot_price, 'PUT', -1)
        
        if atm_put and otm_put:
            net_credit = atm_put.get('ltp', 0) - otm_put.get('ltp', 0)
            max_profit = net_credit
            max_loss = atm_put.get('strike', 0) - otm_put.get('strike', 0) - net_credit
            
            strategies.append({
                'strategy_name': 'Bear Put Spread',
                'strategy_type': Strategy.BEAR_PUT_SPREAD.value,
                'outlook': 'BEARISH',
                'options': [atm_put, otm_put],
                'actions': ['SELL', 'BUY'],
                'quantity': 1,
                'net_credit': net_credit,
                'profit_target': spot_price - max_loss * 0.7,
                'stop_loss': spot_price + max_loss,
                'max_profit': max_profit,
                'max_loss': max_loss,
                'break_even': spot_price - net_credit,
                'probability': 0.60,
                'risk_reward_ratio': max_profit / max_loss if max_loss > 0 else 0,
                'description': 'Sell ATM Put + Buy OTM Put for credit'
            })
        
        return strategies
    
    def _generate_neutral_strategies(self, symbol: str, spot_price: float,
                                     options: List[Dict],
                                     rsi: Dict, macd: Dict, bb: Dict) -> List[Dict]:
        """Generate neutral/sideways strategies"""
        strategies = []
        
        # Strategy 1: Short Strangle (if IV is high)
        atm_call = self._find_option(options, spot_price, 'CALL', 1)
        atm_put = self._find_option(options, spot_price, 'PUT', -1)
        
        if atm_call and atm_put:
            net_credit = atm_call.get('ltp', 0) + atm_put.get('ltp', 0)
            max_loss = max(
                atm_call.get('strike', 0) - atm_put.get('strike', 0)
            )
            
            strategies.append({
                'strategy_name': 'Short Strangle',
                'strategy_type': 'SHORT_STRANGLE',
                'outlook': 'NEUTRAL',
                'options': [atm_call, atm_put],
                'actions': ['SELL', 'SELL'],
                'quantity': 1,
                'net_credit': net_credit,
                'max_profit': net_credit,
                'max_loss': max_loss - net_credit,
                'probability': 0.65,
                'description': 'Sell OTM Call + Sell OTM Put for credit'
            })
        
        # Strategy 2: Iron Butterfly (low capital)
        strategies.append({
            'strategy_name': 'Iron Butterfly',
            'strategy_type': Strategy.IRON_CONDOR.value,
            'outlook': 'NEUTRAL',
            'description': 'Sell straddle and buy OTM spreads'
        })
        
        return strategies
    
    def _no_signal_strategy(self, symbol: str, spot_price: float) -> Dict:
        """Return no-signal strategy"""
        return {
            'strategy_name': 'No Clear Signal',
            'strategy_type': 'HOLD',
            'outlook': 'NEUTRAL',
            'description': f'No clear trading signal for {symbol}',
            'recommendation': 'Wait for better setup',
            'action': 'HOLD'
        }
    
    def _find_option(self, options: List[Dict], spot_price: float,
                     option_type: str, offset: int) -> Optional[Dict]:
        """
        Find option at specific strike offset from ATM
        offset: 0=ATM, 1=OTM, -1=ITM
        """
        if not options:
            return None
        
        # Filter by option type
        typed_options = [o for o in options if o.get('option_type') == option_type]
        
        if not typed_options:
            return None
        
        # Sort by strike distance from spot
        typed_options.sort(key=lambda x: abs(x.get('strike', 0) - spot_price))
        
        if offset == 0:  # ATM
            return typed_options[0] if typed_options else None
        elif offset == 1:  # OTM
            # For CALL: higher strike, for PUT: lower strike
            if option_type == 'CALL':
                otm = [o for o in typed_options if o.get('strike', 0) > spot_price]
                return otm[0] if otm else None
            else:
                otm = [o for o in typed_options if o.get('strike', 0) < spot_price]
                return otm[0] if otm else None
        elif offset == -1:  # ITM
            if option_type == 'CALL':
                itm = [o for o in typed_options if o.get('strike', 0) < spot_price]
                return itm[-1] if itm else None
            else:
                itm = [o for o in typed_options if o.get('strike', 0) > spot_price]
                return itm[-1] if itm else None
        
        return None
    
    def get_risk_management(self, strategy: Dict) -> Dict:
        """
        Generate risk management parameters for strategy
        
        Args:
            strategy: Strategy dict
            
        Returns:
            Dict with risk management details
        """
        return {
            'capital_required': strategy.get('max_loss', 0),
            'stop_loss': strategy.get('stop_loss'),
            'profit_target': strategy.get('profit_target'),
            'max_drawdown_percent': config.DEFAULT_RISK_PERCENT,
            'position_size': 1,
            'trailing_stop': False,
        }


# Global instance
strategy_generator = StrategyGenerator()


if __name__ == "__main__":
    gen = StrategyGenerator()
    print("Strategy generator initialized")
