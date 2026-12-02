from concurrent.futures import ThreadPoolExecutor
import time
def burn_cpu(n=8_000_000):
    t = 0
    for i in range(n): t += (i * i) % 97
    return t
def main():
    s = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as p: r = list(p.map(lambda _: burn_cpu(), range(4)))
    print(f"Threaded CPU tasks ({len(r)}x) completed in {time.perf_counter()-s:.2f}s (GIL-bound)")
if __name__ == "__main__": main()
