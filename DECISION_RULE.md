# Execution Model & Service Boundary Decision Rules

## Async vs. Sync vs. Threads
Use `httpx.AsyncClient` with `asyncio.gather` when we have multiple independent, I/O-bound outbound HTTP requests, and measurements show that overlapping their wait time reduces total batch latency (e.g., 3 slow calls from 3.03s sequential to 1.02s concurrent). Treat async as a latency optimization for I/O waits, not as a way to do more CPU work.

Do not choose async to speed up CPU-bound work, single low-latency calls, or unmeasured high-concurrency scenarios that risk overwhelming downstream services. Always establish a sequential baseline first, then adopt async only when the measured workload characteristics match this pattern.

## Service Data Ownership
We decide that no service may ever query another service's database tables, join across service databases, or define cross-service foreign keys or ORM relationships, exchanging only opaque IDs and verified token claims instead.
