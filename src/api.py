"""
FastAPI backend for WHISPER-MODAL platform
Handles file uploads and orchestrates transcription + content generation
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import modal
import asyncio
from datetime import datetime

# Create FastAPI app
api = FastAPI(
    title="WHISPER-MODAL API",
    description="AI Content Atomizer Platform - Transform audio/video into social media assets",
    version="1.0.0"
)

# CORS middleware for web interface
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modal app references
whisper_app = modal.App.lookup("whisper-modal-atomizer", create_if_missing=False)
atomizer_app = modal.App.lookup("content-atomizer", create_if_missing=False)


class TranscriptionRequest(BaseModel):
    """Request model for transcription"""
    language: Optional[str] = None
    platforms: Optional[List[str]] = None
    tone: str = "professional"
    generate_content: bool = True


class TranscriptionResponse(BaseModel):
    """Response model for completed transcription"""
    job_id: str
    transcript: str
    language: str
    processing_time: float
    content: Optional[dict] = None
    key_moments: Optional[List[dict]] = None
    stats: dict


# In-memory job storage (use Redis/DB in production)
jobs = {}


@api.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "service": "WHISPER-MODAL API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@api.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    platforms: Optional[str] = Form(None),
    tone: str = Form("professional"),
    generate_content: bool = Form(True)
):
    """
    Upload audio/video file for transcription and content generation

    Args:
        file: Audio or video file (MP3, WAV, MP4, etc.)
        language: Target language code (None for auto-detect)
        platforms: Comma-separated list of platforms (twitter,linkedin,youtube)
        tone: Content tone (professional, casual, energetic)
        generate_content: Whether to generate social media content

    Returns:
        TranscriptionResponse with transcript and generated content
    """
    import uuid
    import time

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    # Check file size (max 500MB)
    content = await file.read()
    if len(content) > 500 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 500MB)")

    print(f"📁 Received file: {file.filename} ({len(content) / 1024 / 1024:.2f} MB)")

    # Parse platforms
    target_platforms = None
    if platforms:
        target_platforms = [p.strip() for p in platforms.split(',')]

    # Update job status
    jobs[job_id] = {
        "status": "processing",
        "filename": file.filename,
        "created_at": datetime.utcnow().isoformat(),
        "progress": 10
    }

    try:
        # Step 1: Transcribe with Whisper on Modal
        print(f"🎙️  Starting transcription for job {job_id}...")
        start_time = time.time()

        # Import Modal functions
        from src.whisper_modal import split_audio_into_segments, WhisperTranscriber

        # Split audio
        jobs[job_id]["progress"] = 20
        jobs[job_id]["status"] = "splitting_audio"

        segments = split_audio_into_segments.remote(content)

        # Transcribe in parallel
        jobs[job_id]["progress"] = 40
        jobs[job_id]["status"] = "transcribing"

        transcriber = WhisperTranscriber()
        results = list(transcriber.transcribe_segment.map(
            [(seg, language, i) for i, seg in enumerate(segments)]
        ))

        # Combine results
        successful_results = [r for r in results if r.get("success")]
        successful_results.sort(key=lambda x: x["segment_id"])
        transcript = " ".join([r["text"].strip() for r in successful_results])

        detected_language = successful_results[0]["language"] if successful_results else language

        transcription_time = time.time() - start_time

        print(f"✅ Transcription complete in {transcription_time:.2f}s")

        # Step 2: Generate content (if requested)
        atomized_content = None
        key_moments = None

        if generate_content:
            jobs[job_id]["progress"] = 70
            jobs[job_id]["status"] = "generating_content"

            print(f"🎨 Generating content for platforms...")

            from src.content_atomizer import atomize_content, extract_key_moments

            # Generate content in parallel
            content_results = atomize_content.remote(
                transcript,
                target_platforms,
                detected_language,
                tone
            )

            # Extract key moments
            moments_result = extract_key_moments.remote(transcript)

            # Convert AtomizedContent objects to dicts
            atomized_content = {
                platform: {
                    "content": content.content,
                    "character_count": content.character_count,
                    "estimated_engagement": content.estimated_engagement,
                    "metadata": content.metadata
                }
                for platform, content in content_results.items()
            }

            key_moments = moments_result

        total_time = time.time() - start_time

        # Update job status
        jobs[job_id]["progress"] = 100
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["completed_at"] = datetime.utcnow().isoformat()

        # Calculate stats
        stats = {
            "total_time": total_time,
            "transcription_time": transcription_time,
            "num_segments": len(segments),
            "transcript_length": len(transcript),
            "estimated_cost": (transcription_time / 60) * 0.15  # Rough estimate
        }

        print(f"🎉 Job {job_id} completed in {total_time:.2f}s")

        return TranscriptionResponse(
            job_id=job_id,
            transcript=transcript,
            language=detected_language,
            processing_time=total_time,
            content=atomized_content,
            key_moments=key_moments,
            stats=stats
        )

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)
        print(f"❌ Job {job_id} failed: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@api.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Get status of a transcription job"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    return jobs[job_id]


@api.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": [
            {"code": "en", "name": "English"},
            {"code": "es", "name": "Spanish"},
            {"code": "fr", "name": "French"},
            {"code": "de", "name": "German"},
            {"code": "it", "name": "Italian"},
            {"code": "pt", "name": "Portuguese"},
            {"code": "nl", "name": "Dutch"},
            {"code": "ru", "name": "Russian"},
            {"code": "zh", "name": "Chinese"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
            {"code": "ar", "name": "Arabic"},
            {"code": "hi", "name": "Hindi"},
            {"code": "tr", "name": "Turkish"},
            {"code": "pl", "name": "Polish"},
            {"code": "uk", "name": "Ukrainian"},
        ]
    }


@api.get("/platforms")
async def get_supported_platforms():
    """Get list of supported social media platforms"""
    return {
        "platforms": [
            {"id": "twitter", "name": "Twitter/X", "max_length": 280},
            {"id": "linkedin", "name": "LinkedIn", "max_length": 3000},
            {"id": "youtube", "name": "YouTube", "max_length": 5000},
            {"id": "tiktok", "name": "TikTok", "max_length": 2200},
            {"id": "instagram", "name": "Instagram", "max_length": 2200},
            {"id": "threads", "name": "Threads", "max_length": 500},
            {"id": "blog", "name": "Blog Article", "max_length": 50000},
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=8000)
