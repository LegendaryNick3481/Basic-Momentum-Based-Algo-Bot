import asyncio
import pandas as pd
from collections import deque
from datetime import datetime
import websockets
import json

# --- Config ---
ticker = "NSE:KALYANKJIL"
t = 60  # buffer size
qty = 20
margin = 5
price_buffer = deque(maxlen=t)

# --- State variables ---
buy = False
buy_price = 0
entry_time = None
threshold = 0
trades = []

# --- Regulatory Charges ---
def calculate_intraday_charges(buy_value, sell_value, brokerage_rate=0.03, max_brokerage=20):
    turnover = buy_value + sell_value
    brokerage_buy = min(max_brokerage, (brokerage_rate / 100) * buy_value)
    brokerage_sell = min(max_brokerage, (brokerage_rate / 100) * sell_value)
    total_brokerage = brokerage_buy + brokerage_sell
    etc = turnover * (325 / 1e7)
    stt = sell_value * 0.00025
    sebi_charges = turnover * (10 / 1e7)
    stamp_duty = buy_value * 0.00003
    gst = 0.18 * (total_brokerage + etc)
    nse_ipft = turnover * (10 / 1e7)
    total_charges = round(total_brokerage + etc + stt + sebi_charges + stamp_duty + gst + nse_ipft, 2)
    return total_charges

# --- Threshold Logic ---
def update_threshold(profit):
    if profit < -0.30:
        return 0
    elif 0.25 <= profit < 0.50:
        return 0.40
    elif 0.50 <= profit < 0.75:
        return 0.60
    else:
        return 0.80

# --- Simulated Trade Execution ---
def simulate_buy(ltp, timestamp):
    global buy, buy_price, entry_time
    buy = True
    buy_price = ltp
    entry_time = timestamp
    print(f"[PAPER BUY ] Time: {timestamp}, Price: {ltp}")

def simulate_sell(ltp, timestamp):
    global buy, buy_price, entry_time
    profit = (ltp - buy_price) * qty * margin
    charges = calculate_intraday_charges(buy_price * qty * margin, ltp * qty * margin)
    net_profit = profit - charges
    print(f"[PAPER SELL] Time: {timestamp}, Price: {ltp}, Net Profit: ₹{net_profit:.2f}")

    trades.append({
        "buy_time": entry_time,
        "sell_time": timestamp,
        "buy_price": buy_price,
        "sell_price": ltp,
        "gross_profit": round(profit, 2),
        "charges": round(charges, 2),
        "net_profit": round(net_profit, 2)
    })

    buy = False
    buy_price = 0
    entry_time = None

# --- Trading Logic ---
async def trading_logic():
    global threshold
    while True:
        await asyncio.sleep(1)
        if len(price_buffer) < t:
            continue

        ltp = price_buffer[-1]
        timestamp = datetime.now()

        if not buy:
            change = ((ltp - price_buffer[0]) / price_buffer[0]) * 100
            if change >= 0.3:
                simulate_buy(ltp, timestamp)
        else:
            profit_per_unit = ltp - buy_price
            threshold = update_threshold(profit_per_unit)
            if profit_per_unit >= threshold:
                simulate_sell(ltp, timestamp)

async def listen_to_fake_socket():
    uri = "ws://localhost:8765"
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to fake LTP feed.")
            async for message in websocket:
                try:
                    data = json.loads(message)
                    ltp = float(data.get("ltp", 0))
                    price_buffer.append(ltp)
                except Exception as e:
                    print("Failed to parse message:", e)
    except websockets.exceptions.ConnectionClosedError as e:
        print(f"WebSocket closed unexpectedly: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")



# --- Main ---
async def main():
    task1 = asyncio.create_task(listen_to_fake_socket())
    task2 = asyncio.create_task(trading_logic())
    await asyncio.gather(task1, task2)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n--- Session ended. Saving trade log. ---")
        df_trades = pd.DataFrame(trades)
        df_trades.to_csv("paper_trades_log.csv", index=False)
        print(df_trades)
        print(f"Total Net PnL: ₹{df_trades['net_profit'].sum():.2f}")
