import pandas as pd
import numpy as np
from src.strategy import Strategy
from src.indicators import calculate_supertrend
from src.mock_environment import get_atm_strike, get_option_prices, execute_trade

def calculate_performance_metrics(trades):
    """Calculates performance metrics from a list of trade P&Ls."""
    if not trades:
        return {
            "Total Trades": 0, "Total P&L": 0, "Win Rate": 0, "Winning Trades": 0,
            "Losing Trades": 0, "Average Win": 0, "Average Loss": 0,
        }
    total_trades = len(trades)
    winning_trades = [t for t in trades if t > 0]
    losing_trades = [t for t in trades if t <= 0]
    win_rate = (len(winning_trades) / total_trades) * 100 if total_trades > 0 else 0
    return {
        "Total Trades": total_trades, "Total P&L": sum(trades), "Win Rate": win_rate,
        "Winning Trades": len(winning_trades), "Losing Trades": len(losing_trades),
        "Average Win": np.mean(winning_trades) if winning_trades else 0,
        "Average Loss": np.mean(losing_trades) if losing_trades else 0,
    }

def run_simulation(data, commission_per_trade=10, slippage_points=0.5, quiet=False):
    """
    Runs the backtesting simulation. The Supertrend is calculated on the ATM straddle price series.
    """
    # --- Step 1: Pre-calculate the ATM straddle price series ---
    straddle_prices = []
    for _, row in data.iterrows():
        atm_strike = get_atm_strike(row['Close'])
        option_prices = get_option_prices(row['Close'], atm_strike)
        straddle_prices.append(option_prices['ce_close'] + option_prices['pe_close'])

    # Create a new DataFrame for the straddle prices
    straddle_df = pd.DataFrame(straddle_prices, index=data.index, columns=['Close'])
    # The straddle can't have OHL prices, so we use its close for all
    straddle_df['High'] = straddle_df['Close']
    straddle_df['Low'] = straddle_df['Close']
    straddle_df['Open'] = straddle_df['Close']

    # --- Step 2: Calculate Supertrend on the straddle price series ---
    straddle_df_with_supertrend = calculate_supertrend(straddle_df.copy())
    data['Straddle_Supertrend'] = straddle_df_with_supertrend['Supertrend']
    data['Straddle_Price'] = straddle_df['Close']

    # --- Step 3: Run the simulation ---
    strategy = Strategy()
    trades = []
    entry_price = 0

    for i in range(1, len(data)):
        current_bar = data.iloc[i]
        previous_bar = data.iloc[i-1]

        signal = strategy.check_conditions(
            current_time=current_bar.name.time(),
            combined_atm_straddle_close=current_bar['Straddle_Price'],
            previous_supertrend=previous_bar['Straddle_Supertrend'],
            combined_traded_straddle_close=current_bar['Straddle_Price'] # Approximation for this backtest
        )

        if signal:
            if not quiet:
                atm_strike = get_atm_strike(current_bar['Close'])
                execute_trade(signal, atm_strike)
            if signal == 'ENTRY':
                entry_price = current_bar['Straddle_Price'] - slippage_points
            elif signal == 'EXIT' and entry_price > 0:
                exit_price = current_bar['Straddle_Price'] + slippage_points
                trade_pnl = entry_price - exit_price - (2 * commission_per_trade)
                trades.append(trade_pnl)
                entry_price = 0

    return calculate_performance_metrics(trades)

if __name__ == "__main__":
    try:
        data = pd.read_csv(
            'historical_data.csv',
            parse_dates=['Timestamp'],
            index_col='Timestamp'
        )
        print("--- Starting Simulation ---")
        metrics = run_simulation(data)
        print("\n--- Simulation Finished ---")

        print("\n--- Performance Metrics ---")
        for key, value in metrics.items():
            if isinstance(value, float):
                print(f"{key}: {value:.2f}")
            else:
                print(f"{key}: {value}")

    except FileNotFoundError:
        print("Error: historical_data.csv not found. Please create it first.")
