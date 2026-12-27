"""One-shot analysis runner. Run manually after checking MT5 is on DEMO."""
import MetaTrader5 as mt5
from config.settings import Settings
from market_data.mt5_client import connect, get_rates, account_snapshot, shutdown
from market_data.indicators import market_summary
from news.provider import get_latest_news
from ai_engine.decision import get_decision
from risk_manager.guard import validate
from mt5_bridge.signal_writer import write_signal

def main():
    cfg = Settings()
    try:
        account = connect()
        rates = get_rates(cfg.symbol, cfg.timeframe, cfg.bars)
        summary = market_summary(rates)
        news = get_latest_news()
        decision = get_decision(cfg.openai_api_key, cfg.openai_model, summary, news)
        print("AI decision:", decision)
        if decision["action"] == "HOLD":
            print("No trade: AI selected HOLD.")
            return
        info = mt5.symbol_info(cfg.symbol)
        if info is None:
            raise RuntimeError(f"Symbol info unavailable for {cfg.symbol}")
        result = validate(decision, account_snapshot(), cfg, info)
        if not result.approved:
            print("Risk manager blocked signal:", result.reason)
            return
        terminal = mt5.terminal_info()
        if terminal is None:
            raise RuntimeError("MT5 terminal information unavailable")
        path = write_signal(terminal.commondata_path + "/Files", cfg.symbol,
                            decision, result.volume, cfg.signal_max_age_seconds)
        print(f"Approved DEMO signal written to: {path}")
        print("The MT5 EA must be attached to the matching chart to process it.")
    finally:
        shutdown()

if __name__ == "__main__":
    main()
