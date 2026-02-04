import datetime
import json
import logging
import os
import re
import signal
import sys
import time
from typing import Dict, List, Set

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from notifier import Notifier

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("market_monitor.log")
    ]
)
logger = logging.getLogger("KalshiAlert")

class KalshiMonitor:
    def __init__(self):
        self.running = True
        self.notifier = Notifier()
        self.seen_markets: Set[str] = self._load_seen_markets()
        
        # Compile regex for performance
        # \b matches word boundaries. We escape keywords to be safe.
        pattern_str = '|'.join(r'\b' + re.escape(k.lower()) + r'\b' for k in settings.keywords)
        self.keyword_regex = re.compile(pattern_str)

        # Setup Signal Handling
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

    def _handle_signal(self, signum, frame):
        logger.info(f"\n🛑 Received signal {signum}. Shutting down gracefully...")
        self.running = False

    def _load_seen_markets(self) -> Set[str]:
        if os.path.exists(settings.seen_markets_file):
            try:
                with open(settings.seen_markets_file, 'r') as f:
                    return set(json.load(f))
            except Exception as e:
                logger.error(f"Failed to load seen markets: {e}")
                return set()
        
        os.makedirs(os.path.dirname(settings.seen_markets_file), exist_ok=True)
        return set()

    def _save_seen_markets(self):
        try:
            with open(settings.seen_markets_file, 'w') as f:
                json.dump(list(self.seen_markets), f)
        except Exception as e:
            logger.error(f"Failed to save seen markets: {e}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def fetch_markets(self) -> List[Dict]:
        """Fetch open markets from Kalshi API."""
        url = f"{settings.kalshi_base_url}/markets"
        params = {"status": "open", "limit": 1000} # Get many to ensure we don't miss any recent ones
        
        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return data.get('markets', [])
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            raise

    def is_relevant(self, market: Dict) -> bool:
        """Check if market matches our keywords."""
        title = market.get('title', '')
        subtitle = market.get('subtitle', '')
        ticker = market.get('ticker', '')
        
        # Combine and normalize
        text = f"{title} {subtitle} {ticker}".lower()
        return bool(self.keyword_regex.search(text))

    def run(self):
        logger.info("🚀 Kalshi AI Market Monitor Started")
        logger.info(f"👀 Watching for {len(settings.keywords)} keywords")
        logger.info(f"⏱️  Poll interval: {settings.poll_interval}s")
        
        while self.running:
            try:
                start_time = time.time()
                markets = self.fetch_markets()
                
                new_findings = 0
                for market in markets:
                    ticker = market.get('ticker')
                    
                    if ticker in self.seen_markets:
                        continue
                        
                    if self.is_relevant(market):
                        self._process_new_market(market)
                        new_findings += 1
                    
                    # Mark as seen regardless to avoid re-processing strings next loop
                    # Note: Ideally we only mark processed ones, but for efficiency in this loop we mark all current open ones?
                    # Actually, if we mark IRRELEVANT ones as seen, we save regex checks.
                    # Good trade-off.
                    self.seen_markets.add(ticker)

                if new_findings > 0:
                    self._save_seen_markets()
                
                # Sleep dynamic amount to maintain interval
                elapsed = time.time() - start_time
                sleep_time = max(1, settings.poll_interval - elapsed)
                
                if self.running:
                    time.sleep(sleep_time)
                    
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}")
                if self.running:
                    time.sleep(settings.poll_interval)
        
        logger.info("👋 Monitor stopped.")

    def _process_new_market(self, market):
        title = market.get('title')
        ticker = market.get('ticker')
        # Handle price: yes_price might be missing or None
        yes_price = market.get('yes_price')
        if yes_price is None:
             yes_price = market.get('last_price', 0)
        
        url = f"https://kalshi.com/markets/{ticker}"
        
        msg = f"🤖 NEW AI MARKET: {title}\n💰 Price: {yes_price}¢\n🔗 {url}"
        logger.info(f"Found match: {title}")
        self.notifier.send_sms(msg)

if __name__ == "__main__":
    monitor = KalshiMonitor()
    monitor.run()
