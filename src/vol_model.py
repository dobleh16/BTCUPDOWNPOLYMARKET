import math
import numpy as np
from scipy.stats import t

def calculate_volatility(close_prices_1m, span=12):
    """Calculates EWMA sigma_5m and median sigma from a list of 1m close prices."""
    if not close_prices_1m or len(close_prices_1m) < 60:
        return None
        
    returns_5m = []
    # Aggregate to non-overlapping 5m returns
    for i in range(5, len(close_prices_1m), 5):
        p_prev = close_prices_1m[i-5]
        p_curr = close_prices_1m[i]
        if p_prev > 0:
            ret = (p_curr - p_prev) / p_prev
            returns_5m.append(ret)
            
    if len(returns_5m) < 10:
        return None
        
    # Calculate historical median volatility for the risk manager
    # We use Mean Absolute Deviation (MAD) scaled to approximate stdev for robustness
    mad = np.median([abs(r) for r in returns_5m])
    median_sigma_5m = mad * math.sqrt(math.pi / 2)

    # Calculate EWMA variance
    alpha = 2.0 / (span + 1.0)
    ewma_var = returns_5m[0]**2
    for r in returns_5m[1:]:
        ewma_var = alpha * (r**2) + (1 - alpha) * ewma_var
        
    sigma_5m = math.sqrt(ewma_var)
    
    return {
        'current': sigma_5m,
        'median': median_sigma_5m
    }

def calculate_fair_probability(delta, sigma_5m, spot_open_price, seconds_left, df=4):
    """Calculates the fair probability using a Student's t-distribution for fat tails."""
    if sigma_5m is None or spot_open_price is None or spot_open_price <= 0 or seconds_left <= 0:
        return None
        
    sigma_remaining = sigma_5m * math.sqrt(seconds_left / 300.0)
    
    if sigma_remaining == 0:
        return 1.0 if delta > 0 else 0.0
        
    threshold_return = -delta / spot_open_price
    
    # Scale t-distribution to match the variance
    # Variance of t-dist with df degrees of freedom is df / (df - 2) for df > 2
    scale = sigma_remaining * math.sqrt((df - 2) / df)
    
    # Calculate z-score equivalent for t-distribution
    t_stat = threshold_return / scale
    
    # Use scipy's t-distribution CDF
    p_fair_up = 1.0 - t.cdf(t_stat, df)
    
    return p_fair_up

