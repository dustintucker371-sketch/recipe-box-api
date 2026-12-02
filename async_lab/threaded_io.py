from concurrent.futures import ThreadPoolExecutor
import os, time, httpx
SLOW_URL = f"{os.getenv('SLOW_SERVICE_BASE_URL', 'http://127.0.0.1:5001').rstrip('/')}/slow"
def fetch(i):
    with httpx.Client() as c: return i, c.get(SLOW_URL).status_code
def main():
    s = time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as p:
        for i, st in p.map(fetch, range(1, 4)): print(f"call {i}: status {st}")
    print(f"3 threaded HTTP calls completed in {time.perf_counter()-s:.2f}s")
if __name__ == "__main__": main()
