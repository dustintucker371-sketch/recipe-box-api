import asyncio, os, time, httpx
SLOW_URL = f"{os.getenv('SLOW_SERVICE_BASE_URL', 'http://127.0.0.1:5001').rstrip('/')}/slow"
async def main():
    s = time.perf_counter()
    async with httpx.AsyncClient() as c:
        res = await asyncio.gather(*(c.get(SLOW_URL) for _ in range(3)))
    for i, r in enumerate(res, 1): print(f"call {i}: status {r.status_code}")
    print(f"3 concurrent async HTTP calls completed in {time.perf_counter()-s:.2f}s")
if __name__ == "__main__": asyncio.run(main())
