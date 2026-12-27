"""
Step 2 — async and await, sequential flow (~2 seconds)

step_01_sync.py uses time.sleep(1): the whole thread is frozen for 1 second.

Here we use await asyncio.sleep(1): this coroutine pauses, but the thread is
not blocked. Other coroutines *could* run during that pause — we simply do not
start coffee until tea finishes, so timing matches the sync script.

Key ideas:
  - async def  → calling make("tea") returns a coroutine object; it does not run yet.
  - await      → run until this step finishes (or pause at await asyncio.sleep).
  - Two awaits in a row  → do job A, then job B (not at the same time).

Next: step_03_gather.py

Running this file:
  - In a normal .py script you cannot write `await main()` at the bottom.
    `await` is only allowed inside an `async def`. Use asyncio.run(main()) instead.
  - asyncio.run() creates an event loop, runs main() to completion, then shuts down.
  - Some tutorials show `await main()` because their "Run" button is Jupyter-like:
    the loop is already running, so top-level await is allowed there.
"""

import asyncio
import time


async def make(item):
    # await asyncio.sleep: cooperative wait (event loop can run other tasks).
    # time.sleep would block the entire thread — avoid inside async def.
    await asyncio.sleep(1)
    print(f"{item} is ready")


async def main():
    start = time.time()

    # Sequential: coffee does not start until tea is done.
    await make("tea")
    await make("coffee")

    end = time.time()
    print(f"Time taken: {round(end - start, 2)} seconds")


if __name__ == "__main__":
    asyncio.run(main())