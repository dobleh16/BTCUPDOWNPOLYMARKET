import logging
from .vol_model import calculate_volatility, calculate_fair_probability

logger = logging.getLogger(__name__)

def evaluate_signal(spot_feed, polymarket_prices, config, seconds_left):
    """
    Evaluates whether there's an edge between our fair probability and polymarket's price.
    polymarket_prices should be a dict: {'UP': ask_price, 'DOWN': ask_price}
    """
    delta = spot_feed.get_delta()
    if delta is None:
        return None
        
    vol_data = calculate_volatility(spot_feed.klines_1m)
    if vol_data is None:
        return None
        
    sigma_5m = vol_data['current']
    median_sigma = vol_data['median']
        
    p_fair_up = calculate_fair_probability(delta, sigma_5m, spot_feed.spot_open_price, seconds_left)
    
    if p_fair_up is None:
        return None
        
    p_fair_down = 1.0 - p_fair_up
    
    # Calculate the edge for both sides
    edge_up = p_fair_up - polymarket_prices.get('UP', 1.0)
    edge_down = p_fair_down - polymarket_prices.get('DOWN', 1.0)
    
    edge_threshold = float(config.get('edge_threshold', 0.05))
    
    signal = None
    best_edge = 0
    target_price = None
    
    # CRITICAL: Strictly check if the edge is positive and greater than the threshold.
    # This prevents buying blindly just because a side is "favorite".
    if edge_up > edge_threshold and edge_up > edge_down:
        signal = 'UP'
        best_edge = edge_up
        target_price = polymarket_prices.get('UP')
    elif edge_down > edge_threshold and edge_down > edge_up:
        signal = 'DOWN'
        best_edge = edge_down
        target_price = polymarket_prices.get('DOWN')
        
    logger.info(
        f"SignalEval | Delta: {delta:.2f} | p_fair_UP: {p_fair_up:.3f} | PM_UP: {polymarket_prices.get('UP', 1.0):.3f} | "
        f"edge_UP: {edge_up:.3f} || p_fair_DN: {p_fair_down:.3f} | PM_DN: {polymarket_prices.get('DOWN', 1.0):.3f} | "
        f"edge_DN: {edge_down:.3f}"
    )
        
    if signal:
        return {
            'side': signal,
            'edge': best_edge,
            'p_fair': p_fair_up if signal == 'UP' else p_fair_down,
            'price': target_price,
            'sigma_5m': sigma_5m,
            'median_sigma': median_sigma
        }
    return None
