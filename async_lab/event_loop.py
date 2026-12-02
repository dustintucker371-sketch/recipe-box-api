import asyncio, time
async def ticker(label, count):
    for i in range(1, count + 1):
        print(f"[{label}] tick {i}")
        await asyncio.sleep(0.05)
async def blocking_task():
    time.sleep(0.25)
async def main():
    await asyncio.gather(ticker("A", 3), ticker("B", 3))
    await asyncio.gather(ticker("C", 3), blocking_task())
if __name__ == "__main__": asyncio.run(main())
