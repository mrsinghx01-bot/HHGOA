"""
Speech-to-Text — Sarvam AI integration with Web Speech API fallback support.
"""
import asyncio
import time
import logging
import httpx
from app.config import SARVAM_API_KEY, SARVAM_STT_URL, SARVAM_LANGUAGE, SARVAM_MODEL, MAX_AUDIO_SIZE_MB

logger = logging.getLogger("voxrag.speech")

# Allowed audio MIME types
ALLOWED_AUDIO_TYPES = {
    "audio/wav", "audio/wave", "audio/x-wav",
    "audio/webm", "audio/ogg", "audio/mpeg",
    "audio/mp3", "audio/mp4", "audio/flac",
    "application/octet-stream",  # fallback for browser recordings
}


class STTError(Exception):
    """Speech-to-text error."""
    pass


async def transcribe_audio(audio_bytes: bytes, filename: str = "audio.wav",
                           content_type: str = "audio/wav") -> dict:
    """
    Transcribe audio using Sarvam AI Speech-to-Text API.

    Returns:
        {"text": "...", "duration_ms": ..., "provider": "sarvam"}
    """
    start = time.perf_counter()

    # Validate audio size
    max_bytes = MAX_AUDIO_SIZE_MB * 1024 * 1024
    if len(audio_bytes) > max_bytes:
        raise STTError(f"Audio file too large: {len(audio_bytes)} bytes (max {max_bytes})")

    if len(audio_bytes) < 100:
        raise STTError("Audio file is too small or empty")

    # Check if Sarvam API is configured
    if not SARVAM_API_KEY:
        raise STTError(
            "Sarvam API key not configured. Set SARVAM_API_KEY in your .env file. "
            "Get a free key at https://dashboard.sarvam.ai"
        )

    max_attempts = 3
    backoff = 1.0

    for attempt in range(1, max_attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Determine file extension from content type
                ext = "wav"
                if "webm" in content_type:
                    ext = "webm"
                elif "ogg" in content_type:
                    ext = "ogg"
                elif "mp3" in content_type or "mpeg" in content_type:
                    ext = "mp3"
                elif "flac" in content_type:
                    ext = "flac"

                fname = f"audio.{ext}"

                files = {
                    "file": (fname, audio_bytes, content_type),
                }
                data = {
                    "language_code": SARVAM_LANGUAGE,
                    "model": SARVAM_MODEL,
                }

                response = await client.post(
                    SARVAM_STT_URL,
                    headers={
                        "api-subscription-key": SARVAM_API_KEY,
                    },
                    files=files,
                    data=data,
                )

                elapsed_ms = (time.perf_counter() - start) * 1000

                if response.status_code == 200:
                    result = response.json()
                    transcript = result.get("transcript", "")

                    if not transcript:
                        raise STTError("No transcript returned from Sarvam API. The audio may be unclear.")

                    logger.info(f"Sarvam STT: '{transcript[:80]}...' ({elapsed_ms:.0f}ms)")

                    return {
                        "text": transcript,
                        "duration_ms": round(elapsed_ms, 2),
                        "provider": "sarvam",
                        "language": SARVAM_LANGUAGE,
                    }

                # Check if error is transient
                is_transient = response.status_code == 429 or (500 <= response.status_code < 600)
                error_detail = response.text[:500]
                logger.warning(
                    f"Sarvam STT request failed with status {response.status_code} (attempt {attempt}/{max_attempts}): {error_detail}"
                )

                if not is_transient or attempt == max_attempts:
                    raise STTError(f"Sarvam API error ({response.status_code}): {error_detail}")

        except (httpx.TimeoutException, httpx.ConnectError, httpx.RequestError) as e:
            logger.warning(f"Sarvam STT network error on attempt {attempt}/{max_attempts}: {e}")
            if attempt == max_attempts:
                raise STTError(f"Sarvam API network error: {str(e)}")
        
        # Backoff before next attempt
        if attempt < max_attempts:
            await asyncio.sleep(backoff)


def is_stt_configured() -> bool:
    """Check if Sarvam STT is configured."""
    return bool(SARVAM_API_KEY)
