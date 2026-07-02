"""
Image Generation Service.
Generates images from text prompts via OpenAI Images API (gpt-image-1 / DALL-E).
"""

import base64
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import aiofiles
import aiohttp

from config import (
    DATA_DIR,
    DALLE_DEFAULT_QUALITY,
    DALLE_DEFAULT_SIZE,
    DALLE_DEFAULT_STYLE,
    DALLE_MODEL,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
)
from utils.logging import logger


GENERATED_IMAGES_DIR = DATA_DIR / "generated_images"
GENERATED_IMAGES_DIR.mkdir(exist_ok=True)

STRONG_GENERATION_KEYWORDS = [
    "нарисуй", "сгенерируй изображение", "создай картинку", "сделай изображение",
    "покажи как выглядит", "визуализируй", "нарисовать", "создать изображение",
    "generate image", "draw", "create picture", "create image", "create an image",
    "make image", "show me what",
    "сгенерируй картинку", "создай изображение", "сделай картинку",
]


async def prepare_image_prompt(text: str) -> str:
    """Convert user text into an English prompt suitable for image generation."""
    from services.openai_client import openai_client

    prompt = (
        "Преобразуй запрос пользователя в детальный промпт для генерации изображения "
        "на английском языке. Верни ТОЛЬКО промпт, без пояснений.\n\n"
        f"Запрос: {text}"
    )

    try:
        result = await openai_client.generate_text_response(
            [{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        cleaned = result.strip().strip('"').strip("'")
        if cleaned:
            return cleaned
    except Exception as e:
        logger.warning(f"Failed to prepare image prompt, using original text: {e}")

    return text


async def detect_image_generation_intent(
    text: str,
    conversation_history: list = None,
) -> Dict[str, Any]:
    """
    Detect if user wants to generate an image using GPT.
    Used outside vision mode for automatic detection.
    """
    from services.openai_client import openai_client

    text_lower = text.lower()
    has_strong_keyword = any(keyword in text_lower for keyword in STRONG_GENERATION_KEYWORDS)

    detection_prompt = f"""Определи, хочет ли пользователь сгенерировать изображение.

Пользовательский запрос: "{text}"

Если пользователь просит нарисовать, создать или сгенерировать изображение — это запрос на генерацию.

Ответь СТРОГО в формате JSON:
{{
    "needs_generation": true/false,
    "prompt": "улучшенный промпт для генерации на английском (если needs_generation=true)",
    "confidence": 0.0-1.0
}}
"""

    try:
        response = await openai_client.generate_text_response(
            [{"role": "user", "content": detection_prompt}],
            temperature=0.3,
        )

        response_clean = response.strip()
        if response_clean.startswith("```"):
            lines = response_clean.split("\n")
            response_clean = "\n".join(lines[1:-1]) if len(lines) > 2 else response_clean

        result = json.loads(response_clean)

        if has_strong_keyword and not result.get("needs_generation"):
            result["needs_generation"] = True
            if not result.get("prompt"):
                result["prompt"] = await prepare_image_prompt(text)

        logger.info(
            "Image generation detection: "
            f"{result.get('needs_generation')} (confidence: {result.get('confidence', 0)})"
        )
        return result

    except Exception as e:
        logger.error(f"Error detecting image generation intent: {e}")

        if has_strong_keyword:
            return {
                "needs_generation": True,
                "prompt": await prepare_image_prompt(text),
                "confidence": 0.8,
            }

        return {"needs_generation": False, "confidence": 0.0}


def _build_generation_kwargs(
    prompt: str,
    size: str,
    quality: str,
    style: str,
) -> Dict[str, Any]:
    """Build API kwargs based on the configured model."""
    kwargs: Dict[str, Any] = {
        "model": DALLE_MODEL,
        "prompt": prompt,
        "n": 1,
        "size": size,
    }

    if DALLE_MODEL == "dall-e-3":
        kwargs["quality"] = quality
        kwargs["style"] = style

    return kwargs


async def _save_image_bytes(image_bytes: bytes) -> Path:
    """Save raw image bytes to the generated images directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = GENERATED_IMAGES_DIR / f"generated_{timestamp}.png"

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(image_bytes)

    logger.info(f"Image saved to: {filepath}")
    return filepath


async def download_image(url: str) -> Path:
    """Download image from URL and save to local file."""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status != 200:
                raise Exception(f"Failed to download image: {response.status}")
            image_bytes = await response.read()

    return await _save_image_bytes(image_bytes)


async def generate_image(
    prompt: str,
    size: str = DALLE_DEFAULT_SIZE,
    quality: str = DALLE_DEFAULT_QUALITY,
    style: str = DALLE_DEFAULT_STYLE,
) -> Dict[str, Any]:
    """
    Generate an image using the OpenAI Images API.

    Supports gpt-image-1 (base64 response) and dall-e-3 (URL response).
    """
    from services.openai_client import openai_client

    try:
        logger.info(f"Generating image with {DALLE_MODEL}: {prompt[:100]}...")

        kwargs = _build_generation_kwargs(prompt, size, quality, style)
        response = await openai_client.client.images.generate(**kwargs)

        image_data = response.data[0]
        revised_prompt = getattr(image_data, "revised_prompt", None) or prompt

        if getattr(image_data, "b64_json", None):
            image_path = await _save_image_bytes(base64.b64decode(image_data.b64_json))
        elif getattr(image_data, "url", None):
            image_path = await download_image(image_data.url)
        else:
            raise Exception("Image API returned neither b64_json nor url")

        logger.info(f"Image generated successfully: {image_path.name}")

        return {
            "image_path": image_path,
            "revised_prompt": revised_prompt,
            "url": getattr(image_data, "url", None),
            "original_prompt": prompt,
        }

    except Exception as e:
        logger.error(f"Error generating image: {e}")
        raise


async def generate_image_variations(
    image_path: Path,
    n: int = 1,
    size: str = DALLE_DEFAULT_SIZE,
) -> list:
    """Generate variations of an existing image (dall-e-2 only)."""
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
    api_url = f"{OPENAI_BASE_URL}/images/variations"

    data = aiohttp.FormData()
    data.add_field(
        "image",
        open(image_path, "rb"),
        filename=image_path.name,
        content_type="image/png",
    )
    data.add_field("n", str(n))
    data.add_field("size", size)

    async with aiohttp.ClientSession() as session:
        async with session.post(api_url, headers=headers, data=data) as response:
            if response.status != 200:
                error_text = await response.text()
                logger.error(f"Image variations API error: {error_text}")
                raise Exception(f"API error: {response.status}")

            result = await response.json()

    variation_paths = []
    for image_data in result["data"]:
        if image_data.get("b64_json"):
            path = await _save_image_bytes(base64.b64decode(image_data["b64_json"]))
        else:
            path = await download_image(image_data["url"])
        variation_paths.append(path)

    logger.info(f"Generated {len(variation_paths)} variations successfully")
    return variation_paths
