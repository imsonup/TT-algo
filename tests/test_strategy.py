import unittest
from datetime import time
from src.strategy import Strategy

class TestStrategy(unittest.TestCase):

    def setUp(self):
        self.strategy = Strategy()

    def test_initial_state(self):
        self.assertFalse(self.strategy.position_open)

    def test_entry_signal_when_price_below_supertrend(self):
        signal = self.strategy.check_conditions(
            current_time=time(10, 0),
            combined_atm_straddle_close=100,
            previous_supertrend=110,
            combined_traded_straddle_close=None
        )
        self.assertEqual(signal, 'ENTRY')
        self.assertTrue(self.strategy.position_open)

    def test_no_entry_signal_when_price_above_supertrend(self):
        signal = self.strategy.check_conditions(
            current_time=time(10, 0),
            combined_atm_straddle_close=120,
            previous_supertrend=110,
            combined_traded_straddle_close=None
        )
        self.assertIsNone(signal)
        self.assertFalse(self.strategy.position_open)

    def test_no_entry_signal_when_position_open(self):
        self.strategy.position_open = True
        signal = self.strategy.check_conditions(
            current_time=time(10, 0),
            combined_atm_straddle_close=100,
            previous_supertrend=110,
            combined_traded_straddle_close=None
        )
        self.assertIsNone(signal)
        self.assertTrue(self.strategy.position_open)

    def test_exit_signal_when_price_above_supertrend(self):
        self.strategy.position_open = True
        signal = self.strategy.check_conditions(
            current_time=time(11, 0),
            combined_atm_straddle_close=150, # Not used for exit logic
            previous_supertrend=110,
            combined_traded_straddle_close=120
        )
        self.assertEqual(signal, 'EXIT')
        self.assertFalse(self.strategy.position_open)

    def test_no_exit_signal_when_price_below_supertrend(self):
        self.strategy.position_open = True
        signal = self.strategy.check_conditions(
            current_time=time(11, 0),
            combined_atm_straddle_close=150,
            previous_supertrend=130,
            combined_traded_straddle_close=120
        )
        self.assertIsNone(signal)
        self.assertTrue(self.strategy.position_open)

    def test_universal_exit_signal_at_time(self):
        self.strategy.position_open = True
        signal = self.strategy.check_conditions(
            current_time=time(14, 55),
            combined_atm_straddle_close=100,
            previous_supertrend=110,
            combined_traded_straddle_close=120
        )
        self.assertEqual(signal, 'EXIT')
        self.assertFalse(self.strategy.position_open)

    def test_no_universal_exit_before_time(self):
        self.strategy.position_open = True
        signal = self.strategy.check_conditions(
            current_time=time(14, 54),
            combined_atm_straddle_close=100,
            previous_supertrend=130, # ensure price exit is not triggered
            combined_traded_straddle_close=120
        )
        self.assertIsNone(signal)
        self.assertTrue(self.strategy.position_open)

if __name__ == '__main__':
    unittest.main()
