<div align="center">
  <img src="assets/terabot.png" alt="TeraBot Project Cover">
</div>

[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![Coverage 98.12%](https://img.shields.io/badge/coverage-98.12%25-brightgreen.svg)](#)
[![CI](https://github.com/yy-trading-bots/tera-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/yy-trading-bots/tera-bot/actions/workflows/ci.yml)
[![license](https://img.shields.io/github/license/yy-trading-bots/tera-bot)](https://github.com/yy-trading-bots/tera-bot/blob/master/LICENSE)

# TeraBot

> An automated cryptocurrency trading bot for Binance that uses a finite state machine (FSM) model with technical analysis confirmation to evaluate past trades and decide on new entries.

---

## 📖 Description

TeraBot is a cryptocurrency trading bot for Binance that combines a **finite state machine (FSM)** with **technical analysis confirmation** to control when positions are opened or skipped.

- The **FSM layer** tracks the results of past trades (TP or SL) and changes state in a deterministic way. This lets the bot predict the likely outcome of the next trade without depending only on indicators.
- The **technical analysis layer** checks entries with indicators such as **EMA, MACD, and RSI**. If these checks fail, the trade is marked as **virtual** and no real order is placed.

The project serves as a concise reference implementation for developers building their own trading bots.

---

## 🎯 Strategy

TeraBot uses a **two-step process** to decide when to enter a position:

### 1. **State condition**

TeraBot models trading as a **finite state machine (FSM)** implemented with the **State design pattern**.

- The decision to open a position depends on the current state.
- The **current state** is determined by the outcome of the previous trade (TP or SL).
- When a position is active, the bot continuously monitors the market price against the configured stop-loss (SL) and take-profit (TP) levels. Once either level is reached, the position is closed and the state is updated.
- This mechanism creates a structured decision flow, enabling the bot to anticipate the next move without relying solely on traditional technical indicators.

#### State hierarchy

- **`PositionState` (root)** — Abstract interface for all states. Defines the entry method called on each loop iteration.
- **`FlatPositionState`** — Decides if a new position should be opened. This can be a real order (confirmed) or a virtual one (pending).
- **`ActivePositionState`** — Manages open positions. It checks the price against stop-loss (SL) and take-profit (TP) levels, closes the trade, and updates the state when a condition is met.

<div align="center">
  <img src="assets/state-hierarchy-diagram.png" alt="State Hierarchy Diagram" width="600"/>
</div>

#### State transitions

- **Virtual Positions (Pending)** — In `ShortPendingState` or `LongPendingState`, no real orders are placed. The bot simulates as if a position was open, then transitions to the matching `ActivePositionState`.
- **Confirmed Positions** — `ShortConfirmedState` or `LongConfirmedState` place real market orders.
- **Outcome Feedback** — When TP or SL is hit, the bot closes the position and moves to the next state.

<div align="center">
  <img src="assets/state-transition-diagram.png" alt="State Transition Diagram"/>
</div>

### 2. **Technical analysis confirmation**

The bot relies on the following set of indicators

- **Trend filter (EMA)** – Evaluates the price relative to the 100-period Exponential Moving Average (`EMA_100`) to determine whether the market bias is bullish or bearish.
- **Momentum (MACD)** – Uses the relationship between the MACD line and the signal line to assess both the direction and strength of the trend.
- **Momentum (RSI)** – Applies a short-period RSI threshold around the 50 level to confirm the momentum direction and filter out false signals.

When the position state is not pending (virtual), technical checks are applied.

**Long entry confirmation conditions (pseudocode):**

```py
long_condition = price < EMA_100 and MACD_12 > MACD_26 and MACD_12 < 0 and RSI_6 > 50
```

**Short entry confirmation conditions (pseudocode):**

```py
short_condition = price > EMA_100 and MACD_12 < MACD_26 and MACD_12 > 0 and RSI_6 < 50
```

A position is opened only when the confirmation conditions for the corresponding position type are satisfied. Otherwise, the trade is switched to virtual mode, meaning no real orders are placed.

---

## ⚙️ Configuration

First, rename `settings.example.toml` to **`settings.toml`** and edit the fields to match your preferences.

| Key              | Section      |    Type |     Default | Description                                                                                   | Example              |
| ---------------- | ------------ | ------: | ----------: | --------------------------------------------------------------------------------------------- | -------------------- |
| `PUBLIC_KEY`     | `[API]`      |  string |        `""` | Your Binance API key. Grant only the permissions you actually need. **Do not commit to VCS.** | `"AKIA..."`          |
| `SECRET_KEY`     | `[API]`      |  string |        `""` | Your Binance API secret. Keep it secret and out of the repo.                                  | `"wJalrXUtnFEMI..."` |
| `SYMBOL`         | `[POSITION]` |  string | `"ETHUSDT"` | Trading symbol (e.g., USDT-M futures or spot pair).                                           | `"BTCUSDT"`          |
| `COIN_PRECISION` | `[POSITION]` | integer |         `2` | Quantity precision for orders. Must align with the exchange **lot size** rules.               | `3`                  |
| `TP_RATIO`       | `[POSITION]` |   float |    `0.0050` | Take-profit distance **relative to entry**. `0.0050` = **0.5%**.                              | `0.0100`             |
| `SL_RATIO`       | `[POSITION]` |   float |    `0.0050` | Stop-loss distance **relative to entry**. `0.0050` = **0.5%**.                                | `0.0075`             |
| `LEVERAGE`       | `[POSITION]` | integer |         `1` | Leverage to apply (for futures). Use responsibly.                                             | `5`                  |
| `TEST_MODE`      | `[RUNTIME]`  |    bool |      `true` | Paper/Test mode. When `true`, no live orders are sent (or a testnet is used).                 | `false`              |
| `DEBUG_MODE`     | `[RUNTIME]`  |    bool |     `false` | Verbose logging and extra assertions.                                                         | `true`               |
| `INTERVAL`       | `[RUNTIME]`  |  string |     `"15m"` | Indicator/candle interval (e.g., `1m`, `5m`, `15m`, `1h`, ...).                               | `"1h"`               |
| `SLEEP_DURATION` | `[RUNTIME]`  |   float |      `30.0` | Delay (seconds) between loops to respect API limits.                                          | `10.0`               |

**Where to get API keys:** Binance → **API Management**: [https://www.binance.com/en/my/settings/api-management](https://www.binance.com/en/my/settings/api-management)

> Tips
>
> - Keep `COIN_PRECISION` in sync with `exchangeInfo` (lot/tick size) to avoid rejected orders.

---

## ▶️ How to Run

> Ensure `settings.toml` is properly configured **before** running.

There are three ways to run the bot, and you may choose whichever best suits your needs.

### 1) Release

Download the latest release and run the executable.

### 2) Docker

```bash
# Build the image
docker build -t terabot .

# Run (Linux/macOS)
docker run --rm \
  -v "$(pwd)/src:/app/src" \
  terabot

# Run (Windows CMD)
docker run --rm \
  -v "%cd%\src:/app/src"
  terabot
```

> The volumes mount your local `src/` for output log files.

### 3) Python (virtualenv)

```bash
# Create a virtual environment
python -m venv .venv

# Activate
# Linux/macOS
source ./.venv/bin/activate
# Windows CMD
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run
python src/main.py   # direct module/script
```

---

## ⚠️ Warnings

> **Disclaimer:** Trading cryptocurrencies — especially with **leverage** — involves **significant risk**. This bot is **not financial advice** and is provided for educational/experimental purposes only. Review the code and the strategy thoroughly, start small, and only trade with funds you can afford to lose. **All P\&L is your responsibility.**
>
> Protect your API keys, never commit secrets, and be aware of operational risks such as rate limits, network issues, exchange maintenance, and **slippage**, all of which can materially affect performance.

.
