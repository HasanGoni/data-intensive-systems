"""
Sale Night · Chapter 1 — code challenge (hedged requests)

Story (page 1, YOUR TURN):
  The seat page calls 40 services and waits for every one (like asyncio.gather).
  Page latency ≈ the SLOWEST of those 40 calls (the tail wins, not the average).
  2% of calls take ~1–2 s; most take 40–120 ms → p99 is awful even when avg looks fine.

  What to try for p99 under 500 ms?
    • Faster CPUs     → does not fix slow networks / stragglers; you still wait.
    • Cache (40 → 8)  → helps a lot, but one slow call among 8 can still spoil the page.
    • Second copy after ~150 ms (hedge) → step 4 + 5: if the first try is slow, race a
      duplicate; take whichever finishes first. Targets tail latency directly.

This file implements that hedge for each service call. Steps 1–5 in this folder build up
to this exercise.

Run: python chapter_one/ch1_hedged_requests.py
"""

import asyncio
import time


async def hedged(make_call, hedge_after=0.05):
    """
    Send one call; if it is not done by hedge_after seconds, send a second copy and
    return whichever finishes first (cancel the loser).

    make_call is a *function* (callable), not the answer from the network.
    We pass the recipe in; hedged calls make_call() when it wants a new attempt.

      hedged(some_factory)   → passes the function object (no attempt yet)
      make_call()            → runs one attempt; returns a coroutine for create_task
    """
    # Step 4 idea: start work now, watch for hedge_after (like timeout= on wait).
    first = asyncio.create_task(make_call())  # () = "do one try now"
    done, _pending = await asyncio.wait({first}, timeout=hedge_after)
    if done:
        return done.pop().result()

    # First try is still slow — step 5 idea: race first vs second copy.
    second = asyncio.create_task(make_call())
    done, pending = await asyncio.wait(
        {first, second},
        return_when=asyncio.FIRST_COMPLETED,
    )
    for job in pending:
        job.cancel()
    return done.pop().result()


async def page(calls):
    """Fan out: one hedged request per service; wait for all (the seat page)."""
    return await asyncio.gather(*(hedged(c) for c in calls))


async def test():
    def flaky():
        tries = []  # each flaky() builds its own list (40 separate "services")

        async def call():
            tries.append(1)
            # First attempt slow, retries fast (like a stuck backend vs a fresh try).
            await asyncio.sleep(0.6 if len(tries) == 1 else 0.01)
            return "ok"

        return call  # return the function; do NOT await call() here

    # flaky()  → one callable per service (make_call for hedged)
    # hedged(c) receives that callable; inside hedged, make_call() starts try 1 or 2
    t = time.perf_counter()
    result = await page([flaky() for _ in range(40)])
    took = time.perf_counter() - t
    print(f"40 calls finished in {took * 1000:.0f} ms")
    assert result == ["ok"] * 40
    assert took < 0.4, "still waiting for the slow first try"


if __name__ == "__main__":
    asyncio.run(test())