"""
Step 1 — blocking sync (~2 seconds)

time.sleep(1) freezes the whole thread. Tea finishes, then coffee starts.

Next: step_02_sequential_await.py
"""

import time


def make(item):
    time.sleep(1)
    print(f"{item} is ready")


start = time.time()
make("tea")
make("coffee")
end = time.time()
print(f"Time taken: {round(end - start, 2)} seconds")