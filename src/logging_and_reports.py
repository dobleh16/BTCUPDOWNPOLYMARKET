import sqlite3
import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class LogManager:
    def __init__(self, db_path=None):
        if db_path is None:
            # relative to src dir
            db_path = os.path.join(os.path.dirname(__file__), "..", "data", "trades.sqlite")
            
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    slug TEXT,
                    side TEXT,
                    p_fair REAL,
                    pm_price REAL,
                    edge REAL,
                    sigma_5m REAL,
                    stake_usd REAL,
                    status TEXT,
                    order_response TEXT
                )
            ''')
            conn.commit()

    def log_trade(self, slug, signal_data, stake, order_res):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO trades (timestamp, slug, side, p_fair, pm_price, edge, sigma_5m, stake_usd, status, order_response)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    datetime.utcnow().isoformat(),
                    slug,
                    signal_data['side'],
                    signal_data['p_fair'],
                    signal_data['price'],
                    signal_data['edge'],
                    signal_data['sigma_5m'],
                    stake,
                    'ENTERED',
                    json.dumps(order_res) if order_res else "{}"
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to log trade to DB: {e}")
