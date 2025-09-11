# tests/test_main.py
import importlib
import runpy
import sys
import types
from typing import Any, cast


def _install_dummy_terabot(monkeypatch, calls):
    bot_pkg = types.ModuleType("bot")
    bot_pkg.__path__ = []  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "bot", bot_pkg)

    tera_bot_mod = types.ModuleType("bot.tera_bot")

    class DummyTeraBot:
        def __init__(self):
            calls.append("init")

        def run(self):
            calls.append("run")

    cast(Any, tera_bot_mod).TeraBot = DummyTeraBot  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "bot.tera_bot", tera_bot_mod)


def test_main_function_calls_terabot_run(monkeypatch):
    calls = []
    _install_dummy_terabot(monkeypatch, calls)
    mod = importlib.import_module("main")
    importlib.reload(mod)
    mod.main()
    assert calls == ["init", "run"]


def test_module_runs_when_invoked_as_script(monkeypatch):
    calls = []
    _install_dummy_terabot(monkeypatch, calls)
    runpy.run_module("main", run_name="__main__")
    assert calls == ["init", "run"]
