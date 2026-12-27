"""Local hard limits; never rely on the language model for risk enforcement."""
from dataclasses import dataclass

@dataclass
class RiskResult:
    approved: bool
    reason: str
    volume: float = 0.0

def validate(decision: dict, account: dict, settings, symbol_info) -> RiskResult:
    if account.get("trade_mode") != 0:  # MetaTrader5.ACCOUNT_TRADE_MODE_DEMO
        return RiskResult(False, "Only DEMO accounts are permitted")
    if account["balance"] <= 0:
        return RiskResult(False, "Invalid account balance")
    if decision.get("action") not in {"BUY", "SELL"}:
        return RiskResult(False, "AI decision is HOLD")
    if float(decision.get("confidence", 0)) < settings.min_confidence:
        return RiskResult(False, "Confidence below configured minimum")

    try:
        entry = float(decision["entry"])
        sl = float(decision["stop_loss"])
        tp = float(decision["take_profit"])
    except (KeyError, TypeError, ValueError):
        return RiskResult(False, "Missing or invalid entry/SL/TP")
    if min(entry, sl, tp) <= 0:
        return RiskResult(False, "Prices must be positive")
    action = decision["action"]
    if action == "BUY" and not (sl < entry < tp):
        return RiskResult(False, "BUY requires SL < entry < TP")
    if action == "SELL" and not (tp < entry < sl):
        return RiskResult(False, "SELL requires TP < entry < SL")

    risk_distance = abs(entry - sl)
    reward_distance = abs(tp - entry)
    if risk_distance <= 0 or reward_distance / risk_distance < 1.5:
        return RiskResult(False, "Reward/risk below 1.5")

    # Conservative fixed demo lot. Accurate contract-value sizing is broker-specific.
    step = float(symbol_info.volume_step)
    min_volume = float(symbol_info.volume_min)
    max_volume = min(settings.max_lot, float(symbol_info.volume_max))
    if step <= 0 or min_volume <= 0 or max_volume < min_volume:
        return RiskResult(False, "Broker minimum volume exceeds configured lot cap")
    volume = (max_volume // step) * step
    if volume < min_volume:
        return RiskResult(False, "Calculated volume is below broker minimum")
    return RiskResult(True, "Approved by local demo guards", round(volume, 8))
