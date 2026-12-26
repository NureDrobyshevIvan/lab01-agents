# lab01-agents

Лабораторна робота 1 «Побудова AI-агента: власний цикл Observe, Reason, Act, Evaluate і реалізація на Google ADK».
Предметна область (варіант 10): рівні ізоляції транзакцій SQL.

Обидва агенти працюють з однаковим середовищем (`environment.py`). Вміст репозиторію:

- `manual-agent/`: агент з власним циклом без фреймворку (Python, google-genai);
- `adk-agent/`: той самий агент на Google ADK, створений через Agents CLI;
- `experiment/`: запити експерименту й таблиця результатів;
- `AGENT-CARD.md`: паспорт агента;
- `report.pdf`: звіт.

## Середовище

Потрібні WSL 2 (Ubuntu) або Linux, `uv`, Python 3.12, `google-agents-cli`, Git.

```bash
uv tool install google-agents-cli
git clone https://github.com/NureDrobyshevIvan/lab01-agents.git
cd lab01-agents
cp .env.example .env        # вписати свій GEMINI_API_KEY, файл .env у Git не потрапляє
git check-ignore -v .env    # .gitignore:1:.env  .env
```

Ключ створюється в Google AI Studio і зберігається лише у `.env`. Модель: `gemini-3.5-flash-lite`.

## manual-agent

```bash
cd manual-agent
uv sync
uv run python main.py "Які аномалії допускають Read Committed, Repeatable Read і Serializable?"
uv run python main.py "Що таке рівень ізоляції Serializable?" --mode oneshot   # один виклик LLM
uv run python main.py "..." --max-steps 4                                      # інший ліміт кроків
uv run pytest -q
```

Трасування кожного запуску агента записується у `manual-agent/traces/*.json`.
У файлах `failure_*.json` записано дві відмови: зупинку за лімітом кроків і невідому дію.

Склад пакета `agent/`: `environment.py` (факти й дії `lookup_isolation_level`, `lookup_anomaly`),
`state.py` (`AgentState`), `reasoning.py` (спостереження, інструкція, виклик моделі),
`validator.py` (білий список дій), `loop.py` (диспетчер і цикл, `MAX_STEPS = 6`), `errors.py`.

## adk-agent

```bash
cd adk-agent
cp .env.example .env        # у .env залишити лише GEMINI_API_KEY (рядки GOOGLE_* закоментувати)
agents-cli install
agents-cli playground       # http://localhost:8080
agents-cli run "Порівняй Read Committed і Serializable"
agents-cli lint
uv run pytest tests/unit tests/integration
```

## Експеримент

Запити лежать у `experiment/queries.json`, результати в `experiment/results.md`
(сирі дані: `results_manual.json`, `results_adk.json`).
Запуск: `uv run python run_experiment.py` у `manual-agent/` і в `adk-agent/`.

## Факти середовища

Факти взято зі стандарту SQL (ISO/IEC 9075-2) і статті Berenson et al. (1995), див. docstring
`environment.py`. У PostgreSQL поведінка рівнів відрізняється від стандарту (read uncommitted
працює як read committed, repeatable read не допускає фантомних читань). У середовищі це не
враховано.
