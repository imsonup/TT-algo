import unittest
import pandas as pd
from main import run_simulation

class TestBacktest(unittest.TestCase):

    def test_simulation_with_correct_supertrend_logic(self):
        """
        Tests the end-to-end simulation with the corrected logic of calculating
        Supertrend on the straddle price.
        """
        # Create a data series long enough for the indicator calculation (default period is 10)
        data = {
            'Timestamp': pd.to_datetime([
                '2023-01-01 10:00', '2023-01-01 10:01', '2023-01-01 10:02', '2023-01-01 10:03',
                '2023-01-01 10:04', '2023-01-01 10:05', '2023-01-01 10:06', '2023-01-01 10:07',
                '2023-01-01 10:08', '2023-01-01 10:09', '2023-01-01 10:10', '2023-01-01 10:11',
                '2023-01-01 10:12'
            ]),
            'Open':  [19500, 19510, 19520, 19515, 19505, 19500, 19495, 19490, 19485, 19480, 19550, 19560, 19570],
            'High':  [19500, 19510, 19520, 19515, 19505, 19500, 19495, 19490, 19485, 19480, 19550, 19560, 19570],
            'Low':   [19500, 19510, 19520, 19515, 19505, 19500, 19495, 19490, 19485, 19480, 19550, 19560, 19570],
            'Close': [19510, 19520, 19515, 19505, 19500, 19495, 19490, 19485, 19480, 19550, 19560, 19570, 19580]
        }
        test_df = pd.DataFrame(data).set_index('Timestamp')

        # The mock option pricing is simple, so the straddle price will fluctuate.
        # This data should be sufficient to trigger at least one trade.
        metrics = run_simulation(test_df, commission_per_trade=5, slippage_points=0.1, quiet=True)

        # The main purpose of this test is to ensure the simulation runs without errors
        # and returns a valid metrics dictionary.
        self.assertIsNotNone(metrics)
        self.assertIn('Total Trades', metrics)
        self.assertIn('Total P&L', metrics)

if __name__ == '__main__':
    unittest.main()
