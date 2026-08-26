import asyncio
import httpx
import time

request_total = 5000
concurrency = 500

url = "http://127.0.0.1:8001/test"
headers = {"X-API-Key": "demo-user"}


async def send_request(client, semaphore):
    async with semaphore:
        response = await client.get(url, headers=headers)
        return response.status_code


async def main():
    semaphore = asyncio.Semaphore(concurrency)

    async with httpx.AsyncClient(timeout=10.0) as client:
        start = time.perf_counter()

        tasks = [send_request(client, semaphore) for _ in range(request_total)]

        results = await asyncio.gather(*tasks)

        elapsed = time.perf_counter() - start

    ok = results.count(200)
    limited = results.count(429)
    errors = request_total - ok - limited

    print(f"Total requests: {request_total}")
    print(f"Concurrency: {concurrency}")
    print(f"200 OK: {ok}")
    print(f"429 Too Many Requests: {limited}")
    print(f"Other errors: {errors}")
    print(f"Elapsed time: {elapsed:.2f}s")
    print(f"Throughput: {request_total / elapsed:.2f} req/s")


if __name__ == "__main__":
    asyncio.run(main())