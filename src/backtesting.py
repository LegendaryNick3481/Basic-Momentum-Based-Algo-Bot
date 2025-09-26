import pandas as pd
from collections import deque

pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)
pd.set_option("display.width", None)

# Parameters
t = 60  # number of 1s intervals (60 seconds = 1 minute window)
margin = 5
qty = 10
tc = 0.5  # trailing stop loss coefficient (fixed value)
tsl = 0  # trailing stop loss value
regulatory_fees = 0
price_buffer = deque(maxlen=t)

# Load data
df = pd.read_csv("irfc_1s_data.csv", parse_dates=["timestamp"])  # assumes 'timestamp' and 'ltp' columns

# Trade state variables
buy = False
buy_price = 0
entry_time = None
peak_price = 0
trades = []
forceSell = False

# Charge calculation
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
    return round(total_brokerage + etc + stt + sebi_charges + stamp_duty + gst + nse_ipft, 2)

# Backtest loop
for _, row in df.iterrows():
    timestamp = row["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
    ltp = row["ltp"]
    price_buffer.append(ltp)

    if len(price_buffer) < t:
        continue

    # Buy Logic
    if not buy:
        price_change = round(((price_buffer[-1] - price_buffer[0]) / price_buffer[0]) * 100, 2)
        if price_change >= 0.50:
            buy = True
            buy_price = ltp
            peak_price = ltp
            tsl = peak_price - tc  # Initialize trailing stop loss
            entry_time = timestamp
            print(f"[BUY ] Time: {timestamp}, Price: {ltp}, Change: {price_change}%")

    # Sell Logic
    else:
        # Update peak and TSL
        if ltp > peak_price:
            peak_price = ltp
            tsl = peak_price - tc

        if ltp <= tsl:
            forceSell = True

        profit_per_unit = ltp - buy_price

        if timestamp.split(" ")[1] == "15:29:55" or forceSell:
            forceSell = False
            gross_profit = round(profit_per_unit * qty * margin, 2)
            buy_value = buy_price * qty * margin
            sell_value = ltp * qty * margin
            charges = calculate_intraday_charges(buy_value, sell_value)
            net_profit = gross_profit - charges
            regulatory_fees += charges

            trades.append({
                "buy_time": entry_time,
                "sell_time": timestamp,
                "buy_price": buy_price,
                "sell_price": ltp,
                "gross_profit": gross_profit,
                "charges": charges,
                "net_profit": net_profit
            })

            print(f"[SELL] Time: {timestamp}, Price: {ltp}, Profit: ₹{gross_profit}, Charges: ₹{charges}, Net: ₹{net_profit}")
            buy = False
            buy_price = 0
            entry_time = None
            peak_price = 0
            tsl = 0

# Summary
df_trades = pd.DataFrame(trades)

print("\n--- Backtest Summary ---")
if df_trades.empty:
    print("No trades were executed.")
else:
    total_gross = df_trades["gross_profit"].sum()
    total_net = df_trades["net_profit"].sum()

    print(df_trades)
    print(f"\nTotal Trades: {len(df_trades)}")
    print(f"Gross PnL: ₹{total_gross:.2f}")
    print(f"Regulatory Charges: ₹{round(regulatory_fees, 2)}")
    print(f"Net PnL After Charges: ₹{total_net:.2f}")

    p = n = 0
    for _, row in df_trades.iterrows():
        if row["net_profit"] > 0:
            p += 1
        else:
            n += 1

    print(f"Profitable trades: {p}")
    print(f"Loss making trades: {n}")
