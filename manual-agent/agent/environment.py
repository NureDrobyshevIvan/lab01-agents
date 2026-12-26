"""Середовище агента: перевірені відомості про рівні ізоляції транзакцій SQL.

Детермінований код без LLM. Джерела фактів: стандарт ISO/IEC 9075-2 (SQL/Foundation),
розділ про ізоляцію транзакцій і таблиця рівнів та феноменів; H. Berenson et al.
"A Critique of ANSI SQL Isolation Levels" (SIGMOD 1995), де описано феномени P1-P3.
За основу взято саме стандарт SQL.

Примітка про СКБД: у конкретних системах поведінка може відрізнятися від стандарту.
Наприклад, у PostgreSQL рівень read uncommitted працює як read committed, а на рівні
repeatable read фантомні читання не виникають (PostgreSQL docs, розділ
"Transaction Isolation"). У словниках нижче ці відмінності не використовуються.
"""

ISOLATION_LEVELS: dict[str, str] = {
    "read-uncommitted": (
        "Read Uncommitted: найнижчий рівень ізоляції за стандартом SQL. Транзакція "
        "може читати зміни інших транзакцій, які ще не зафіксовано. Допускає dirty "
        "read, non-repeatable read і phantom read."
    ),
    "read-committed": (
        "Read Committed: транзакція бачить лише зафіксовані дані інших транзакцій. "
        "Запобігає dirty read, але допускає non-repeatable read і phantom read."
    ),
    "repeatable-read": (
        "Repeatable Read: повторне читання тих самих рядків у межах транзакції дає "
        "той самий результат. Запобігає dirty read і non-repeatable read, але за "
        "стандартом SQL допускає phantom read."
    ),
    "serializable": (
        "Serializable: найвищий рівень ізоляції, результат одночасних транзакцій "
        "такий самий, як за їх послідовного виконання в певному порядку. Запобігає "
        "dirty read, non-repeatable read і phantom read."
    ),
}

ANOMALIES: dict[str, str] = {
    "dirty-read": (
        "Dirty read: транзакція читає зміни іншої транзакції, які ще не зафіксовано "
        "і які можуть бути відкочені. Можлива на рівні read uncommitted; на рівнях "
        "read committed, repeatable read і serializable запобігається."
    ),
    "non-repeatable-read": (
        "Non-repeatable read: транзакція двічі читає один рядок, а між читаннями "
        "інша транзакція змінила або видалила його і зафіксувала зміну, тому "
        "результати різні. Можлива на рівнях read uncommitted і read committed; на "
        "рівнях repeatable read і serializable запобігається."
    ),
    "phantom-read": (
        "Phantom read: транзакція двічі виконує запит з однією умовою вибірки, а "
        "між запитами інша транзакція додала або видалила рядки, що задовольняють "
        "умову, тому набір рядків різний. Можлива на рівнях read uncommitted, read "
        "committed і repeatable read; запобігається лише рівнем serializable."
    ),
}

NOT_FOUND = "NOT_FOUND"


def normalize_name(name: str) -> str:
    """Зводить 'Read Committed', 'read_committed', ' READ-COMMITTED ' до 'read-committed'."""
    return name.strip().lower().replace(" ", "-").replace("_", "-")


def lookup_isolation_level(name: str) -> str:
    """Return verified information about one SQL transaction isolation level.

    Use it when the user asks about a specific isolation level such as
    read-uncommitted, read-committed, repeatable-read or serializable,
    or about which anomalies the level allows or prevents.

    Args:
        name: identifier of the level, for example "serializable" or "read-committed".

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in ISOLATION_LEVELS:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {ISOLATION_LEVELS[key]}"


def lookup_anomaly(name: str) -> str:
    """Return verified information about one transaction anomaly (phenomenon).

    Use it when the user asks what a specific anomaly is and on which isolation
    levels it is possible: dirty-read, non-repeatable-read or phantom-read.

    Args:
        name: identifier of the anomaly, for example "dirty-read" or "phantom-read".

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in ANOMALIES:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {ANOMALIES[key]}"
