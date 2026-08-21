"""Voice routes — audio upload and transcription."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.speech.speech_to_text import transcribe_audio, is_stt_configured, STTError
from app.orchestration.pipeline import run_pipeline
from app.rag.vector_store import is_index_ready

router = APIRouter(prefix="/api", tags=["voice"])


@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    """Transcribe uploaded audio file using Sarvam AI."""
    if not is_stt_configured():
        raise HTTPException(
            400,
            "Speech-to-text not configured. Set SARVAM_API_KEY in your .env file. "
            "Get a free key at https://dashboard.sarvam.ai"
        )

    content_type = file.content_type or "audio/wav"
    audio_bytes = await file.read()

    try:
        result = transcribe_audio(audio_bytes, file.filename or "audio.wav", content_type)
        # If we're just using the sync version, await it properly
        if hasattr(result, '__await__'):
            result = await result
        return result
    except STTError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Transcription failed: {str(e)}")


@router.post("/voice-pipeline")
async def voice_pipeline(file: UploadFile = File(...)):
    """Full voice pipeline: transcribe audio then run RAG."""
    if not is_stt_configured():
        raise HTTPException(400, "Speech-to-text not configured. Set SARVAM_API_KEY in .env")

    if not is_index_ready():
        raise HTTPException(503, "Vector index not loaded. Run build_index.py first.")

    audio_bytes = await file.read()
    content_type = file.content_type or "audio/wav"

    try:
        stt_result = await transcribe_audio(audio_bytes, file.filename or "audio.wav", content_type)
        transcript = stt_result["text"]
        stt_ms = stt_result["duration_ms"]

        pipeline_result = await run_pipeline(transcript, stt_ms=stt_ms)
        pipeline_result["transcript"] = transcript
        pipeline_result["latency"]["total_ms"] = round(pipeline_result["latency"]["total_ms"] + stt_ms, 2)
        return pipeline_result

    except STTError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Voice pipeline failed: {str(e)}")
