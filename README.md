# Basic Momentum-Based Algo-Bot

This project is a Python-based algorithmic trading bot that implements a simple momentum strategy for intraday trading using the Fyers API.

## Overview

The core logic of the bot is to monitor the price of a stock in real-time and trigger trades based on its momentum. It's designed to be a basic framework that can be expanded upon.

## Features

-   **Momentum Strategy:** Automatically executes a BUY order if the stock price increases by a configurable percentage over a short time window.
-   **Dynamic Profit-Taking:** Once a position is open, the bot uses a dynamic threshold to secure profits. The selling threshold is adjusted based on the current profit level.
-   **Stop-Loss:** Includes a basic stop-loss mechanism to automatically sell if the position's profit drops below a negative threshold.
-   **Backtesting:** A `backtesting.py` script is included to test the trading strategy on historical 1-second data.
-   **Fyers API v3 Integration:** Connects to the Fyers API for live price data and order execution.

## Project Structure

The project is organized into two main directories:

-   `src/`: Contains all the Python source code, including the main trading logic, backtesting script, and credentials.
-   `data/`: Intended for all data files, including historical `.csv` data, logs, and user credentials like `access_token.txt`.

## Getting Started

### Prerequisites

-   Python 3.7+
-   Pip

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/LegendaryNick3481/Basic-Momentum-Based-Algo-Bot.git
    cd Basic-Momentum-Based-Algo-Bot
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv .venv
    .venv\Scripts\activate
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **API Credentials:**
    -   First, you need to get your API credentials from Fyers.
    -   Run the `login.py` script: `python src/login.py`.
    -   This will open a browser window for you to log in. After successful authentication, it will generate an `access_token.txt` file.
    -   **Important:** The script is currently configured to place this file in the `data/` directory. You may need to adjust the code in `login.py` to save the file to the correct `data/` path.

2.  **Run the Live Trading Bot:**
    -   Make sure your `access_token.txt` is in the `data/` folder.
    -   Execute the main script:
        ```bash
        python src/main_async.py
        ```

3.  **Run the Backtesting Script:**
    -   To test the strategy on historical data, run the backtesting script:
        ```bash
        python src/backtesting.py
        ```

## Disclaimer

This project is for educational and experimental purposes only. Trading financial instruments involves substantial risk. Do not use this bot for live trading with real money unless you fully understand the code and the risks involved. The author is not responsible for any financial losses.
