import asyncio, os, time, httpx
SLOW_URL = f"{os.getenv('SLOW_SERVICE_BASE_URL', 'http://127.0.0.1:5001').rstrip('/')}/slow"
async def fetch_one(c, i):
    try:
        r = await asyncio.wait_for(c.get(SLOW_URL), timeout=1.5)
        return {"index": i, "status": r.status_code, "timed_out": False, "error": None, "body": r.text}
    except asyncio.TimeoutError:
        return {"index": i, "status": None, "timed_out": True, "error": "timeout", "body": None}
    except httpx.HTTPError:
        return {"index": i, "status": None, "timed_out": False, "error": "ConnectError", "body": None}
async def main():
    s = time.perf_counter()
    async with httpx.AsyncClient() as c:
        res = await asyncio.gather(*(fetch_one(c, i) for i in range(3)))
    print(f"elapsed={time.perf_counter()-s:.2f}s")
    for x in res: print(x)
if __name__ == "__main__": asyncio.run(main())
