import asyncio
import aiohttp

async def main():
    async with aiohttp.ClientSession() as session:
        payload = {
            "prompt": "A beautiful cat",
            "params": {
                "sampler_name": "k_euler_a",
                "cfg_scale": 7,
                "denoising_strength": 0.75,
                "steps": 20
            },
            "nsfw": False,
            "censor_nsfw": False,
            "trusted_workers": False,
            "models": ["stable_diffusion"],
            "source_image": "https://raw.githubusercontent.com/python/cpython/main/PC/icons/python.ico",
            "source_processing": "img2img"
        }
        
        headers = {"apikey": "0000000000", "Client-Agent": "unknown:0:unknown"}
        async with session.post("https://aihorde.net/api/v2/generate/async", json=payload, headers=headers) as resp:
            res = await resp.json()
            job_id = res["id"]
            
        while True:
            await asyncio.sleep(5)
            async with session.get(f"https://aihorde.net/api/v2/generate/status/{job_id}") as resp:
                status = await resp.json()
                print("Wait:", status.get("wait_time"))
                if status.get("done"):
                    print("Done!", status["generations"][0]["img"][:50])
                    break
                if status.get("faulted"):
                    print("Faulted")
                    break

if __name__ == "__main__":
    asyncio.run(main())
