"""Interface de linha de comando (terminal) para simular o robô."""

import logging

from .machine import RobotStateMachine
from .states import ALLOWED_TRANSITIONS, RobotState

HELP_TEXT = """Comandos disponíveis:
  status                    - mostra o estado atual e destinos possíveis
  ir <estado> [motivo]      - tenta mudar para idle, patrulha, desvio ou emergencia
  reset [motivo]            - sai de emergencia e volta para idle (reset explícito)
  historico                 - lista todas as transições válidas registradas
  ajuda                     - mostra esta lista de comandos
  sair                      - encerra o programa"""


def _print_status(machine: RobotStateMachine) -> None:
    current = machine.state
    print(f"Estado atual: {current.value}")
    if current == RobotState.EMERGENCIA:
        print("Saída permitida: apenas via comando 'reset' (volta para 'idle').")
    else:
        targets = sorted(s.value for s in ALLOWED_TRANSITIONS.get(current, frozenset()))
        print(f"Destinos permitidos: {', '.join(targets)}")


def _print_history(machine: RobotStateMachine) -> None:
    records = machine.history
    if not records:
        print("Histórico vazio.")
        return

    print(f"Histórico ({len(records)} registro(s)):")
    for idx, rec in enumerate(records, start=1):
        reason_text = rec.reason if rec.reason else "sem motivo"
        print(
            f"  {idx}. [{rec.kind}] {rec.source.value} -> {rec.target.value} "
            f"| motivo: {reason_text} | {rec.timestamp}"
        )


def handle_command(machine: RobotStateMachine, raw_input: str) -> bool:
    """Processa um comando digitado pelo usuário.

    Retorna True para continuar no programa e False para encerrar.
    """
    text = raw_input.strip()
    if not text:
        return True

    parts = text.split(maxsplit=1)
    command = parts[0].lower()
    rest = parts[1] if len(parts) > 1 else ""

    if command in ("sair", "exit", "quit"):
        print("Encerrando o simulador.")
        return False

    if command == "ajuda":
        print(HELP_TEXT)
        return True

    if command == "status":
        _print_status(machine)
        return True

    if command == "historico":
        _print_history(machine)
        return True

    if command == "reset":
        reason = rest if rest else "reset manual"
        ok = machine.reset(reason=reason)
        if ok:
            print(f"Reset aplicado. Estado atual: {machine.state.value}")
        else:
            print(f"Reset bloqueado. Estado mantido: {machine.state.value}")
        return True

    if command == "ir":
        if not rest:
            valid = ", ".join(s.value for s in RobotState)
            print(f"Uso: ir <{valid}> [motivo]")
            return True

        arg_parts = rest.split(maxsplit=1)
        target_name = arg_parts[0].lower()
        reason = arg_parts[1] if len(arg_parts) > 1 else ""

        try:
            target = RobotState(target_name)
        except ValueError:
            valid = ", ".join(s.value for s in RobotState)
            print(f"Estado inválido: '{target_name}'. Use um destes: {valid}")
            return True

        ok = machine.transition(target, reason=reason)
        if ok:
            print(f"OK! Estado atual: {machine.state.value}")
        else:
            print(f"Transição bloqueada. Estado mantido: {machine.state.value}")
        return True

    print(f"Comando desconhecido: '{command}'. Digite 'ajuda' para ver as opções.")
    return True


def main() -> None:
    """Ponto de entrada do simulador interativo no terminal."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    machine = RobotStateMachine()

    print("=== bot-state-core (Simulador FSM) ===")
    print(HELP_TEXT)
    print()
    _print_status(machine)

    while True:
        try:
            raw = input("\nbot> ")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando o simulador.")
            break

        if not handle_command(machine, raw):
            break


if __name__ == "__main__":
    main()
