from datetime import time

class Strategy:
    """
    Encapsulates the core logic of the Supertrend Straddle strategy.
    """
    def __init__(self, universal_exit_time=time(14, 55)):
        self.position_open = False
        self.universal_exit_time = universal_exit_time

    def check_conditions(self, current_time, combined_atm_straddle_close, previous_supertrend, combined_traded_straddle_close=None):
        """
        Checks the entry and exit conditions for the strategy.

        Args:
            current_time (datetime.time): The current time of the bar.
            combined_atm_straddle_close (float): The combined close price of the ATM straddle.
            previous_supertrend (float): The Supertrend value of the previous bar.
            combined_traded_straddle_close (float, optional): The combined close price of the instruments that were traded.
                                                              Defaults to None. This is only needed for the exit condition.

        Returns:
            str: 'ENTRY', 'EXIT', or None.
        """
        # Universal Exit Condition
        if self.position_open and current_time >= self.universal_exit_time:
            self.position_open = False
            return 'EXIT'

        # Entry Condition
        if not self.position_open:
            if combined_atm_straddle_close < previous_supertrend:
                self.position_open = True
                return 'ENTRY'

        # Exit Condition
        if self.position_open:
            if combined_traded_straddle_close is None:
                # This should not happen if a position is open, but as a safeguard:
                return None
            if combined_traded_straddle_close > previous_supertrend:
                self.position_open = False
                return 'EXIT'

        return None
