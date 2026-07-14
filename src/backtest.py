import logging
import requests
import yaml
import os
from datetime import datetime, timedelta

from .vol_model import calculate_volatility, calculate_fair_probability
from .signal_engine import evaluate_signal

logging.basicConfig(level=logging.INFO, format='%(asctime)s - BACKTEST - %(message)s')
logger = logging.getLogger(__name__)

BINANCE_REST_KLINES = "https://api.binance.com/api/v3/klines"

def fetch_historical_klines(symbol='BTCUSDT', interval='1m', limit=1000):
    try:
        params = {'symbol': symbol, 'interval': interval, 'limit': limit}
        res = requests.get(BINANCE_REST_KLINES, params=params, timeout=5)
        res.raise_for_status()
        # [Open time, Open, High, Low, Close...]
        return [float(k[4]) for k in res.json()]
    except Exception as e:
        logger.error(f"Error fetching historical data: {e}")
        return []

def simulate_pm_pricing(delta_pct):
    """Mock Polymarket pricing based on spot price movement delta."""
    abs_delta = abs(delta_pct)
    if abs_delta < 0.00005:  # 0.005%
        return 0.50
    elif abs_delta < 0.0002:
        return 0.55
    elif abs_delta < 0.0005:
        return 0.65
    elif abs_delta < 0.0010:
        return 0.80
    else:
        return 0.92

def run_backtest():
    logger.info("Fetching last 1000 minutes of BTCUSDT 1m klines...")
    klines = fetch_historical_klines(limit=1000)
    if len(klines) < 120:
        logger.error("Not enough data to run backtest.")
        return
        
    # We need a rolling window
    windows = []
    
    # We will simulate the end of 5m windows.
    for i in range(120, len(klines), 5):
        # 120 minutes of history for vol calc
        history_for_vol = klines[i-120:i-5]
        window_open_price = klines[i-5]
        window_current_price = klines[i-1] # Simulate checking at minute 4 (seconds_left = 60)
        window_close_price = klines[i]
        
        delta = window_current_price - window_open_price
        delta_pct = delta / window_open_price
        
        pm_price_winning = simulate_pm_pricing(delta_pct)
        pm_price_losing = 1.0 - pm_price_winning
        
        # PM Prices
        if delta > 0:
            pm_prices = {'UP': pm_price_winning, 'DOWN': pm_price_losing}
        else:
            pm_prices = {'UP': pm_price_losing, 'DOWN': pm_price_winning}
            
        class MockSpotFeed:
            def __init__(self, d, open_p, hist):
                self.d = d
                self.spot_open_price = open_p
                self.klines_1m = hist
            def get_delta(self):
                return self.d
                
        mock_feed = MockSpotFeed(delta, window_open_price, history_for_vol)
        
        # Load config
        config = {'edge_threshold': 0.04} 
        
        signal = evaluate_signal(mock_feed, pm_prices, config, seconds_left=60)
        if signal:
            # Did it win?
            actual_move = window_close_price - window_open_price
            won = (signal['side'] == 'UP' and actual_move > 0) or (signal['side'] == 'DOWN' and actual_move < 0)
            
            pnl = 1.0 - signal['price'] if won else -signal['price']
            
            windows.append({
                'side': signal['side'],
                'edge': signal['edge'],
                'price_paid': signal['price'],
                'won': won,
                'pnl': pnl
            })
            
    if not windows:
        logger.info("No trades would have been executed in this period.")
        return
        
    wins = sum(1 for w in windows if w['won'])
    total_pnl = sum(w['pnl'] for w in windows)
    avg_edge = sum(w['edge'] for w in windows) / len(windows)
    
    logger.info(f"--- BACKTEST RESULTS ---")
    logger.info(f"Total Trades simulated: {len(windows)}")
    logger.info(f"Win Rate: {wins/len(windows)*100:.1f}%")
    logger.info(f"Total P&L (1 unit stakes): {total_pnl:.3f}")
    logger.info(f"Average Edge detected: {avg_edge:.3f}")
    
if __name__ == "__main__":
    run_backtest()
