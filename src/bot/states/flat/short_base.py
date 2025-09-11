from bot.states.flat.flat_position_state import FlatPositionState
from utils.logger import Logger
from typing import final
from bot.bot_settings import SETTINGS


class ShortBase(FlatPositionState):
    """
    Base state that defines the common workflow for opening a SHORT position.

    Responsibilities:
        - Update and save the position snapshot.
        - Place TP/SL orders through the exchange adapter.
        - Log entry details and state information.
        - Transition to ShortPositionState with TP/SL targets.
    """

    def _apply_short(self) -> None:
        """
        Open a SHORT position and transition to the ShortPositionState.

        Actions performed:
            - Blocks further SHORT entries until the position is closed.
            - Saves a position snapshot.
            - Places TP/SL via the exchange adapter (in non-test mode).
            - Logs entry details.
        """
        self._update_position_snapshot()
        price: float = self.parent.data_manager.position_snapshot.price

        if not self.is_virtual:
            self.is_virtual = not self._is_short_entry_condition_met()

        tp_price, sl_price = self.parent.binance_adapter.enter_short(
            price, state_block=self.is_virtual
        )

        if not self.is_virtual or SETTINGS.DEBUG_MODE:
            Logger.log_info(
                "Entered SHORT"
                + (
                    " | Confirmed: " + str(not self.is_virtual)
                    if SETTINGS.DEBUG_MODE
                    else ""
                )
                + " | Current: "
                + str(round(price, 2))
                + " | TP_PRICE: "
                + str(round(tp_price, 2))
                + " | SL_PRICE: "
                + str(round(sl_price, 2))
            )
            Logger.log_info(str(self.parent.data_manager.position_snapshot))

        from bot.states.active.short_position_state import ShortPositionState

        self.parent.state = ShortPositionState(
            parent=self.parent, previous_state=self, target_prices=[tp_price, sl_price]
        )

    def _is_short_entry_condition_met(self) -> bool:
        """
        Check whether SHORT entry conditions are satisfied.

        Returns:
            bool: True if SHORT conditions are met; otherwise False.
        """
        snapshot = self.parent.data_manager.market_snapshot
        return (
            snapshot.macd_12 < snapshot.macd_26
            and snapshot.macd_12 > 0
            and snapshot.rsi_6 < 50
            and snapshot.price > snapshot.ema_100
        )

    @final
    def apply(self) -> None:
        """
        Apply the trading logic for this position state.

        This method is final and cannot be overridden by subclasses.
        It delegates execution to `_apply_short()`, which handles
        the actual short entry workflow and state transition.
        """
        self._apply_short()
