#   W A T C H   T H E   S U N   R I S E   O N   A   G R A T E F U L   U N I V E R S E
import asyncio
from fyers_apiv3.FyersWebsocket import data_ws
from fyers_apiv3 import fyersModel
from collections import deque
import credentials as crs
import json
import time
import threading
#import login

lock = threading.Lock()  # Lock for thread-safe access

def onerror(message):
    print("Error:", message)

def onclose(message):
    print("Connection closed:", message)

def onopen():
    global ticker
    data_type = "SymbolUpdate"
    symbols = [ticker]
    fyers.subscribe(symbols=symbols, data_type=data_type)
    fyers.keep_running()

def onmessage(message):
    try:
        print(message)
        global price_buffer, _message
        with lock:
            _message = message
            ltp = message.get("ltp")
            if ltp:
                price_buffer.append(ltp)
    except Exception as e:
        print(f"Message processing failed: {e}")
        print("Offending message:", message)

# def onmessage(message):
#     try:
#         global price_buffer, _message
#         with lock:
#             _message = message.copy()
#             price_buffer.append(message["ltp"])
#         #time.sleep(1)
#     except:
#         pass

def buyLogic():
    print("Buy thread has started")
    global price_buffer, ofyers, buy, buy_price, _message

    while True:
        with lock:
            if len(price_buffer) == t and not buy:
                price_start = price_buffer[0]
                price_end = price_buffer[-1]
                percentage_change = round(((price_end - price_start) / price_start) * 100, 2)

                if percentage_change >= 0.30:
                    response = ofyers.place_order(data=data)
                    buy_price = _message["ltp"]
                    buy = True
                    print("Order placed at price:", buy_price)

def calcProfit():
    global profit, _message, buy_price
    with lock:
        if buy:
            current_price = _message["ltp"]
            profit = current_price - buy_price

def setThreshold():
    print("Threshold thread has started")
    global threshold

    while True:
        with lock:
            if len(price_buffer) == t and buy:
                calcProfit()
                if profit < 0.25:
                    threshold = 0
                elif profit < 0.50:
                    threshold = 0.40
                elif profit < 0.75:
                    threshold = 0.60
                else:
                    threshold = 0.70
                print("Set threshold:", threshold)

def sellLogic():
    print("Sell thread has started")
    global ofyers, _message, buy, buy_price

    while True:
        with lock:
            if len(price_buffer) == t and buy:
                calcProfit()
                if profit <= threshold:
                    data = {} #{"id": ticker}
                    print(": Sell attempted :")
                    response = ofyers.exit_positions(data=data) #In case id is not passed , all open positions will be squared off ie data = {}
                    print(response)
                    buy = False
                    buy_price = 0
                    print("Exited position at price:", _message["ltp"])

t = 300
threshold = 0
profit = 0
buy_price = 0
buy = False
_message = {}
price_buffer = deque(maxlen=t)

client_id = crs.client_id
ticker = "NSE:KALYANKJIL-EQ"

with open('access_token.txt') as file:
    access_token = file.read()

side, type = (1, 2)

ofyers = fyersModel.FyersModel(client_id=client_id, token=access_token, is_async=False, log_path="")
data = {
    "symbol": ticker, "qty": 1, "type": type, "side": side, "productType": "INTRADAY",
    "limitPrice": 0, "stopPrice": 0, "validity": "DAY",
    "stopLoss": 0, "takeProfit": 0, "offlineOrder": False, "disclosedQty": 0
}

fyers = data_ws.FyersDataSocket(
    access_token=f"{client_id}:{access_token}", log_path="",
    litemode=False, write_to_file=False, reconnect=True,
    on_connect=onopen, on_close=onclose, on_error=onerror, on_message=onmessage
)

# Starting the threads after the WebSocket connection
buy_thread = threading.Thread(target=buyLogic)
threshold_thread = threading.Thread(target=setThreshold)
sell_thread = threading.Thread(target=sellLogic)

buy_thread.start()
threshold_thread.start()
sell_thread.start()


fyers.connect()






#fyers = fyersModel.FyersModel(client_id=client_id, token=access_token,is_async=False, log_path="")
#fyers = fyersModel.FyersModel(client_id=client_id, token=access_token,is_async=False, log_path="")



# There seems to be a fatal flow in the code which may be due to threading . . . .
