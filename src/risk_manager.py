import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class RiskManager:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.daily_pnl = 0.0
        self.trades_today = 0
        self.consecutive_losses = 0
        
        # STRICT RULE: Stake must be a fixed USD amount, never a percentage of balance.
        self.stake_usd = float(config.get('stake_usd', 5.0))
        self.daily_max_loss = float(config.get('daily_max_loss_usd', 20.0))
        self.max_trades = int(config.get('max_trades_per_day', 10))
        self.kill_switch_losses = int(config.get('consecutive_loss_kill_switch', 4))
        
    def can_trade(self, current_sigma_5m: float, rolling_median_sigma: float = None) -> bool:
        """Evaluates if a new trade can be taken based on risk constraints."""
        if self.trades_today >= self.max_trades:
            logger.warning("Risk: Max trades per day reached.")
            return False
            
        if self.daily_pnl <= -self.daily_max_loss:
            logger.warning(f"Risk: Daily max loss (${self.daily_max_loss}) reached. Halting.")
            return False
            
        if self.consecutive_losses >= self.kill_switch_losses:
            logger.warning(f"Risk: Consecutive loss kill switch ({self.kill_switch_losses}) triggered.")
            return False
            
        if rolling_median_sigma and current_sigma_5m:
            if current_sigma_5m > 2 * rolling_median_sigma:
                logger.warning(f"Risk: Volatility regime too high. Current {current_sigma_5m:.5f} > 2 * Median {rolling_median_sigma:.5f}.")
                return False
                
        return True

    def get_trade_size_usd(self) -> float:
        """
        CRITICAL: Always returns the fixed USD stake.
        """
        return self.stake_usd
        
    def record_trade_result(self, pnl: float):
        self.daily_pnl += pnl
        self.trades_today += 1
        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
            
    def reset_daily_stats(self):
        self.daily_pnl = 0.0
        self.trades_today = 0
