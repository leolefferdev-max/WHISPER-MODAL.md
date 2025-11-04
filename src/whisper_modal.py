"""
WHISPER-MODAL: AI Content Atomizer Platform
Main Modal application for parallel audio transcription using Whisper
"""

import modal
from pathlib import Path
from typing import List, Dict, Tuple
import io

# Create Modal app
app = modal.App("whisper-modal-atomizer")

# Define the Modal image with all dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install(
        "openai-whisper",
        "torch",
        "torchaudio",
        "ffmpeg-python",
    )
)

# Create a volume for model caching
volume = modal.Volume.from_name("whisper-model-cache", create_if_missing=True)

# GPU configuration - using A10G for cost-effectiveness
GPU_CONFIG = modal.gpu.A10G()

# Define the Whisper model class
@app.cls(
    gpu=GPU_CONFIG,
    image=image,
    volumes={"/cache": volume},
    timeout=600,  # 10 minutes max per transcription
)
class WhisperTranscriber:
    """
    Serverless Whisper transcriber that runs on Modal GPUs
    Supports parallel processing and multiple languages
    """

    @modal.enter()
    def load_model(self):
        """Load Whisper model when container starts"""
        import whisper
        import torch

        print("🚀 Loading Whisper Large V3 model...")

        # Use cached model if available
        self.model = whisper.load_model(
            "large-v3",
            device="cuda" if torch.cuda.is_available() else "cpu",
            download_root="/cache"
        )

        print("✅ Model loaded successfully!")

    @modal.method()
    def transcribe_segment(
        self,
        audio_bytes: bytes,
        language: str = None,
        segment_id: int = 0
    ) -> Dict:
        """
        Transcribe a single audio segment

        Args:
            audio_bytes: Audio data in bytes
            language: Target language code (None for auto-detect)
            segment_id: Segment identifier for tracking

        Returns:
            Dictionary with transcription results
        """
        import tempfile
        import time

        start_time = time.time()

        # Save bytes to temporary file
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_path = tmp_file.name

        try:
            # Transcribe with Whisper
            result = self.model.transcribe(
                tmp_path,
                language=language,
                task="transcribe",
                fp16=True,  # Use FP16 for faster inference on GPU
                verbose=False
            )

            processing_time = time.time() - start_time

            return {
                "segment_id": segment_id,
                "text": result["text"],
                "language": result.get("language", language),
                "segments": result["segments"],
                "processing_time": processing_time,
                "success": True
            }

        except Exception as e:
            return {
                "segment_id": segment_id,
                "error": str(e),
                "success": False
            }


@app.function(
    image=image,
    timeout=300,
)
def split_audio_into_segments(
    audio_bytes: bytes,
    segment_duration: int = 60  # 60 second segments
) -> List[bytes]:
    """
    Split audio file into smaller segments for parallel processing

    Args:
        audio_bytes: Original audio file bytes
        segment_duration: Duration of each segment in seconds

    Returns:
        List of audio segment bytes
    """
    import ffmpeg
    import tempfile
    import subprocess

    segments = []

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as input_file:
        input_file.write(audio_bytes)
        input_path = input_file.name

    try:
        # Get audio duration
        probe = ffmpeg.probe(input_path)
        duration = float(probe['format']['duration'])

        print(f"📊 Audio duration: {duration:.2f} seconds")
        print(f"🔪 Splitting into {segment_duration}s segments...")

        # Split audio into segments
        num_segments = int(duration / segment_duration) + 1

        for i in range(num_segments):
            start_time = i * segment_duration

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as segment_file:
                segment_path = segment_file.name

            # Use ffmpeg to extract segment
            (
                ffmpeg
                .input(input_path, ss=start_time, t=segment_duration)
                .output(segment_path, acodec='libmp3lame', audio_bitrate='128k')
                .overwrite_output()
                .run(quiet=True)
            )

            # Read segment bytes
            with open(segment_path, 'rb') as f:
                segment_bytes = f.read()
                if len(segment_bytes) > 0:
                    segments.append(segment_bytes)

        print(f"✅ Created {len(segments)} segments")
        return segments

    except Exception as e:
        print(f"❌ Error splitting audio: {e}")
        raise


@app.local_entrypoint()
def main(audio_file: str, language: str = None):
    """
    Main entry point for transcribing audio files

    Usage:
        modal run src/whisper_modal.py --audio-file path/to/audio.mp3 --language en
    """
    import time

    print(f"🎙️  WHISPER-MODAL Content Atomizer")
    print(f"📁 Processing: {audio_file}")
    print(f"🌍 Language: {language or 'auto-detect'}")
    print("-" * 60)

    # Read audio file
    with open(audio_file, 'rb') as f:
        audio_bytes = f.read()

    print(f"📦 Audio size: {len(audio_bytes) / 1024 / 1024:.2f} MB")

    # Split audio into segments
    start_time = time.time()
    segments = split_audio_into_segments.remote(audio_bytes)
    split_time = time.time() - start_time

    print(f"⏱️  Split time: {split_time:.2f}s")
    print(f"🚀 Starting parallel transcription on {len(segments)} GPU containers...")

    # Parallel transcription using Modal's .map()
    transcriber = WhisperTranscriber()

    start_transcribe = time.time()
    results = list(transcriber.transcribe_segment.map(
        [(seg, language, i) for i, seg in enumerate(segments)]
    ))
    transcribe_time = time.time() - start_transcribe

    # Combine results
    successful_results = [r for r in results if r.get("success")]
    failed_results = [r for r in results if not r.get("success")]

    if failed_results:
        print(f"⚠️  {len(failed_results)} segments failed")

    # Sort by segment_id and combine text
    successful_results.sort(key=lambda x: x["segment_id"])
    full_transcript = " ".join([r["text"].strip() for r in successful_results])

    total_time = time.time() - start_time

    # Print results
    print("-" * 60)
    print("✅ TRANSCRIPTION COMPLETE")
    print(f"⏱️  Total time: {total_time:.2f}s")
    print(f"⚡ Transcription time: {transcribe_time:.2f}s")
    print(f"🎯 Segments processed: {len(successful_results)}/{len(segments)}")
    print(f"💬 Transcript length: {len(full_transcript)} characters")
    print("-" * 60)
    print("\n📝 TRANSCRIPT:\n")
    print(full_transcript)
    print("\n" + "-" * 60)

    # Calculate cost estimate (rough)
    gpu_minutes = transcribe_time / 60
    estimated_cost = gpu_minutes * 0.15  # ~$0.15/min for A10G
    print(f"💰 Estimated cost: ${estimated_cost:.4f}")

    return {
        "transcript": full_transcript,
        "segments": successful_results,
        "stats": {
            "total_time": total_time,
            "transcribe_time": transcribe_time,
            "num_segments": len(segments),
            "estimated_cost": estimated_cost
        }
    }
