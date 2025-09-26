import asyncio
import threading
import time
from collections import deque
from fyers_apiv3.FyersWebsocket import data_ws
from fyers_apiv3 import fyersModel
import credentials as crs
import login
forceSell = False
t = 60
threshold = 0
profit = 0
buy_price = 0
buy = False
_message = {}
price_buffer = deque(maxlen=t)

client_id = crs.client_id
ticker = "NSE:KALYANKJIL-EQ"

with open('access_token.txt') as file:
    access_token = file.read().strip()

side, order_type = (1, 2)

ofyers = fyersModel.FyersModel(client_id=client_id, token=access_token, is_async=True, log_path="")
data = {
    "symbol": ticker, "qty": 10, "type": order_type, "side": side, "productType": "INTRADAY",
    "limitPrice": 0, "stopPrice": 0, "validity": "DAY",
    "stopLoss": 0, "takeProfit": 0, "offlineOrder": False, "disclosedQty": 0
}

async def calc_profit():
    global profit, _message, buy_price
    if buy:
        current_price = _message.get("ltp")
        if current_price:
            profit = current_price - buy_price

async def set_threshold():
    global threshold
    print("Threshold logic started")
    while True:
        await asyncio.sleep(0.1)
        if len(price_buffer) == t and buy:
            await calc_profit()
            ''' 
            if profit < 0.25:
                threshold = -0.35
            elif profit < 0.5:
                threshold = 0.35
            elif profit < 0.75:
                threshold = 0.65
            else:
                threshold = 10
            '''
            ''' 
            if profit < 0.25:
                threshold = -0.35
            elif profit >=0.25 and profit < 0.50:
                threshold = 0.40
            elif profit >=0.5 and profit < 0.75:
                threshold = 0.60
            else:
                threshold = 0.8
            print("Set threshold:", threshold)
            '''
            if profit < -0.30:
                forceSell = True
                threshold = 1#dummyValue
            elif profit >=-0.30 and profit < 0.25:
                pass
                threshold = 1 #dummyValue
            elif profit >=0.25 and profit < 0.50:
                threshold = 0.40
            elif profit >=0.5 and profit < 0.75:
                threshold = 0.60
            else:
                threshold = 0.8
            print("Set threshold:", threshold)


async def buy_logic():
    global buy, buy_price
    print("Buy logic started")
    while True:
        await asyncio.sleep(0.1)
        if len(price_buffer) == t and not buy:
            price_start = price_buffer[0]
            price_end = price_buffer[-1]
            percentage_change = round(((price_end - price_start) / price_start) * 100, 2)
            #print("Price change:", percentage_change, "%")
            if percentage_change >= 0.30:
                response = await ofyers.place_order(data=data)
                buy_price = _message.get("ltp")
                buy = True
                print("Order placed at price:", buy_price)


async def sell_logic():
    global forceSell
    global buy, buy_price
    print("Sell logic started")
    while True:
        await asyncio.sleep(0.1)
        if len(price_buffer) == t and buy:
            await calc_profit()
            if profit >= threshold or forceSell == True:
                forceSell = False
                print(": Sell attempted :")
                response = await ofyers.exit_positions(data={})
                if response.get("code") == 200:
                    print("Exited position at price:", _message.get("ltp"))
                else:
                    print("Sell order failed:", response)
                buy = False
                buy_price = 0

def onerror(message):
    print("Error:", message)

def onclose(message):
    print("Connection closed:", message)

def onopen():
    print("WebSocket connected")
    fyers.subscribe(symbols=[ticker], data_type="SymbolUpdate")
    fyers.keep_running()

last_update_time = 0

def onmessage(message):
    global price_buffer, _message, last_update_time
    try:
        current_time = time.time()
        if current_time - last_update_time >= 5:
            _message = message
            ltp = message.get("ltp")
            if ltp:
                price_buffer.append(ltp)
            last_update_time = current_time
    except Exception as e:
        print("Message processing failed:", e)
        print("Offending message:", message)


fyers = data_ws.FyersDataSocket(
    access_token=f"{client_id}:{access_token}",
    log_path="",
    litemode=False,
    write_to_file=False,
    reconnect=True,
    on_connect=onopen,
    on_close=onclose,
    on_error=onerror,
    on_message=onmessage
)

def start_websocket():
    fyers.connect()

async def main():
    threading.Thread(target=start_websocket).start()
    await asyncio.gather(
        buy_logic(),
        set_threshold(),
        sell_logic()
    )

if __name__ == "__main__":
    asyncio.run(main())
