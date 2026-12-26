"""Запуск запитів експерименту на ADK-агенті (Runner без сервера).

uv run python run_experiment.py            # усі запити
uv run python run_experiment.py 1 4        # лише запити з номерами 1 і 4
"""

import asyncio
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()

from app.agent import app  # noqa: E402

QUERIES = Path("../experiment/queries.json")
OUT = Path("../experiment/results_adk.json")
PAUSE = 15  # пауза між запитами через ліміт на хвилину


async def ask(goal: str) -> dict:
    service = InMemorySessionService()
    runner = Runner(app=app, session_service=service)
    session = await service.create_session(app_name="app", user_id="u")
    message = types.Content(role="user", parts=[types.Part.from_text(text=goal)])

    calls = []
    by_id = {}
    llm_calls = 0
    answer = ""
    started = time.perf_counter()
    async for event in runner.run_async(
        user_id="u", session_id=session.id, new_message=message
    ):
        if not event.content or not event.content.parts:
            continue
        if event.content.role == "model":
            llm_calls += 1
        for part in event.content.parts:
            if part.function_call:
                calls.append(
                    {
                        "tool": part.function_call.name,
                        "args": dict(part.function_call.args or {}),
                    }
                )
                by_id[part.function_call.id] = calls[-1]
            if part.function_response:
                # за один крок модель може викликати кілька інструментів
                by_id[part.function_response.id]["result"] = (
                    part.function_response.response
                )
            if part.text and event.is_final_response():
                answer += part.text
    return {
        "answer": answer,
        "llm_calls": llm_calls,
        "actions": len(calls),
        "calls": calls,
        "seconds": round(time.perf_counter() - started, 2),
    }


async def main() -> None:
    queries = json.loads(QUERIES.read_text(encoding="utf-8"))
    wanted = {int(x) for x in sys.argv[1:]}
    results = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}

    for q in queries:
        if wanted and q["id"] not in wanted:
            continue
        print(f"===== {q['id']} ({q['type']}): {q['goal']}")
        res = await ask(q["goal"])
        print(json.dumps(res, ensure_ascii=False, indent=2))
        results[str(q["id"])] = {"type": q["type"], "goal": q["goal"], "adk": res}
        OUT.write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        time.sleep(PAUSE)


if __name__ == "__main__":
    asyncio.run(main())
