import pandas as pd
import pandas_ta as ta

def calculate_supertrend(df, period=10, multiplier=3):
    """
    Calculates the Supertrend indicator using the pandas-ta library.

    Args:
        df (pd.DataFrame): DataFrame with 'High', 'Low', 'Close' columns.
        period (int): The ATR period.
        multiplier (float): The ATR multiplier.

    Returns:
        pd.DataFrame: A new DataFrame with the Supertrend column.
    """
    if not all(col in df.columns for col in ['High', 'Low', 'Close']):
        raise ValueError("DataFrame must contain 'High', 'Low', and 'Close' columns.")

    # Calculate Supertrend using pandas_ta
    supertrend_df = df.ta.supertrend(length=period, multiplier=multiplier)

    # Find the supertrend column name dynamically
    supertrend_col = next((col for col in supertrend_df.columns if col.startswith('SUPERT_')), None)

    if supertrend_col is None:
        raise ValueError("Could not find Supertrend column in the output of pandas-ta.")

    # Copy the supertrend column to our original DataFrame
    df['Supertrend'] = supertrend_df[supertrend_col]

    # pandas-ta might return NaN for the initial periods. We can fill them
    # for consistency with the previous implementation's non-NaN output.
    df['Supertrend'] = df['Supertrend'].fillna(0)

    return df
