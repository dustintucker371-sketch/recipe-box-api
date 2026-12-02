import asyncio
async def fetch_simulated(name, delay):
    await asyncio.sleep(delay)
    return f"{name} finished in {delay:.2f}s"
async def main():
    c = fetch_simulated("task-1", 0.2)
    print(f"Created coroutine object: {type(c).__name__}")
    print(await c)
if __name__ == "__main__": asyncio.run(main())
