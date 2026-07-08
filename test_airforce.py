import asyncio
import aiohttp

async def main():
    async with aiohttp.ClientSession() as session:
        payload = {
            "image": "https://upload.wikimedia.org/wikipedia/commons/b/b4/JPEG_example_down.jpg",
            "prompt": "A cat"
        }
        
        async with session.post("https://api.airforce/imagine2", json=payload) as resp:
            print(resp.status)
            res = await resp.text()
            print(res[:200])

if __name__ == "__main__":
    asyncio.run(main())
