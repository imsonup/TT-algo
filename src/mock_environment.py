import pandas as pd
import numpy as np
from datetime import datetime, time

def generate_mock_nifty_data(days=5, interval_minutes=1):
    """
    Generates a mock DataFrame of NIFTY OHLC data for a few days.
    """
    start_price = 17500
    total_minutes = days * 8 * 60  # 8 hours of trading per day
    rng = pd.date_range(start='2023-01-01 09:15:00', periods=total_minutes, freq=f'{interval_minutes}T')

    # Generate some random walks for price
    price_changes = np.random.randn(total_minutes) * 2.5
    close = start_price + price_changes.cumsum()

    high = close + np.random.uniform(0, 5, size=total_minutes)
    low = close - np.random.uniform(0, 5, size=total_minutes)
    open_ = close - price_changes

    df = pd.DataFrame({
        'Open': open_,
        'High': high,
        'Low': low,
        'Close': close
    }, index=rng)

    return df

def get_atm_strike(nifty_price):
    """
    Simulates getting the ATM strike for a given NIFTY price.
    NIFTY strikes are in multiples of 50.
    """
    return round(nifty_price / 50) * 50

def get_option_prices(nifty_price, atm_strike):
    """
    Simulates fetching option prices for the ATM strike.
    This is a very simplistic model.
    """
    # Simplistic model: option price is a fraction of the index price
    # In reality, this depends on volatility, time to expiry, etc.
    ce_price = max(0.1, (nifty_price - atm_strike) + 50) # Intrinsic value + some time value
    pe_price = max(0.1, (atm_strike - nifty_price) + 50) # Intrinsic value + some time value
    return {'ce_close': ce_price, 'pe_close': pe_price}

def execute_trade(signal, atm_strike):
    """
    Simulates executing a trade.
    """
    if signal == 'ENTRY':
        print(f"--- EXECUTING TRADE: SELL Straddle at ATM {atm_strike} ---")
        print(f"--- SOLD 1 lot NIFTY {atm_strike} CE ---")
        print(f"--- SOLD 1 lot NIFTY {atm_strike} PE ---")
        return {'ce_strike': atm_strike, 'pe_strike': atm_strike}
    elif signal == 'EXIT':
        print(f"--- EXECUTING TRADE: EXIT Straddle ---")
        # In a real system, we would need to know which strikes to exit.
        # For this simulation, we assume we are exiting the last entered position.
        print(f"--- BUY 1 lot NIFTY CE to close ---")
        print(f"--- BUY 1 lot NIFTY PE to close ---")
        return None
