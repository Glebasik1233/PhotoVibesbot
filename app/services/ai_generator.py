from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Final, Callable, Awaitable

import aiohttp

logger = logging.getLogger(__name__)

HORDE_API_URL: Final = "https://aihorde.net/api/v2/generate/async"
HORDE_STATUS_URL: Final = "https://aihorde.net/api/v2/generate/status/"
REQUEST_TIMEOUT: Final = 600  # Horde can take a long time


class GenerationError(Exception):
    """Raised when image generation fails irrecoverably."""


@dataclass(frozen=True, slots=True)
class _StylePrompt:
    prompt: str
    negative_prompt: str
    model: str
    strength: float


_STYLE_MAP: dict[str, _StylePrompt] = {
    "90s Yearbook": _StylePrompt(
        prompt=(
            "professional 1990s american high school yearbook portrait photo, "
            "soft diffused studio lighting, solid pastel gradient backdrop, "
            "velvet drape, warm color grading, kodak portra 400 film grain, "
            "sharp focus on face, slight lens vignette, nostalgic vintage feel"
        ),
        negative_prompt="cartoon, anime, 3d render, painting, watermark, text",
        model="stable_diffusion",
        strength=0.6,
    ),
    "PS1 Game": _StylePrompt(
        prompt=(
            "sony playstation 1 era 3d character render, low-poly faceted geometry, "
            "vertex color shading, aliased edges, 32-bit texture resolution, "
            "dithered shadows, fixed camera angle, retro video game aesthetic, "
            "early 3d graphics, ps1 jitter effect, 480i scanlines"
        ),
        negative_prompt="photorealistic, high poly, smooth shading, ray tracing",
        model="stable_diffusion",
        strength=0.75,
    ),
    "Retro Anime": _StylePrompt(
        prompt=(
            "1990s retro anime cel-shaded portrait, hand-drawn lineart, "
            "vibrant flat color fills, visible ink outlines, slight paper texture, "
            "large expressive eyes, dramatic rim lighting, vaporwave sunset palette, "
            "studio gainax style, 35mm anime film grain, OVA quality"
        ),
        negative_prompt="3d render, photorealistic, blurry, low quality, western",
        model="stable_diffusion",
        strength=0.65,
    ),
}


def _get_prompt(style: str) -> _StylePrompt:
    prompt = _STYLE_MAP.get(style)
    if prompt is None:
        raise GenerationError(f"Unknown style: {style!r}")
    return prompt


async def generate_retro_avatar(
    image_url: str, 
    style: str, 
    status_callback: Callable[[str], Awaitable[None]] | None = None
) -> bytes:
    """Send image to AI Horde (free GPU cluster) and return result bytes.

    Raises ``GenerationError`` on failures.
    """
    prompt = _get_prompt(style)
    
    # We use the anonymous AI Horde key. 
    # Warning: Anonymous requests have the lowest priority and may take several minutes.
    headers = {
        "apikey": "0000000000",
        "Client-Agent": "PhotoVibesBot:1.0:unknown",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "prompt": prompt.prompt + " ### " + prompt.negative_prompt,
        "params": {
            "sampler_name": "k_euler_a",
            "cfg_scale": 7,
            "denoising_strength": prompt.strength,
            "steps": 20
        },
        "nsfw": False,
        "censor_nsfw": False,
        "trusted_workers": False,
        "models": [prompt.model],
        "source_image": image_url,
        "source_processing": "img2img"
    }

    if status_callback:
        await status_callback("Submitting to community GPU cluster (AI Horde)...")

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        # 1. Submit the job
        try:
            async with session.post(HORDE_API_URL, headers=headers, json=payload) as resp:
                if resp.status != 202 and resp.status != 200:
                    text = await resp.text()
                    logger.error("Horde queue error %d: %s", resp.status, text)
                    raise GenerationError("Failed to queue generation request")
                
                data = await resp.json()
                job_id = data.get("id")
                if not job_id:
                    raise GenerationError("No job ID returned from AI Horde")
        except aiohttp.ClientError as exc:
            raise GenerationError("Network error contacting AI Horde API") from exc

        # 2. Poll for completion
        polls = 0
        while True:
            await asyncio.sleep(5)
            polls += 1
            
            try:
                async with session.get(f"{HORDE_STATUS_URL}{job_id}", headers=headers) as resp:
                    if resp.status != 200:
                        continue
                    
                    status = await resp.json()
                    
                    if status.get("faulted"):
                        logger.error("Horde job faulted.")
                        raise GenerationError("Generation failed on community cluster")
                        
                    if status.get("done"):
                        generations = status.get("generations", [])
                        if not generations:
                            raise GenerationError("Job succeeded but no image returned")
                            
                        img_url = generations[0].get("img")
                        if not img_url:
                            raise GenerationError("No image URL in the result")
                            
                        # Download the final image
                        if status_callback:
                            await status_callback("Image ready! Downloading...")
                            
                        async with session.get(img_url) as img_resp:
                            if img_resp.status != 200:
                                raise GenerationError("Failed to download generated image")
                            return await img_resp.read()
                    
                    # Update status periodically (every ~15 seconds to avoid spamming Telegram)
                    if status_callback and polls % 3 == 0:
                        wait_time = status.get("wait_time", 0)
                        queue_pos = status.get("queue_position", 0)
                        msg = f"Waiting for free GPU...\nQueue position: {queue_pos}\nEstimated time: {wait_time}s"
                        await status_callback(msg)
                        
            except aiohttp.ClientError as exc:
                logger.warning("Polling error: %s", exc)
