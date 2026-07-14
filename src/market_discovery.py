import time
import requests
import logging

logger = logging.getLogger(__name__)

GAMMA_API_URL = "https://gamma-api.polymarket.com/events"

def get_current_window_bucket(ts=None):
    if ts is None:
        ts = int(time.time())
    return ts - (ts % 300)

def discover_market(target_bucket=None):
    if target_bucket is None:
        target_bucket = get_current_window_bucket()
        
    slug = f"btc-updown-5m-{target_bucket}"
    try:
        response = requests.get(f"{GAMMA_API_URL}?slug={slug}", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            logger.info(f"Market not found for slug {slug}")
            return None
            
        event = data[0]
        if 'markets' not in event or not event['markets']:
            return None
            
        market = event['markets'][0]
        
        # Determine token IDs for UP and DOWN
        tokens = market.get('tokens', [])
        if len(tokens) != 2:
            return None
            
        up_token = None
        down_token = None
        
        for token in tokens:
            outcome = token.get('outcome', '').upper()
            if 'UP' in outcome or 'YES' in outcome:
                up_token = token.get('token_id')
            else:
                down_token = token.get('token_id')
                
        return {
            'slug': slug,
            'condition_id': market.get('conditionId'),
            'active': market.get('active'),
            'closed': market.get('closed'),
            'end_date': market.get('endDate'),
            'up_token_id': up_token,
            'down_token_id': down_token
        }
    except Exception as e:
        logger.error(f"Error discovering market {slug}: {e}")
        return None
