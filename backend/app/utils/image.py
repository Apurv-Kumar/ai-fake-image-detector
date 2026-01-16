import base64
import httpx
from io import BytesIO
from PIL import Image
from typing import Optional, Tuple


async def fetch_image_from_url(url: str, timeout: float = 30.0) -> bytes:
    """
    Fetch image bytes from a URL.

    Args:
        url: The URL of the image to fetch
        timeout: Request timeout in seconds

    Returns:
        Image bytes

    Raises:
        ValueError: If the URL is invalid or image cannot be fetched
    """
    headers = {
        "User-Agent": "AI-Fake-Image-Detector/1.0 (https://github.com/ai-fake-detector)"
    }
    async with httpx.AsyncClient(headers=headers) as client:
        try:
            response = await client.get(url, timeout=timeout, follow_redirects=True)
            response.raise_for_status()
            return response.content
        except httpx.HTTPError as e:
            raise ValueError(f"Failed to fetch image from URL: {e}")


def decode_base64_image(base64_string: str) -> bytes:
    """
    Decode a base64 encoded image string.

    Args:
        base64_string: Base64 encoded image, optionally with data URI prefix

    Returns:
        Image bytes

    Raises:
        ValueError: If the base64 string is invalid
    """
    try:
        # Remove data URI prefix if present
        if "," in base64_string:
            base64_string = base64_string.split(",", 1)[1]
        return base64.b64decode(base64_string)
    except Exception as e:
        raise ValueError(f"Invalid base64 image data: {e}")


def validate_image(image_bytes: bytes) -> Tuple[str, int, int]:
    """
    Validate that bytes represent a valid image and return metadata.

    Args:
        image_bytes: Raw image bytes

    Returns:
        Tuple of (format, width, height)

    Raises:
        ValueError: If the bytes are not a valid image
    """
    try:
        img = Image.open(BytesIO(image_bytes))
        img.verify()
        # Re-open after verify (verify closes the file)
        img = Image.open(BytesIO(image_bytes))
        return img.format or "UNKNOWN", img.width, img.height
    except Exception as e:
        raise ValueError(f"Invalid image data: {e}")


def encode_image_to_base64(image_bytes: bytes) -> str:
    """
    Encode image bytes to base64 string.

    Args:
        image_bytes: Raw image bytes

    Returns:
        Base64 encoded string
    """
    return base64.b64encode(image_bytes).decode("utf-8")


async def get_image_bytes(
    image_url: Optional[str] = None,
    image_base64: Optional[str] = None
) -> bytes:
    """
    Get image bytes from either URL or base64 string.

    Args:
        image_url: URL of the image
        image_base64: Base64 encoded image

    Returns:
        Image bytes

    Raises:
        ValueError: If neither or both sources are provided
    """
    if image_url:
        return await fetch_image_from_url(image_url)
    elif image_base64:
        return decode_base64_image(image_base64)
    else:
        raise ValueError("Either image_url or image_base64 must be provided")
