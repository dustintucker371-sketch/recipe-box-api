# Concurrency & Latency Benchmark Results (`async_lab/`)

| Benchmark Script | Workload Type | Execution Model | Expected Elapsed (3 x 1.0s I/O) | Key Takeaway |
|---|---|---|---|---|
| `sync_baseline.py` | Network I/O (`/slow`) | Sequential `httpx.Client` | ~3.03s | Baseline: waits block the main thread one by one. |
| `threaded_io.py` | Network I/O (`/slow`) | `ThreadPoolExecutor(3)` | ~1.03s | Threads release the GIL during socket I/O wait. |
| `async_http.py` | Network I/O (`/slow`) | `httpx.AsyncClient` + `gather` | ~1.02s | Single-threaded event loop overlaps socket waits cleanly. |
| `timeouts.py` | Network I/O (`/slow`) | `asyncio.wait_for(..., 1.5)` | ~1.02s (or 1.50s cap) | Prevents slow/hung upstreams from stalling callers indefinitely. |
| `cpu_sequential.py` | Pure-Python CPU loop | Single thread | ~1.20s | Baseline CPU-bound execution time. |
| `cpu_threaded.py` | Pure-Python CPU loop | `ThreadPoolExecutor(4)` | ~1.25s+ | Python GIL prevents parallel CPU speedup across threads. |
| `coroutines.py` | Simulated sleep | `asyncio.run` | ~0.20s | Calling an `async def` returns a coroutine object; `await` schedules it. |
| `event_loop.py` | Simulated sleep vs `time.sleep` | Event loop | ~0.20s vs ~0.60s | Blocking `time.sleep()` freezes the entire event loop. |
| `gather_demo.py` | Simulated sleep | `asyncio.gather` vs sequential | ~0.30s vs ~0.90s | `gather` schedules coroutines concurrently on one loop. |
