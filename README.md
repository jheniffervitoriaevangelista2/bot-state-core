# Bot State Core

Controlador de estados (**FSM** — *Finite State Machine*) em Python puro para simular os modos de operação de um robô pelo terminal, com regras explícitas de segurança, histórico imutável, logs estruturados em JSON, testes com `pytest` e CI no GitHub Actions.

Não possui interface web, front-end, banco de dados, API externa ou dependências pagas.

## Por que criei esse projeto

Este é o meu primeiro **software** focado em lógica de controle modular (sem tela ou hardware). A ideia foi construir uma base simples e segura de **máquina de estados** — um conceito muito usado em robótica e automação — praticando organização em módulos, testes automatizados e CI no GitHub.

**Onde esse tipo de controle pode ser usado:**
- Robôs móveis (evitar obstáculos e travar em emergência).
- Drones, braços robóticos e veículos autônomos.
- Simuladores, jogos (estados de personagem/inimigo) e sistemas embarcados.

## Estados e regras de transição

Modos disponíveis: `idle`, `patrulha`, `desvio` e `emergencia`.

| Estado atual | Destinos permitidos | Observação |
| :--- | :--- | :--- |
| `idle` | `patrulha`, `emergencia` | Estado inicial |
| `patrulha` | `idle`, `desvio`, `emergencia` | Modo de operação normal |
| `desvio` | `patrulha`, `idle`, `emergencia` | Desvio de obstáculo |
| `emergencia` | `idle` | Exige chamada explícita de `reset()` |

Regras principais:
- As transições válidas ficam em uma tabela explícita e travada (`ALLOWED_TRANSITIONS`).
- Em `emergencia`, não é possível ir direto para `patrulha`, `desvio` ou `idle` via `transition()`; é obrigatório usar `reset()` para voltar a `idle`.
- Transições inválidas **não alteram** o estado atual nem o histórico e registram erro em log JSON.
- Todo evento válido ou bloqueado gera log estruturado via `logging` padrão do Python.

## Tecnologias utilizadas

- **Python 3.9+** (100% biblioteca padrão: `enum`, `dataclasses`, `datetime`, `json` e `logging` — sem dependências externas para rodar)
- **pytest** (apenas para os testes automatizados)
- **GitHub Actions** (CI gratuito para rodar os testes automaticamente)

## Estrutura do projeto

```text
bot-state-core/
├── .github/
│   └── workflows/
│       └── tests.yml        # CI no GitHub Actions (roda pytest)
├── src/
│   └── bot_state_core/
│       ├── __init__.py      # Exporta a API pública do pacote
│       ├── states.py        # Estados (Enum) e tabela de transições
│       ├── machine.py       # Controlador FSM, histórico e logs JSON
│       └── cli.py           # Simulador interativo no terminal
├── tests/
│   └── test_machine.py      # Testes automatizados com pytest
├── .gitignore
├── pyproject.toml           # Metadados, script de terminal e config do pytest
└── README.md
```

## Como instalar e rodar

No terminal, dentro da pasta `bot-state-core`:

```bash
python -m pip install -e ".[dev]"
```

### Abrir o simulador no terminal

```bash
python -m bot_state_core.cli
```

Comandos disponíveis dentro do simulador (`bot>`):

| Comando | O que faz |
| :--- | :--- |
| `status` | Mostra o estado atual e os destinos permitidos |
| `ir <estado> [motivo]` | Tenta mudar para `idle`, `patrulha`, `desvio` ou `emergencia` |
| `reset [motivo]` | Sai de `emergencia` e volta para `idle` |
| `historico` | Lista todas as transições válidas registradas |
| `ajuda` | Mostra a lista de comandos |
| `sair` | Encerra o simulador |

### Rodar os testes

```bash
python -m pytest -v
```

*(No Windows, se o atalho da Microsoft Store interceptar `python`, use o caminho completo do seu executável Python no lugar de `python`.)*

## Integração contínua (CI)

O workflow em `.github/workflows/tests.yml` instala o projeto e executa `pytest -v` automaticamente no GitHub a cada `push` na branch `main` ou `pull_request`.
