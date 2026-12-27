"""
Step 3 — gather: wait together (~1 second)

Step 2 ran make("coffee") then make("toast") one after another → about 2 seconds.

asyncio.gather starts every task you pass in, then waits until ALL are done.
While one task is on await asyncio.sleep(1), the event loop can run the other.

Kitchen picture: one cook watching two machines, not two cooks. The waiting
overlaps, so two 1-second jobs finish in about 1 second.

Compare step 2:
  await make("coffee")
  await make("toast")                              → ~2s

This step:
  await asyncio.gather(make("coffee"), make("toast"))  → ~1s

Try it: add make("eggs") inside gather. Does the time change?

Next: step_04_create_task_wait.py
"""

import asyncio
import time


async def make(item):
    await asyncio.sleep(1)
    print(item, "ready")


async def main():
    start = time.time()

    await asyncio.gather(make("coffee"), make("toast"))

    print("took", round(time.time() - start), "seconds")


if __name__ == "__main__":
    asyncio.run(main())