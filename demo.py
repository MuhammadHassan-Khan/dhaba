"""Run a full scripted session through the real command loop.

Usage: uv run demo.py   (or run demo.py with the project's venv python)

The password prompt is scripted, so it works without an interactive
console. Delete this file if you do not want it.
"""
import asyncio

from dhaba import app

# Scripted password input, so register/login work without a terminal.
app.getpass = lambda prompt="": "chai-lover-99"

LINES = [
    "register sara",
    "menu",
    "order chai 2",
    "order pizza",
    "my-orders",
    "cook",
    "report",
    "quit",
]


async def main() -> None:
    app.setup_logging()
    app.create_tables()
    session = app.Session()
    print("Dhaba Express. Type help to see the commands.")
    for line in LINES:
        print(f"> {line}")
        if line == "quit":
            break
        print(await app.handle(session, line))


if __name__ == "__main__":
    asyncio.run(main())
