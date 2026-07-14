import argparse
import asyncio
import logging
import os
import time
import yaml
from dotenv import load_dotenv

from .market_discovery import discover_market, get_current_window_bucket
from .spot_feed import SpotFeed
from .signal_engine import evaluate_signal
from .risk_manager import RiskManager
from .execution import ExecutionManager
from .logging_and_reports import LogManager
from .alerts_telegram import TelegramAlerter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def main():
    parser = argparse.ArgumentParser(description="BTC 5m Polymarket Bot (v2)")
    parser.add_argument("--execute", action="store_true", help="Run in LIVE execution mode (places real orders).")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Run in DRY-RUN mode (default).")
    args = parser.parse_args()

    # Priority to --execute flag if provided, otherwise dry-run
    is_dry_run = not args.execute
    
    if args.execute:
        logger.warning("STARTED IN LIVE EXECUTE MODE. REAL MONEY WILL BE USED.")
    else:
        logger.info("STARTED IN DRY-RUN MODE. NO REAL ORDERS WILL BE PLACED.")

    load_dotenv()
    
    profile_name = os.getenv("PROFILE", "conservative")
    config_path = os.path.join(os.path.dirname(__file__), "..", "config", "profiles.yaml")
    
    with open(config_path, "r") as f:
        profiles = yaml.safe_load(f)
        config = profiles.get(profile_name, profiles['conservative'])

    risk_manager = RiskManager(config)
    exec_manager = ExecutionManager(is_dry_run=is_dry_run)
    alerter = TelegramAlerter()
    log_manager = LogManager()
    
    spot_feed = SpotFeed()
    
    asyncio.create_task(spot_feed.connect_ws())
    
    await alerter.send_alert(f"🤖 Bot Started. Profile: {profile_name}, Dry-Run: {is_dry_run}")
    
    entry_target = int(config.get('entry_window_seconds_left_target', 120))
    entry_tolerance = int(config.get('entry_window_tolerance_sec', 30))
    
    active_market = None
    
    while True:
        try:
            ts_now = int(time.time())
            bucket = get_current_window_bucket(ts_now)
            seconds_left = (bucket + 300) - ts_now
            
            if not active_market or active_market['slug'] != f"btc-updown-5m-{bucket}":
                logger.info(f"Discovering market for bucket {bucket}...")
                active_market = discover_market(bucket)
                if active_market:
                    logger.info(f"Found active market: {active_market['slug']}")
            
            if active_market and entry_target - entry_tolerance <= seconds_left <= entry_target + entry_tolerance:
                if spot_feed.is_stale(config.get('max_stale_sec', 15)):
                    logger.warning("Spot feed is stale. Skipping entry evaluation.")
                else:
                    pm_prices = exec_manager.get_market_prices(active_market['up_token_id'], active_market['down_token_id'])
                    
                    signal_data = evaluate_signal(spot_feed, pm_prices, config, seconds_left)
                    
                    if signal_data:
                        sigma_5m = signal_data['sigma_5m']
                        median_sigma = signal_data['median_sigma']
                        
                        if risk_manager.can_trade(sigma_5m, median_sigma):
                            stake = risk_manager.get_trade_size_usd()
                            token = active_market['up_token_id'] if signal_data['side'] == 'UP' else active_market['down_token_id']
                            
                            res = exec_manager.place_order(token, signal_data['price'], stake, 'BUY')
                            if res:
                                risk_manager.record_trade_result(0) # PnL updated later
                                msg = f"Trade {signal_data['side']} at ${signal_data['price']:.3f} | Edge: {signal_data['edge']:.3f} | Stake: ${stake}"
                                await alerter.send_alert(msg)
                                log_manager.log_trade(active_market['slug'], signal_data, stake, res)
                                
            await asyncio.sleep(5)
            
        except Exception as e:
            logger.error(f"Main loop error: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())
