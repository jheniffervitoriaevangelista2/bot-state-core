from enum import Enum


class RobotState(str, Enum):
    """Estados possíveis do robô."""

    IDLE = "idle"
    PATRULHA = "patrulha"
    DESVIO = "desvio"
    EMERGENCIA = "emergencia"


# Tabela explícita de transições válidas:
# chave = estado atual | valor = estados de destino permitidos
ALLOWED_TRANSITIONS: dict[RobotState, frozenset[RobotState]] = {
    RobotState.IDLE: frozenset({
        RobotState.PATRULHA,
        RobotState.EMERGENCIA,
    }),
    RobotState.PATRULHA: frozenset({
        RobotState.IDLE,
        RobotState.DESVIO,
        RobotState.EMERGENCIA,
    }),
    RobotState.DESVIO: frozenset({
        RobotState.PATRULHA,
        RobotState.IDLE,
        RobotState.EMERGENCIA,
    }),
    # Regra de segurança: de emergencia só se sai para idle (com reset explícito).
    RobotState.EMERGENCIA: frozenset({
        RobotState.IDLE,
    }),
}


def is_transition_allowed(current: RobotState, target: RobotState) -> bool:
    """Retorna True se a transição de 'current' para 'target' for permitida."""
    return target in ALLOWED_TRANSITIONS.get(current, frozenset())
