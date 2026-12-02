import os, time, httpx
SLOW_URL = f"{os.getenv('SLOW_SERVICE_BASE_URL', 'http://127.0.0.1:5001').rstrip('/')}/slow"
def main():
    s = time.perf_counter()
    with httpx.Client() as c:
        for i in range(1, 4): print(f"call {i}: status {c.get(SLOW_URL).status_code}")
    print(f"3 sequential HTTP calls completed in {time.perf_counter()-s:.2f}s")
if __name__ == "__main__": main()
