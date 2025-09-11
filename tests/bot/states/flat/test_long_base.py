import types
import pytest
from typing import cast
from bot.states.flat.long_base import LongBase
import bot.states.flat.long_base as lb_module
from bot.states.active.long_position_state import LongPositionState


class Snapshot:
    def __init__(
        self,
        price: float,
        macd_12: float | None = None,
        macd_26: float | None = None,
        rsi_6: float | None = None,
        ema_100: float | None = None,
    ) -> None:
        self.price = price
        # LONG entry condition defaults:
        # macd_12 > macd_26, macd_12 < 0, rsi_6 > 50, price < ema_100
        self.macd_12 = (-1.0) if macd_12 is None else macd_12
        self.macd_26 = (-2.0) if macd_26 is None else macd_26
        self.rsi_6 = 60.0 if rsi_6 is None else rsi_6
        self.ema_100 = (price + 1.0) if ema_100 is None else ema_100

    def clone(self) -> "Snapshot":
        return Snapshot(
            price=self.price,
            macd_12=self.macd_12,
            macd_26=self.macd_26,
            rsi_6=self.rsi_6,
            ema_100=self.ema_100,
        )

    def __repr__(self) -> str:
        return (
            f"Snapshot(price={self.price}, macd_12={self.macd_12}, "
            f"macd_26={self.macd_26}, rsi_6={self.rsi_6}, ema_100={self.ema_100})"
        )


class DataManager:
    def __init__(self, snapshot: Snapshot) -> None:
        self.market_snapshot = snapshot
        self.position_snapshot: Snapshot | None = None


class Parent:
    def __init__(self, price: float) -> None:
        self.data_manager = DataManager(Snapshot(price))
        self.binance_adapter = types.SimpleNamespace()


class ConcreteLongBase(LongBase):
    def _set_tp_state(self):
        return cast(LongBase, self)

    def _set_sl_state(self):
        return cast(LongBase, self)


def make_instance(price: float, tp_return: float, sl_return: float) -> ConcreteLongBase:
    parent = Parent(price=price)

    def enter_long(p: float, state_block: bool):
        return tp_return, sl_return

    parent.binance_adapter.enter_long = enter_long
    return ConcreteLongBase(parent=parent)


def _extract_tp_sl(state):
    if hasattr(state, "target_prices"):
        tp, sl = getattr(state, "target_prices")
        return tp, sl
    tp = getattr(state, "tp_price", None)
    sl = getattr(state, "sl_price", None)
    return tp, sl


def test_apply_not_virtual_logs_and_sets_state(monkeypatch):
    inst = make_instance(price=123.45, tp_return=130.0, sl_return=110.0)
    inst.is_virtual = False
    logs = []
    monkeypatch.setattr(lb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(lb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=False))

    inst.apply()

    assert isinstance(inst.parent.state, LongPositionState)
    state = inst.parent.state
    tp, sl = _extract_tp_sl(state)
    assert tp == 130.0
    assert sl == 110.0
    assert state.previous_state is inst
    assert len(logs) == 2
    assert "Entered LONG" in logs[0]
    assert "Confirmed:" not in logs[0]
    assert "TP_PRICE: 130.0" in logs[0]
    assert "SL_PRICE: 110.0" in logs[0]


def test_apply_pending_no_debug_no_logs(monkeypatch):
    inst = make_instance(price=200.0, tp_return=210.0, sl_return=190.0)
    inst.is_virtual = True
    logs = []
    monkeypatch.setattr(lb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(lb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=False))

    inst.apply()

    assert isinstance(inst.parent.state, LongPositionState)
    assert logs == []


def test_apply_pending_with_debug_logs_include_confirmed(monkeypatch):
    inst = make_instance(price=300.0, tp_return=305.0, sl_return=295.0)
    inst.is_virtual = True
    logs = []
    monkeypatch.setattr(lb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(lb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=True))

    inst.apply()

    assert isinstance(inst.parent.state, LongPositionState)
    assert len(logs) == 2
    assert "Entered LONG" in logs[0]
    assert "Confirmed: False" in logs[0]
    assert "TP_PRICE: 305.0" in logs[0]
    assert "SL_PRICE: 295.0" in logs[0]
