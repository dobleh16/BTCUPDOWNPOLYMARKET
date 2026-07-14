import asyncio
import time
import json
import logging
import requests
import websockets

logger = logging.getLogger(__name__)

BINANCE_WS_URL = "wss://stream.binance.com:9443/ws/btcusdt@bookTicker"
BINANCE_REST_KLINES = "https://api.binance.com/api/v3/klines"

class SpotFeed:
    def __init__(self):
        self.spot_open_price = None
        self.spot_now = None
        self.last_update_ts = 0
        self.current_bucket = None
        self.klines_1m = []
        
    async def connect_ws(self):
        while True:
            try:
                async with websockets.connect(BINANCE_WS_URL) as ws:
                    logger.info("Connected to Binance WS")
                    async for message in ws:
                        data = json.loads(message)
                        best_bid = float(data['b'])
                        best_ask = float(data['a'])
                        mid_price = (best_bid + best_ask) / 2.0
                        
                        ts_now = int(time.time())
                        bucket = ts_now - (ts_now % 300)
                        
                        if self.current_bucket != bucket:
                            # New window opened
                            self.current_bucket = bucket
                            self.spot_open_price = mid_price
                            self.fetch_recent_klines() # Fetch history for vol model
                            
                        self.spot_now = mid_price
                        self.last_update_ts = time.time()
            except Exception as e:
                logger.error(f"Binance WS error: {e}")
                await asyncio.sleep(2) # Exponential backoff

    def fetch_recent_klines(self):
        try:
            params = {
                'symbol': 'BTCUSDT',
                'interval': '1m',
                'limit': 360 # 6 hours of 1m data
            }
            res = requests.get(BINANCE_REST_KLINES, params=params, timeout=5)
            res.raise_for_status()
            data = res.json()
            # Just keep close prices
            self.klines_1m = [float(k[4]) for k in data]
        except Exception as e:
            logger.error(f"Error fetching klines: {e}")

    def get_delta(self):
        if self.spot_now is None or self.spot_open_price is None:
            return None
        return self.spot_now - self.spot_open_price

    def is_stale(self, max_stale_sec=8):
        return (time.time() - self.last_update_ts) > max_stale_sec
