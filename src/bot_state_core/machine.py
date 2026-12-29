from dataclasses import dataclass
from datetime import datetime, timezone
import json
import logging

from .states import RobotState, is_transition_allowed

logger = logging.getLogger(__name__)


def _utc_now_iso() -> str:
    """Retorna data/hora atual em UTC no formato ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class TransitionRecord:
    """Registro imutável de uma transição válida realizada."""

    timestamp: str
    source: RobotState
    target: RobotState
    reason: str
    kind: str

    def to_dict(self) -> dict[str, str]:
        return {
            "timestamp": self.timestamp,
            "source": self.source.value,
            "target": self.target.value,
            "reason": self.reason,
            "kind": self.kind,
        }


class RobotStateMachine:
    """Controlador de estados (FSM) do robô com histórico e logs estruturados."""

    def __init__(self, initial_state: RobotState = RobotState.IDLE) -> None:
        self._state: RobotState = initial_state
        self._history: list[TransitionRecord] = []

    @property
    def state(self) -> RobotState:
        """Estado atual do robô (somente leitura)."""
        return self._state

    @property
    def history(self) -> list[TransitionRecord]:
        """Cópia do histórico de transições válidas."""
        return list(self._history)

    def _log_event(self, level: int, payload: dict[str, str]) -> None:
        logger.log(level, json.dumps(payload, ensure_ascii=False))

    def transition(self, target: RobotState, reason: str = "") -> bool:
        """Tenta mudar o estado atual para 'target'.

        Retorna True se a transição foi aplicada e False se foi bloqueada.
        Em caso de erro, estado e histórico não são alterados.
        """
        now = _utc_now_iso()
        current = self._state

        # Regra de segurança: sair de emergencia exige chamar reset() explicitamente.
        if current == RobotState.EMERGENCIA:
            self._log_event(
                logging.ERROR,
                {
                    "event": "transition_denied",
                    "timestamp": now,
                    "source": current.value,
                    "target": target.value,
                    "reason": reason,
                    "error": "Saída de emergencia exige reset explícito para idle.",
                },
            )
            return False

        if not is_transition_allowed(current, target):
            self._log_event(
                logging.ERROR,
                {
                    "event": "transition_denied",
                    "timestamp": now,
                    "source": current.value,
                    "target": target.value,
                    "reason": reason,
                    "error": "Transição não permitida pela tabela.",
                },
            )
            return False

        record = TransitionRecord(
            timestamp=now,
            source=current,
            target=target,
            reason=reason,
            kind="transition",
        )
        self._state = target
        self._history.append(record)
        self._log_event(
            logging.INFO,
            {
                "event": "transition_applied",
                **record.to_dict(),
            },
        )
        return True

    def reset(self, reason: str = "reset manual") -> bool:
        """Reset explícito para sair de 'emergencia' e voltar para 'idle'."""
        now = _utc_now_iso()
        current = self._state

        if current != RobotState.EMERGENCIA:
            self._log_event(
                logging.ERROR,
                {
                    "event": "reset_denied",
                    "timestamp": now,
                    "source": current.value,
                    "target": RobotState.IDLE.value,
                    "reason": reason,
                    "error": "Reset explícito só é permitido no estado emergencia.",
                },
            )
            return False

        record = TransitionRecord(
            timestamp=now,
            source=current,
            target=RobotState.IDLE,
            reason=reason,
            kind="reset",
        )
        self._state = RobotState.IDLE
        self._history.append(record)
        self._log_event(
            logging.INFO,
            {
                "event": "reset_applied",
                **record.to_dict(),
            },
        )
        return True
