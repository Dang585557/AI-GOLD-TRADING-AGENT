from types import SimpleNamespace
from config.settings import Settings
from risk_manager.guard import validate

def test_hold_is_blocked():
    cfg = Settings()
    result = validate({"action": "HOLD"}, {"trade_mode": 0, "balance": 1000},
                      cfg, SimpleNamespace(volume_max=1, volume_min=0.01, volume_step=0.01))
    assert not result.approved

def test_live_account_is_blocked():
    cfg = Settings()
    result = validate({"action":"BUY","confidence":0.99,"entry":2000,"stop_loss":1990,"take_profit":2020},
                      {"trade_mode": 2, "balance": 1000}, cfg,
                      SimpleNamespace(volume_max=1, volume_min=0.01, volume_step=0.01))
    assert not result.approved

def test_valid_demo_signal_is_approved():
    cfg = Settings()
    result = validate({"action":"BUY","confidence":0.99,"entry":2000,"stop_loss":1990,"take_profit":2020},
                      {"trade_mode": 0, "balance": 1000}, cfg,
                      SimpleNamespace(volume_max=1, volume_min=0.01, volume_step=0.01))
    assert result.approved
    assert result.volume <= cfg.max_lot
