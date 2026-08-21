import asyncio
import httpx

async def send_requests():
    headers = {"X-API-Key": "demo-user"}

    async with httpx.AsyncClient() as client:
        for request_number in range(1, 11):
            response = await client.get("http://127.0.0.1:8001/test",headers=headers)
            print(f"Request {request_number}: {response.status_code}")
            await asyncio.sleep(0.1)

if __name__ == "__main__":
    asyncio.run(send_requests())
