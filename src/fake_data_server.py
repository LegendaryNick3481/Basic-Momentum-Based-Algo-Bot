import asyncio
import websockets
import pandas as pd
import json

# Load CSV
df = pd.read_csv("kalyankjil_1s_data.csv")
ltps = df['ltp'].tolist()
timestamps = df['timestamp'].tolist()

# WebSocket handler
async def stream_data(websocket, path):
    print("Client connected.")
    for i in range(len(ltps)):
        tick = {
            "ltp": ltps[i],
            "timestamp": timestamps[i]
        }
        await websocket.send(json.dumps(tick))
        await asyncio.sleep(1)
    print("Stream ended.")

# Start server inside an async function
async def main():
    print("Starting WebSocket server on ws://localhost:8765")
    async with websockets.serve(stream_data, "localhost", 8765):
        print("WebSocket server running.")
        await asyncio.Future()  # Keep the server alive


# Launch
if __name__ == "__main__":
    asyncio.run(main())
