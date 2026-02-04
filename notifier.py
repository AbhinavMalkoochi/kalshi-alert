import logging
import requests
from config import settings
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

class Notifier:
    def __init__(self):
        self.phone = settings.textbelt_phone
        self.key = settings.textbelt_key
        
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_sms(self, message: str) -> bool:
        """
        Sends an SMS via Textbelt with retry logic.
        """
        logger.info(f"Sending SMS to {self.phone}...")
        try:
            resp = requests.post('https://textbelt.com/text', {
                'phone': self.phone,
                'message': message,
                'key': self.key,
            }, timeout=10)
            
            data = resp.json()
            if data.get('success'):
                logger.info("✅ SMS sent successfully")
                return True
            else:
                error_msg = data.get('error')
                quota_remaining = data.get('quotaRemaining')
                logger.error(f"❌ Textbelt failed: {error_msg} (Quota: {quota_remaining})")
                return False
        except Exception as e:
            logger.error(f"⚠️ Error sending SMS: {e}")
            raise # Trigger retry
