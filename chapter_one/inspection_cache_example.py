"""
Inspection caching — skip segmentation when nothing changed.

Sale Night Ch1 mentions "caching (40 calls become 8)": fewer expensive calls
because you reuse answers when inputs are the same.

This toy line matches a common CV pattern:
  preprocess full image → split into ROIs/patches → segment each → stitch → rules

Many ROIs are static (fixture, background). Only some patches change per part.
Cache segmentation output by a hash of the *patch pixels* (stand-in for
"would the model see the same input?").

Run:
  python chapter_one/inspection_cache_example.py
"""

import hashlib
import random
import time
from dataclasses import dataclass


# --- Toy image / patches ---------------------------------------------------


def make_scene(part_variant: int) -> list[bytes]:
    """
    8 patches per image. Patches 0–5 = static fixture (same bytes every part).
    Patches 6–7 = product surface (changes with part_variant).
    """
    static = b"fixture_background_v3" * 50
    patches = [static] * 6
    patches.append(f"product_{part_variant}_left".encode() * 20)
    patches.append(f"product_{part_variant}_right".encode() * 20)
    return patches


def patch_key(patch: bytes) -> str:
    """Cache key: in production you might add model_name, threshold, ROI id."""
    return hashlib.sha256(patch).hexdigest()[:16]


# --- Segmentation stand-in -------------------------------------------------


def run_segmentation(patch: bytes) -> dict:
    """Expensive step — real code: preprocess(patch) → model → mask tensor."""
    time.sleep(0.05)
    return {"mask_bytes": hashlib.md5(patch).digest(), "defect_area": random.randint(0, 40)}


# --- Cache -----------------------------------------------------------------


@dataclass
class CacheStats:
    hits: int = 0
    misses: int = 0

    @property
    def seg_calls(self) -> int:
        return self.misses


class SegmentationCache:
    """ROI-level cache: same patch pixels → reuse stored mask metadata."""

    def __init__(self):
        self._store: dict[str, dict] = {}
        self.stats = CacheStats()

    def get_or_segment(self, patch: bytes) -> dict:
        key = patch_key(patch)
        if key in self._store:
            self.stats.hits += 1
            return self._store[key]
        result = run_segmentation(patch)
        self._store[key] = result
        self.stats.misses += 1
        return result

    def clear(self) -> None:
        self._store.clear()
        self.stats = CacheStats()


# --- Pipelines -------------------------------------------------------------


def inspect_part(patches: list[bytes], cache: SegmentationCache | None) -> dict:
    masks = []
    for patch in patches:
        if cache is None:
            run_segmentation(patch)
            masks.append(patch_key(patch))
        else:
            seg = cache.get_or_segment(patch)
            masks.append(seg["mask_bytes"])
    # Stitch / rules would run here on full mask; we only count seg cost above.
    defect = sum(1 for _ in patches)  # placeholder
    return {"stitched": len(masks), "defect_placeholder": defect}


def run_line(n_parts: int, variants: list[int], use_cache: bool) -> tuple[float, int]:
    cache = SegmentationCache() if use_cache else None
    t0 = time.perf_counter()
    seg_calls = 0
    for v in variants:
        patches = make_scene(v)
        if cache is None:
            for p in patches:
                run_segmentation(p)
                seg_calls += 1
        else:
            inspect_part(patches, cache)
            seg_calls = cache.stats.seg_calls
    elapsed = time.perf_counter() - t0
    if cache:
        print(
            f"  cache: hits={cache.stats.hits} misses={cache.stats.misses} "
            f"(seg forwards avoided: {cache.stats.hits})"
        )
    return elapsed, seg_calls if cache is None else cache.stats.misses


def main():
    random.seed(7)
    # 20 parts but only 4 product variants → static ROIs repeat, product patches repeat.
    variants = [random.randint(0, 3) for _ in range(20)]

    print("=== No cache: segment every patch on every part (8 × N) ===")
    t_slow, calls_slow = run_line(20, variants, use_cache=False)
    print(f"  time: {t_slow:.2f}s  model forwards: {calls_slow}")

    print("\n=== With per-patch cache (40 calls → fewer on repeated pixels) ===")
    t_fast, calls_fast = run_line(20, variants, use_cache=True)
    print(f"  time: {t_fast:.2f}s  model forwards: {calls_fast}")

    print("\nNotes for your real pipeline:")
    print("  • Key = hash(patch or preprocessed tensor fingerprint) + model version.")
    print("  • Invalidate when lighting/recipe/camera changes (cache.clear() or new key prefix).")
    print("  • Static fixture ROIs hit every time; only moving product tiles pay full seg.")
    print("  • This is not hedging — cache avoids work; hedging races slow calls (ch1).")


if __name__ == "__main__":
    main()