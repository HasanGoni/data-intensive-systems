"""
Step 5 — race two jobs

Start two tasks, take whichever finishes first, cancel the other.

Same building blocks as step 4:
  - create_task  → start work in the background
  - asyncio.wait → watch tasks; here return_when=FIRST_COMPLETED (not a timeout)

The loser is still running when wait returns. Cancel pending tasks so they do not
keep working in the background.

Try it: swap 1.0 and 0.1 so the old toaster is faster. Who wins?

Note: 1.0 and 0.1 below are not wait() timeouts — they are how long each toaster
"works" (asyncio.sleep inside toaster). Step 4 used timeout= on wait(); this step
races by finish time instead.

Capstone (Sale Night comic): ch1_hedged_requests.py
"""

import asyncio


async def toaster(name, seconds):
    # Pretend this toaster needs `seconds` to finish (like a real machine humming).
    await asyncio.sleep(seconds)
    # When done, hand back which toaster finished (the string name).
    return name


async def main():
    # Both start at nearly the same time — two machines running in parallel.
    a = asyncio.create_task(toaster("old toaster", 1.0))   # slow: needs 1.0 second
    b = asyncio.create_task(toaster("new toaster", 0.1))   # fast: needs 0.1 second

    # wait() splits {a, b} into two buckets. Each task is in exactly ONE bucket:
    #   • done    — finished already
    #   • pending — still running (not finished yet)
    # Nothing can be in both. The winner is never inside `pending`.
    done, pending = await asyncio.wait(
        {a, b},
        return_when=asyncio.FIRST_COMPLETED,
    )

    # Snapshot right after wait (~0.1 s with our sleeps):
    #   done    → {b}  new toaster finished; .result() is already "new toaster"
    #   pending → {a}  old toaster still stuck in await asyncio.sleep(1.0)
    print("after wait: finished =", len(done), "still running =", len(pending))

    # This loop only visits tasks that were STILL RUNNING when wait returned.
    # The faster job is already in `done` — it is not in `pending`, so we do not
    # cancel the winner here.
    for job in pending:
        # Only the slower task(s). cancel() asks them to stop (CancelledError inside).
        job.cancel()

    # Winner lives in `done`. pop() takes that one Task out of the set.
    # .result() is safe here because that task already finished successfully.
    print("winner:", done.pop().result())


if __name__ == "__main__":
    asyncio.run(main())