"""
Step 4 — create_task and a timeout

create_task starts a job in the background and gives you a handle (a Task).

asyncio.wait watches tasks for a limited time. If the timeout runs out, the job
keeps running; you decide what to do next (here we await job to get the result).

slow_toaster takes 1 second. We only wait 0.2 s with wait(..., timeout=0.2), so
the task is still running when wait returns. await job finishes the rest.

Next: step_05_race_two_jobs.py

If slow_toaster were a normal def (not async def):
  - You cannot use await asyncio.sleep(1) inside it — await is only valid in async def.
  - With time.sleep(1) instead, calling slow_toaster() runs the whole second immediately
    and blocks the event loop (nothing else async can run during that sleep).
  - asyncio.create_task(slow_toaster()) evaluates slow_toaster() first, so you block
    for 1s, get the return value "toast", then create_task raises:
      TypeError: a coroutine was expected, got 'toast'
  - create_task schedules coroutines (async def), not regular functions.

To run blocking code without freezing the loop, use asyncio.to_thread(slow_toaster_sync)
or a thread pool — that is a later topic.
"""

import asyncio


async def slow_toaster():
    await asyncio.sleep(1)
    return "toast"


async def main():
    job = asyncio.create_task(slow_toaster())  # starts now, runs in background
    done, waiting = await asyncio.wait({job}, timeout=0.2)
    print("finished in 0.2 s?", bool(done))
    print("still waiting for:", len(waiting), "job")
    print("got:", await job)  # wait for the rest of the 1 second job


if __name__ == "__main__":
    asyncio.run(main())