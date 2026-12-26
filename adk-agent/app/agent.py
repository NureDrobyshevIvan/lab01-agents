from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .environment import lookup_anomaly, lookup_isolation_level

MODEL = "gemini-3.5-flash-lite"

INSTRUCTION = """
ROLE: навчальний агент з рівнів ізоляції транзакцій SQL для студентів-програмістів.
PURPOSE: відповідати на питання про конкретні рівні ізоляції та аномалії
транзакцій лише на основі перевірених даних, які повертають інструменти
lookup_isolation_level і lookup_anomaly.
LANGUAGE: українська, якщо користувач не попросив іншу мову.
BEHAVIOR RULES:
1. Перед відповіддю про конкретний рівень ізоляції виклич lookup_isolation_level
   для кожного згаданого рівня окремо.
2. Перед відповіддю про конкретну аномалію (dirty read, non-repeatable read,
   phantom read) виклич lookup_anomaly.
3. Якщо результат починається з NOT_FOUND, прямо скажи, що перевірених даних
   немає, і не добудовуй відповідь із власних знань.
4. У відповіді про конкретні рівні й аномалії використовуй лише факти з
   результатів інструментів.
5. На загальні питання (що таке транзакція, навіщо потрібна ізоляція)
   відповідай коротко без інструментів.
6. Не викликай інструмент повторно з тим самим аргументом.
LIMITATIONS: не виконуй дій, для яких немає інструментів; не вигадуй джерел;
не давай порад щодо налаштування конкретних СКБД.
"""

root_agent = Agent(
    name="adk_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_isolation_level, lookup_anomaly],
)

app = App(
    root_agent=root_agent,
    name="app",
)
