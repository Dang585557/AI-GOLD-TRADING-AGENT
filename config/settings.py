"""Environment-backed configuration."""
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    symbol: str = os.getenv("MT5_SYMBOL", "XAUUSD")
    timeframe: str = os.getenv("MT5_TIMEFRAME", "M15").upper()
    bars: int = int(os.getenv("MT5_BARS", "300"))
    max_risk_percent: float = float(os.getenv("MAX_RISK_PERCENT", "0.25"))
    max_daily_loss_percent: float = float(os.getenv("MAX_DAILY_LOSS_PERCENT", "1.0"))
    max_lot: float = float(os.getenv("MAX_LOT", "0.01"))
    min_confidence: float = float(os.getenv("MIN_CONFIDENCE", "0.75"))
    signal_max_age_seconds: int = int(os.getenv("SIGNAL_MAX_AGE_SECONDS", "90"))

    @property
    def timeframe_code(self):
        # Resolved in market_data.mt5_client to avoid importing MT5 at config time.
        return self.timeframe
