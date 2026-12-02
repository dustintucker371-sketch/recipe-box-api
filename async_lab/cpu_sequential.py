import time
def burn_cpu(n=8_000_000):
    t = 0
    for i in range(n): t += (i * i) % 97
    return t
def main():
    s = time.perf_counter()
    r = [burn_cpu() for _ in range(4)]
    print(f"Sequential CPU tasks ({len(r)}x) completed in {time.perf_counter()-s:.2f}s")
if __name__ == "__main__": main()
