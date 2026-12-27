"""
Inspection line — async patterns from Chapter 1, applied to segmentation.

Toy pipeline (no real camera or GPU):
  trigger → grab 4 camera frames in parallel (I/O)
         → run segmentation per frame (sometimes slow = "flaky" GPU/API)
         → merge masks → OK/NG → write PLC (I/O)

Maps to Sale Night ideas:
  - asyncio.gather  → all cameras must finish before the part leaves the station
  - tail latency    → cycle time ≈ slowest camera/seg, not the average
  - hedged          → if seg attempt 1 stalls, start attempt 2 and take the faster

Run:
  python chapter_one/inspection_line_example.py
"""

import asyncio
import random
import time


# --- Fake I/O (cameras, PLC) -----------------------------------------------


async def grab_frame(camera_id: int) -> bytes:
    """Camera driver wait — real code might use GenICam, RTSP, shared memory."""
    await asyncio.sleep(random.uniform(0.02, 0.05))
    return f"frame_cam{camera_id}".encode()


async def write_plc(ok: bool) -> None:
    """Send pass/fail to the line controller."""
    await asyncio.sleep(0.03)
    print(f"PLC ← {'PASS' if ok else 'FAIL'}")


# --- Segmentation stand-in (replace with model(tensor) on GPU in production) -


def make_flaky_segmentation(camera_id: int):
    """
    Factory: each camera gets its own callable (like flaky() in ch1_hedged_requests).
    First try sometimes slow (queue, thermal throttle); retry usually fast.
    """

    tries = []

    async def run_seg() -> dict:
        tries.append(1)
        slow = len(tries) == 1 and random.random() < 0.15  # ~15% bad first try
        await asyncio.sleep(0.8 if slow else 0.04)
        # Real life: mask = model(preprocess(frame)); defect_area = ...
        defect_px = random.randint(0, 50)
        return {"camera": camera_id, "defect_pixels": defect_px, "attempt": len(tries)}

    return run_seg


async def hedged(make_call, hedge_after: float = 0.12):
    """Same pattern as ch1_hedged_requests — second infer if first is slow."""
    first = asyncio.create_task(make_call())
    done, _ = await asyncio.wait({first}, timeout=hedge_after)
    if done:
        return done.pop().result()

    second = asyncio.create_task(make_call())
    done, pending = await asyncio.wait(
        {first, second},
        return_when=asyncio.FIRST_COMPLETED,
    )
    for job in pending:
        job.cancel()
    return done.pop().result()


# --- Pipeline --------------------------------------------------------------


async def inspect_part_without_hedge() -> float:
    """All steps parallel where it matters; segmentation has no hedge."""
    t0 = time.perf_counter()
    await asyncio.gather(*(grab_frame(i) for i in range(4)))
    segs = await asyncio.gather(*(make_flaky_segmentation(i)() for i in range(4)))
    ok = all(s["defect_pixels"] < 30 for s in segs)
    await write_plc(ok)
    return time.perf_counter() - t0


async def inspect_part_with_hedge() -> float:
    """Grab + seg in parallel; each seg slot can fire a backup attempt."""
    t0 = time.perf_counter()
    await asyncio.gather(*(grab_frame(i) for i in range(4)))
    factories = [make_flaky_segmentation(i) for i in range(4)]
    segs = await asyncio.gather(*(hedged(f) for f in factories))
    ok = all(s["defect_pixels"] < 30 for s in segs)
    await write_plc(ok)
    for s in segs:
        print(f"  cam{s['camera']}: defect_px={s['defect_pixels']} attempts={s['attempt']}")
    return time.perf_counter() - t0


async def demo_many_parts(n: int = 8):
    print("=== No hedge (one seg try per camera) ===")
    times = []
    for part in range(n):
        times.append(await inspect_part_without_hedge())
    print(f"  {n} parts: min={min(times)*1000:.0f}ms  p99~={sorted(times)[int(0.99*(n-1))]*1000:.0f}ms"
          if n > 1 else f"  {times[0]*1000:.0f}ms")

    print("\n=== With hedge on segmentation ===")
    times_h = []
    for part in range(n):
        print(f"Part {part + 1}:")
        times_h.append(await inspect_part_with_hedge())
    print(f"  {n} parts: min={min(times_h)*1000:.0f}ms  p99~={sorted(times_h)[int(0.99*(n-1))]*1000:.0f}ms"
          if n > 1 else f"  {times_h[0]*1000:.0f}ms")


if __name__ == "__main__":
    random.seed(42)
    asyncio.run(demo_many_parts())