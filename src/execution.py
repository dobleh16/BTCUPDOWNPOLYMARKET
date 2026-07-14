import logging
import os
import requests

# We try to import py_clob_client if available
try:
    from py_clob_client.client import ClobClient
    from py_clob_client.clob_types import OrderArgs, OrderType
    from py_clob_client.order_builder.constants import BUY
    HAS_CLOB = True
except ImportError:
    HAS_CLOB = False

logger = logging.getLogger(__name__)

class ExecutionManager:
    def __init__(self, is_dry_run: bool = True):
        self.is_dry_run = is_dry_run
        self.client = None
        self.host = os.getenv("POLYMARKET_HOST", "https://clob.polymarket.com")
        self._init_client()

    def _init_client(self):
        if not HAS_CLOB:
            logger.warning("py-clob-client not installed. Execution features will be limited to REST.")
            return
            
        chain_id = int(os.getenv("POLYMARKET_CHAIN_ID", "137"))
        
        if self.is_dry_run:
            logger.info("Initializing ClobClient in DRY-RUN mode (read-only).")
            self.client = ClobClient(self.host, chain_id=chain_id)
        else:
            private_key = os.getenv("POLYMARKET_PRIVATE_KEY")
            api_key = os.getenv("POLYMARKET_API_KEY", "")
            api_secret = os.getenv("POLYMARKET_API_SECRET", "")
            api_passphrase = os.getenv("POLYMARKET_API_PASSPHRASE", "")
            
            if not private_key or not api_key:
                raise ValueError("Missing POLYMARKET_PRIVATE_KEY or API credentials for real execution. Refusing to start in --execute mode.")
                
            from py_clob_client.credentials import ApiCreds
            creds = ApiCreds(api_key=api_key, api_secret=api_secret, api_passphrase=api_passphrase)
            
            logger.warning("!!! INITIALIZING CLOB CLIENT IN LIVE EXECUTE MODE !!!")
            self.client = ClobClient(self.host, chain_id, creds, private_key=private_key)
        
    def get_market_prices(self, token_up: str, token_down: str):
        """Fetch best ask for UP and DOWN tokens."""
        prices = {'UP': 1.0, 'DOWN': 1.0}
        
        try:
            # Polymarket orderbook API (public REST)
            res_up = requests.get(f"{self.host}/book?token_id={token_up}", timeout=5)
            if res_up.status_code == 200:
                book_up = res_up.json()
                if book_up.get('asks'):
                    prices['UP'] = float(book_up['asks'][0]['price'])
                    
            res_down = requests.get(f"{self.host}/book?token_id={token_down}", timeout=5)
            if res_down.status_code == 200:
                book_down = res_down.json()
                if book_down.get('asks'):
                    prices['DOWN'] = float(book_down['asks'][0]['price'])
        except Exception as e:
            logger.error(f"Error fetching Polymarket prices: {e}")
            
        return prices

    def place_order(self, token_id: str, price: float, size_usd: float, side: str = 'BUY'):
        """Places an order. Strongly gated by self.is_dry_run."""
        # CRITICAL SAFETY GATE
        if self.is_dry_run:
            logger.info(f"[DRY-RUN GATED] Would have placed {side} order for ${size_usd:.2f} USD at ${price:.3f} on token {token_id}")
            return {'status': 'dry_run_success', 'order_id': 'dry_run_mock_id'}
            
        if not self.client:
            logger.error("Client not initialized for real execution. Cannot place order.")
            return None
            
        logger.warning(f"[LIVE EXECUTION] Placing REAL {side} order for ${size_usd:.2f} USD at ${price:.3f} on {token_id}")
        
        if not HAS_CLOB:
            logger.error("Cannot place real order: py-clob-client is not installed.")
            return None

        try:
            size_shares = size_usd / price
            # Polymarket client expects size in float or string depending on version, we pass float
            order_args = OrderArgs(
                price=price,
                size=size_shares,
                side=BUY if side.upper() == 'BUY' else BUY, # Only buying is supported in this example
                token_id=token_id
            )
            
            signed_order = self.client.create_order(order_args)
            resp = self.client.post_order(signed_order, OrderType.FOK) # Fill Or Kill
            logger.info(f"[LIVE EXECUTION] Order response: {resp}")
            return resp
        except Exception as e:
            logger.error(f"[LIVE EXECUTION] Error placing order: {e}")
            return None
