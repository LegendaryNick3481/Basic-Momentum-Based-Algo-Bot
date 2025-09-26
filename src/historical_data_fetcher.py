from fyers_apiv3 import fyersModel
import credentials as crs
import pandas as pd
from datetime import datetime, timedelta
client_id = crs.client_id
access_token = ""
with open('access_token.txt') as file:
    access_token = file.read().strip()


# Initialize the FyersModel instance with your client_id, access_token, and enable async mode
fyers = fyersModel.FyersModel(client_id=client_id, is_async=False, token=access_token, log_path="")

filename = "irfc_1s_data.csv"
date = "2025-03-03"
data = {
    "symbol": "NSE:BANKBARODA-EQ",
    "resolution": "5S",
    "date_format": "1",
    "range_from": date,
    "range_to": date,
    "cont_flag": "1"
}

sdata = fyers.history(data=data)
for i in range(len(sdata["candles"])):
    sdata["candles"][i][0] = datetime.fromtimestamp(sdata["candles"][i][0])
df = pd.DataFrame(sdata["candles"])
df.columns = ["timestamp", "ltp", "", "", "", "volume"]  # Use only timestamp and ltp
df = df[["timestamp", "ltp","volume"]]  # Drop empty columns
df.to_csv(filename, index=False)

