import json
import logging

import pytest

from bot_state_core import RobotState, RobotStateMachine


def test_initial_state_and_empty_history() -> None:
    machine = RobotStateMachine()
    assert machine.state == RobotState.IDLE
    assert machine.history == []


def test_valid_patrol_and_detour_cycle() -> None:
    machine = RobotStateMachine()

    assert machine.transition(RobotState.PATRULHA, "iniciando ronda") is True
    assert machine.transition(RobotState.DESVIO, "obstaculo detectado") is True
    assert machine.transition(RobotState.PATRULHA, "caminho livre") is True
    assert machine.transition(RobotState.IDLE, "fim da ronda") is True

    assert machine.state == RobotState.IDLE
    assert len(machine.history) == 4


@pytest.mark.parametrize(
    "start_state",
    [RobotState.IDLE, RobotState.PATRULHA, RobotState.DESVIO],
)
def test_emergency_allowed_from_normal_states(start_state: RobotState) -> None:
    machine = RobotStateMachine(initial_state=start_state)

    assert machine.transition(RobotState.EMERGENCIA, "falha critica") is True
    assert machine.state == RobotState.EMERGENCIA
    assert len(machine.history) == 1


@pytest.mark.parametrize(
    "target_state",
    [RobotState.PATRULHA, RobotState.DESVIO, RobotState.IDLE],
)
def test_emergency_blocks_direct_transitions(
    target_state: RobotState,
    caplog: pytest.LogCaptureFixture,
) -> None:
    machine = RobotStateMachine(initial_state=RobotState.EMERGENCIA)
    caplog.set_level(logging.ERROR, logger="bot_state_core.machine")

    assert machine.transition(target_state, "tentar sair sem reset") is False
    assert machine.state == RobotState.EMERGENCIA
    assert machine.history == []
    assert len(caplog.records) == 1

    payload = json.loads(caplog.records[0].message)
    assert payload["event"] == "transition_denied"
    assert payload["source"] == "emergencia"
    assert payload["target"] == target_state.value


def test_reset_from_emergency_returns_to_idle(
    caplog: pytest.LogCaptureFixture,
) -> None:
    machine = RobotStateMachine(initial_state=RobotState.EMERGENCIA)
    caplog.set_level(logging.INFO, logger="bot_state_core.machine")

    assert machine.reset("area segura") is True
    assert machine.state == RobotState.IDLE
    assert len(machine.history) == 1

    record = machine.history[0]
    assert record.source == RobotState.EMERGENCIA
    assert record.target == RobotState.IDLE
    assert record.kind == "reset"
    assert record.reason == "area segura"

    payload = json.loads(caplog.records[0].message)
    assert payload["event"] == "reset_applied"


@pytest.mark.parametrize(
    "start_state",
    [RobotState.IDLE, RobotState.PATRULHA, RobotState.DESVIO],
)
def test_reset_outside_emergency_is_denied(
    start_state: RobotState,
    caplog: pytest.LogCaptureFixture,
) -> None:
    machine = RobotStateMachine(initial_state=start_state)
    caplog.set_level(logging.ERROR, logger="bot_state_core.machine")

    assert machine.reset("reset indevido") is False
    assert machine.state == start_state
    assert machine.history == []
    assert len(caplog.records) == 1

    payload = json.loads(caplog.records[0].message)
    assert payload["event"] == "reset_denied"


@pytest.mark.parametrize(
    ("start_state", "target_state"),
    [
        (RobotState.IDLE, RobotState.DESVIO),
        (RobotState.IDLE, RobotState.IDLE),
        (RobotState.PATRULHA, RobotState.PATRULHA),
    ],
)
def test_invalid_transition_keeps_state_and_history_and_logs_error(
    start_state: RobotState,
    target_state: RobotState,
    caplog: pytest.LogCaptureFixture,
) -> None:
    machine = RobotStateMachine(initial_state=start_state)
    caplog.set_level(logging.ERROR, logger="bot_state_core.machine")

    assert machine.transition(target_state, "transicao invalida") is False
    assert machine.state == start_state
    assert machine.history == []
    assert len(caplog.records) == 1

    payload = json.loads(caplog.records[0].message)
    assert payload["event"] == "transition_denied"


def test_valid_transition_logs_structured_json(
    caplog: pytest.LogCaptureFixture,
) -> None:
    machine = RobotStateMachine()
    caplog.set_level(logging.INFO, logger="bot_state_core.machine")

    assert machine.transition(RobotState.PATRULHA, "ronda") is True
    assert len(caplog.records) == 1

    payload = json.loads(caplog.records[0].message)
    assert payload["event"] == "transition_applied"
    assert payload["source"] == "idle"
    assert payload["target"] == "patrulha"
    assert payload["reason"] == "ronda"
    assert payload["kind"] == "transition"
    assert "timestamp" in payload


def test_history_returns_defensive_copy() -> None:
    machine = RobotStateMachine()
    machine.transition(RobotState.PATRULHA, "inicio")

    copied = machine.history
    copied.clear()

    assert len(machine.history) == 1
