// Demo-only executor for signals produced by the Python agent.
// Install in MT5: File > Open Data Folder > MQL5 > Experts, then compile in MetaEditor.
#property strict
#include <Trade/Trade.mqh>
CTrade trade;

input bool AllowLiveTrading = false; // Hard safety lock: leave false.
input double MaxLot = 0.01;
input double MaxDailyLossPercent = 1.0;
input int MaxDeviationPoints = 30;
input string SignalFile = "AI_GOLD\\signal.csv";

datetime lastSignalTime = 0;
double dayStartEquity = 0.0;
int dayOfYear = -1;

bool DailyLossLimitReached()
{
   MqlDateTime now; TimeToStruct(TimeCurrent(), now);
   if(now.day_of_year != dayOfYear)
   {
      dayOfYear = now.day_of_year;
      dayStartEquity = AccountInfoDouble(ACCOUNT_EQUITY);
   }
   if(dayStartEquity <= 0) return true;
   double lossPct = (dayStartEquity - AccountInfoDouble(ACCOUNT_EQUITY)) / dayStartEquity * 100.0;
   return lossPct >= MaxDailyLossPercent;
}

int OnInit()
{
   if((ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO)
   {
      Print("SAFETY STOP: AI GOLD EA only runs on a DEMO account.");
      return INIT_FAILED;
   }
   if(AllowLiveTrading)
   {
      Print("SAFETY STOP: live trading switch is not supported in this starter build.");
      return INIT_FAILED;
   }
   dayStartEquity = AccountInfoDouble(ACCOUNT_EQUITY);
   MqlDateTime now; TimeToStruct(TimeCurrent(), now); dayOfYear = now.day_of_year;
   trade.SetDeviationInPoints(MaxDeviationPoints);
   EventSetTimer(2);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason) { EventKillTimer(); }

void OnTimer()
{
   if(DailyLossLimitReached()) { Print("Daily loss limit reached; no new trades."); return; }
   int h = FileOpen(SignalFile, FILE_READ|FILE_CSV|FILE_ANSI|FILE_COMMON, ',');
   if(h == INVALID_HANDLE) return;
   string action = FileReadString(h);
   string symbol = FileReadString(h);
   double volume = FileReadNumber(h);
   double sl = FileReadNumber(h);
   double tp = FileReadNumber(h);
   long created = (long)FileReadNumber(h);
   int maxAge = (int)FileReadNumber(h);
   FileClose(h);

   if(created <= 0 || created == lastSignalTime) return;
   if(TimeGMT() - created > maxAge || created > TimeGMT() + 5) { Print("Stale/future signal ignored."); return; }
   if(symbol != _Symbol) { Print("Signal symbol does not match chart."); return; }
   if(volume <= 0 || volume > MaxLot) { Print("Signal volume exceeds EA cap."); return; }
   if(action != "BUY" && action != "SELL") return;
   if(PositionSelect(symbol)) { Print("Existing position found; ignoring new signal."); lastSignalTime=created; return; }

   double ask = SymbolInfoDouble(symbol, SYMBOL_ASK);
   double bid = SymbolInfoDouble(symbol, SYMBOL_BID);
   bool valid = (action=="BUY" && sl < ask && tp > ask) || (action=="SELL" && sl > bid && tp < bid);
   if(!valid) { Print("Invalid SL/TP relative to current market; signal rejected."); lastSignalTime=created; return; }

   bool ok = false;
   if(action=="BUY") ok = trade.Buy(volume, symbol, 0.0, sl, tp, "AI GOLD DEMO");
   else ok = trade.Sell(volume, symbol, 0.0, sl, tp, "AI GOLD DEMO");
   lastSignalTime = created;
   if(!ok) Print("Order failed: ", trade.ResultRetcode(), " ", trade.ResultRetcodeDescription());
   else Print("DEMO order placed. Ticket: ", trade.ResultOrder());
}
