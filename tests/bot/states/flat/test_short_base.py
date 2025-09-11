import types
import pytest
from typing import cast
from bot.states.flat.short_base import ShortBase
import bot.states.flat.short_base as sb_module
from bot.states.active.short_position_state import ShortPositionState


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
        self.macd_12 = 1.0 if macd_12 is None else macd_12
        self.macd_26 = 2.0 if macd_26 is None else macd_26
        self.rsi_6 = 30.0 if rsi_6 is None else rsi_6
        self.ema_100 = (price - 1.0) if ema_100 is None else ema_100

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


class ConcreteShortBase(ShortBase):
    def _set_tp_state(self):
        return cast(ShortBase, self)

    def _set_sl_state(self):
        return cast(ShortBase, self)


def make_instance(
    price: float, tp_return: float, sl_return: float
) -> ConcreteShortBase:
    parent = Parent(price=price)

    def enter_short(p: float, state_block: bool):
        return tp_return, sl_return

    parent.binance_adapter.enter_short = enter_short
    return ConcreteShortBase(parent=parent)


def _extract_tp_sl(state):
    if hasattr(state, "target_prices"):
        tp, sl = getattr(state, "target_prices")
        return tp, sl
    tp = getattr(state, "tp_price", None)
    sl = getattr(state, "sl_price", None)
    return tp, sl


def test_apply_not_pending_logs_and_sets_state(monkeypatch):
    inst = make_instance(price=321.0, tp_return=310.0, sl_return=335.0)
    inst.is_virtual = False
    logs = []
    monkeypatch.setattr(sb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(sb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=False))

    inst.apply()

    assert isinstance(inst.parent.state, ShortPositionState)
    state = inst.parent.state
    tp, sl = _extract_tp_sl(state)
    assert tp == 310.0
    assert sl == 335.0
    assert state.previous_state is inst
    assert len(logs) == 2
    assert "Entered SHORT" in logs[0]
    assert "Confirmed:" not in logs[0]
    assert "TP_PRICE: 310.0" in logs[0]
    assert "SL_PRICE: 335.0" in logs[0]


def test_apply_pending_no_debug_no_logs(monkeypatch):
    inst = make_instance(price=200.0, tp_return=190.0, sl_return=210.0)
    inst.is_virtual = True
    logs = []
    monkeypatch.setattr(sb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(sb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=False))

    inst.apply()

    assert isinstance(inst.parent.state, ShortPositionState)
    assert logs == []


def test_apply_pending_with_debug_logs_include_confirmed(monkeypatch):
    inst = make_instance(price=300.0, tp_return=295.0, sl_return=305.0)
    inst.is_virtual = True
    logs = []
    monkeypatch.setattr(sb_module.Logger, "log_info", lambda msg: logs.append(msg))
    monkeypatch.setattr(sb_module, "SETTINGS", types.SimpleNamespace(DEBUG_MODE=True))

    inst.apply()

    assert isinstance(inst.parent.state, ShortPositionState)
    assert len(logs) == 2
    assert "Entered SHORT" in logs[0]
    assert "Confirmed: False" in logs[0]
    assert "TP_PRICE: 295.0" in logs[0]
    assert "SL_PRICE: 305.0" in logs[0]
