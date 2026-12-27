"""OpenAI market-analysis layer. It proposes; local risk controls dispose."""
import json
from openai import OpenAI

SYSTEM_PROMPT = """You are a cautious XAUUSD market-analysis assistant.
Analyze only the supplied market snapshot and supplied news. Do not invent live prices,
news, indicators, or certainty. Return JSON only with keys:
action (BUY, SELL, or HOLD), confidence (0..1), entry, stop_loss, take_profit,
reason, risks. Use numeric prices for entry/SL/TP; use nulls for HOLD.
Only propose a trade when the evidence is coherent and reward/risk is at least 1.5.
If data is insufficient, conflicting, stale, or news is missing, choose HOLD.
This is a demo research signal, not a guarantee or financial advice."""

def get_decision(api_key: str, model: str, market: dict, news: list[dict]) -> dict:
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Copy .env.example to .env.")
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(
                {"symbol": "XAUUSD", "market": market, "news": news},
                ensure_ascii=False
            )}
        ],
        temperature=0.1,
    )
    data = json.loads(response.choices[0].message.content)
    action = str(data.get("action", "HOLD")).upper()
    if action not in {"BUY", "SELL", "HOLD"}:
        raise ValueError("AI returned an invalid action")
    confidence = float(data.get("confidence", 0))
    if not 0 <= confidence <= 1:
        raise ValueError("AI confidence must be between 0 and 1")
    data["action"] = action
    data["confidence"] = confidence
    return data
