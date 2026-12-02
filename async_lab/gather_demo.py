import asyncio, time
async def fake_io(i, d=0.3):
    await asyncio.sleep(d)
    return f"item-{i}"
async def main():
    t0 = time.perf_counter()
    seq = [await fake_io(i) for i in range(3)]
    print(f"Sequential: {seq} in {time.perf_counter()-t0:.2f}s")
    t1 = time.perf_counter()
    conc = await asyncio.gather(*(fake_io(i) for i in range(3)))
    print(f"Gather: {conc} in {time.perf_counter()-t1:.2f}s")
if __name__ == "__main__": asyncio.run(main())
