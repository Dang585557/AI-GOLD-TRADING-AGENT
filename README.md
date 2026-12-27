# AI GOLD TRADING AGENT

ระบบต้นแบบ AI ช่วยวิเคราะห์ XAUUSD และส่งสัญญาณให้ Expert Advisor (EA) บน MetaTrader 5 โดยออกแบบให้ **บัญชี DEMO เท่านั้น** ในรุ่นเริ่มต้น

> คำเตือน: โค้ดนี้เป็นโครงเริ่มต้นเพื่อการศึกษาและทดสอบ ไม่รับประกันกำไร และยังไม่พร้อมใช้งานเงินจริง ห้ามนำไปใช้กับบัญชีเงินจริง

## ภาพรวมการทำงาน

1. Python เชื่อมต่อ MT5 Desktop ที่เปิดอยู่ และอ่านแท่งราคา/ตัวชี้วัด
2. OpenAI วิเคราะห์ข้อมูลที่ได้รับและคืนค่า BUY / SELL / HOLD พร้อม SL/TP
3. Risk Manager ในเครื่องตรวจเงื่อนไขซ้ำ โดยไม่เชื่อ AI อย่างเดียว
4. หากผ่าน จะเขียนสัญญาณ CSV ลง MT5 Common Files
5. EA อ่านสัญญาณและส่งคำสั่งเฉพาะเมื่อบัญชีเป็น DEMO, สัญลักษณ์ตรงกัน, สัญญาณไม่หมดอายุ และไม่เกินขีดจำกัดรายวัน

## โครงสร้าง

- `ai_engine/` — วิเคราะห์ตลาดผ่าน OpenAI
- `market_data/` — อ่านข้อมูลจาก MT5 และคำนวณ EMA/RSI/ATR
- `news/` — จุดเชื่อมต่อข่าว (ยังไม่เชื่อมผู้ให้บริการข่าว)
- `risk_manager/` — ตรวจความเสี่ยงและกรองสัญญาณ
- `mt5_bridge/` — ส่งสัญญาณไปยัง Common Files
- `ea/` — EA สำหรับ MT5 (MQL5)
- `config/` — การตั้งค่าจาก environment
- `tests/` — การทดสอบเบื้องต้น

## ความต้องการ

- Windows 10/11
- MetaTrader 5 Desktop ติดตั้งและเปิดอยู่ พร้อมล็อกอินบัญชี DEMO
- Python 3.10+
- OpenAI API key ของคุณเอง

## ติดตั้งบน Windows

เปิด PowerShell ในโฟลเดอร์โปรเจกต์:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

เปิดไฟล์ `.env` แล้วใส่ `OPENAI_API_KEY` ด้วยตนเอง ห้ามส่ง API key ในแชตหรือ commit ลง GitHub

ตรวจสอบชื่อสัญลักษณ์ทองคำของโบรกเกอร์ใน Market Watch (บางบัญชีอาจใช้ชื่อเช่น XAUUSDm) แล้วแก้ `MT5_SYMBOL` ให้ตรง

## วิธีทดสอบแบบปลอดภัย

1. เปิด MT5 Desktop และตรวจให้แน่ใจว่าเป็นบัญชี DEMO
2. ติดตั้ง EA: คัดลอก `ea/AI_GOLD_EXECUTOR.mq5` ไปที่ `MQL5/Experts` ผ่าน File > Open Data Folder แล้ว Compile ใน MetaEditor
3. เปิดกราฟของสัญลักษณ์ที่ตั้งไว้ และติด EA
4. ตรวจ input `AllowLiveTrading=false`, `MaxLot=0.01`, `MaxDailyLossPercent=1.0`
5. รัน Python ด้วยคำสั่ง `python main.py` เมื่อพร้อมทดสอบ
6. ตรวจ Journal/Experts ใน MT5 และตรวจสัญญาณก่อนปล่อยให้ EA ทำงาน

## คำสั่ง

```powershell
python main.py
pytest
```

โปรแกรมทำงานแบบ one-shot: วิเคราะห์หนึ่งครั้งเมื่อสั่งรัน ไม่ได้วนเรียก AI ทุก tick

## ข้อจำกัดที่ต้องพัฒนาต่อก่อนทดสอบจริงจัง

- ยังไม่มีผู้ให้บริการข่าวสด ต้องเพิ่มแหล่งข่าวที่เชื่อถือได้และ timestamp
- การคำนวณ lot ยังใช้ lot คงที่แบบอนุรักษ์นิยม ไม่ใช่ position sizing ตามมูลค่าความเสี่ยงที่แม่นยำสำหรับทุกสัญญา
- ควรเพิ่ม spread/slippage checks, market-hours filter, duplicate-signal store, backtesting และ paper-trading log
- ควรทดสอบกับชื่อ symbol, digits, stop-level และ contract specification ของ Exness/บัญชี DEMO จริง
- EA จำกัดการขาดทุนรายวันสำหรับการหยุดเปิดรายการใหม่เท่านั้น ไม่ได้ปิดสถานะที่เปิดอยู่โดยอัตโนมัติ
- ก่อนเพิ่มความสามารถใด ๆ ต้องทดสอบ unit/integration และตรวจผลใน Strategy Tester กับบัญชี DEMO

## ความปลอดภัย

- `.env` ถูกระบุใน `.gitignore`
- EA ปฏิเสธบัญชีที่ไม่ใช่ DEMO
- Python ปฏิเสธบัญชีที่ไม่ใช่ DEMO
- ไม่มีการเก็บรหัสผ่านโบรกเกอร์ในโค้ด
