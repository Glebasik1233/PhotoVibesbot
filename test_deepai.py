import asyncio
import aiohttp

async def main():
    async with aiohttp.ClientSession() as session:
        payload = {
            "image": "https://upload.wikimedia.org/wikipedia/commons/b/b4/JPEG_example_down.jpg",
            "text": "A cat"
        }
        
        headers = {"api-key": "quickstart-QUdJIGlzIGNvbWluZy4uLiBzb29u"}
        async with session.post("https://api.deepai.org/api/image-editor", data=payload, headers=headers) as resp:
            print(resp.status)
            res = await resp.json()
            print(res)

if __name__ == "__main__":
    asyncio.run(main())
