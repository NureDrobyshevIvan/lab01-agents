"""Запуск запитів експерименту на one-shot і власному агенті.

uv run python run_experiment.py            # усі запити
uv run python run_experiment.py 1 4        # лише запити з номерами 1 і 4

Відповіді, які вже є в results_manual.json, повторно не запитуються.
"""

import json
import sys
import time
from pathlib import Path

from agent.loop import run_agent
from baseline import one_shot_answer
from main import save_trace

QUERIES = Path("../experiment/queries.json")
OUT = Path("../experiment/results_manual.json")
PAUSE = 15  # пауза між запитами через ліміт на хвилину


def save(results: dict) -> None:
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    queries = json.loads(QUERIES.read_text(encoding="utf-8"))
    wanted = {int(x) for x in sys.argv[1:]}
    results = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}

    for q in queries:
        if wanted and q["id"] not in wanted:
            continue
        print(f"\n===== {q['id']} ({q['type']}): {q['goal']}")
        item = results.setdefault(str(q["id"]), {"type": q["type"], "goal": q["goal"]})

        if "oneshot" not in item:
            started = time.perf_counter()
            text = one_shot_answer(q["goal"])
            item["oneshot"] = {"answer": text, "llm_calls": 1, "actions": 0,
                               "seconds": round(time.perf_counter() - started, 2)}
            save(results)

        if "agent" not in item:
            started = time.perf_counter()
            state = run_agent(q["goal"])
            seconds = round(time.perf_counter() - started, 2)
            path = save_trace(state)
            item["agent"] = {
                "answer": state.final_answer,
                "llm_calls": state.llm_calls,
                "steps": state.step,
                "actions": sum(1 for r in state.trace if r["action"].startswith("lookup")),
                "path": [r["action"] + str(r["arguments"] or "") for r in state.trace],
                "stop_reason": state.stop_reason,
                "seconds": seconds,
                "trace": path.name,
            }
            save(results)
        time.sleep(PAUSE)


if __name__ == "__main__":
    main()
