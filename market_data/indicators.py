"""Small, transparent indicator set for AI context."""
import pandas as pd

def enrich(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["ema20"] = out["close"].ewm(span=20, adjust=False).mean()
    out["ema50"] = out["close"].ewm(span=50, adjust=False).mean()
    delta = out["close"].diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, float("nan"))
    out["rsi14"] = 100 - (100 / (1 + rs))
    tr = pd.concat([
        out["high"] - out["low"],
        (out["high"] - out["close"].shift()).abs(),
        (out["low"] - out["close"].shift()).abs()
    ], axis=1).max(axis=1)
    out["atr14"] = tr.ewm(alpha=1/14, adjust=False).mean()
    return out

def market_summary(df: pd.DataFrame) -> dict:
    x = enrich(df).dropna().tail(80)
    if x.empty:
        raise ValueError("Indicator data is empty")
    last = x.iloc[-1]
    return {
        "last_bar_utc": last["time"].isoformat(),
        "close": round(float(last["close"]), 3),
        "ema20": round(float(last["ema20"]), 3),
        "ema50": round(float(last["ema50"]), 3),
        "rsi14": round(float(last["rsi14"]), 2),
        "atr14": round(float(last["atr14"]), 3),
        "recent_high_80": round(float(x["high"].max()), 3),
        "recent_low_80": round(float(x["low"].min()), 3),
        "recent_closes": [round(float(v), 3) for v in x["close"].tail(12)]
    }
