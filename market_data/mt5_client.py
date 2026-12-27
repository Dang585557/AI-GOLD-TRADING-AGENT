"""Read-only market data access to a running MetaTrader 5 terminal."""
import MetaTrader5 as mt5
import pandas as pd

TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1, "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15, "M30": mt5.TIMEFRAME_M30,
    "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4,
    "D1": mt5.TIMEFRAME_D1,
}

def connect():
    if not mt5.initialize():
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")
    info = mt5.account_info()
    if info is None:
        raise RuntimeError(f"MT5 account unavailable: {mt5.last_error()}")
    if info.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        raise RuntimeError("Safety stop: this starter project only permits DEMO accounts.")
    return info

def get_rates(symbol: str, timeframe: str, count: int = 300) -> pd.DataFrame:
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    if not mt5.symbol_select(symbol, True):
        raise RuntimeError(f"Could not select {symbol}: {mt5.last_error()}")
    rows = mt5.copy_rates_from_pos(symbol, TIMEFRAMES[timeframe], 0, count)
    if rows is None or len(rows) < 60:
        raise RuntimeError(f"Not enough MT5 rates: {mt5.last_error()}")
    df = pd.DataFrame(rows)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    return df

def account_snapshot() -> dict:
    info = mt5.account_info()
    if info is None:
        raise RuntimeError(f"MT5 account_info failed: {mt5.last_error()}")
    return {"balance": float(info.balance), "equity": float(info.equity),
            "currency": info.currency, "trade_mode": int(info.trade_mode)}

def shutdown():
    mt5.shutdown()
