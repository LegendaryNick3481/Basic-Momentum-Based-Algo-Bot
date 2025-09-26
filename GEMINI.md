# Gemini CLI Context: Algorithmic Trading Bot

This document provides context for the Gemini CLI about the project in the current directory.

## Project Overview

This is a Python-based algorithmic trading bot that uses the Fyers API for stock trading. The core strategy is based on price momentum for intraday trading. The bot monitors a stock's price over a short time window and executes a buy order if the price increases by a predefined percentage. Once a position is open, it dynamically calculates profit and sets a selling threshold to secure gains or cut losses.

The project includes both a live trading implementation (using both `threading` and `asyncio`) and a backtesting script to evaluate the strategy on historical data.

**Key Technologies:**
*   Python
*   Fyers API v3 (`fyers_apiv3`)
*   Pandas (for backtesting)
*   Asyncio and Threading for concurrency

## Building and Running

### 1. Authentication

Before running the bot, you need a valid access token from Fyers.

1.  Run the `login.py` script:
    ```bash
    python login.py
    ```
2.  This script will likely open a browser window for you to log in to your Fyers account and authorize the application.
3.  After successful authentication, the script should generate an `access_token.txt` file.

### 2. Running the Live Trading Bot

The main trading logic is implemented in `main_async.py`. To run the bot:

```bash
python main_async.py
```

**Note:** There is also a multi-threaded version in `main.py`, but `main_async.py` appears to be the more refined implementation.

### 3. Backtesting the Strategy

You can test the trading strategy on historical data using the `backtesting.py` script. The script uses data from a CSV file (e.g., `kalyankjil_1s_data.csv`).

```bash
python backtesting.py
```

## Development Conventions

*   **Configuration:** API credentials and other settings are stored in `credentials.py`.
*   **Trading Logic:** The core buy/sell logic is implemented within `main_async.py` and `main.py`. The `buyLogic.py` and `sellLogic.py` files appear to be older, modular drafts of this logic.
*   **Data:** Historical data for backtesting is stored in the `csvfiles/` directory.
*   **Concurrency:** The project explores both `threading` (`main.py`) and `asyncio` (`main_async.py`) for handling real-time data and concurrent operations. The `asyncio` approach seems to be the focus of current development.
