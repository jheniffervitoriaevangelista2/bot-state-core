"""Controlador de estados (FSM) para simulação de modos de um robô."""

from .machine import RobotStateMachine, TransitionRecord
from .states import ALLOWED_TRANSITIONS, RobotState, is_transition_allowed

__all__ = [
    "ALLOWED_TRANSITIONS",
    "RobotState",
    "RobotStateMachine",
    "TransitionRecord",
    "is_transition_allowed",
]
