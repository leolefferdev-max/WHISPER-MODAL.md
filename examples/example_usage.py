"""
Example usage of WHISPER-MODAL platform
Demonstrates how to use the platform for various use cases
"""

import modal
from pathlib import Path


def example_1_basic_transcription():
    """
    Example 1: Basic audio transcription
    Upload an audio file and get a transcript
    """
    print("=" * 60)
    print("EXAMPLE 1: Basic Transcription")
    print("=" * 60)

    # Import the Whisper Modal app
    from src.whisper_modal import split_audio_into_segments, WhisperTranscriber

    # Read your audio file
    audio_path = "examples/sample_podcast.mp3"  # Replace with your file

    with open(audio_path, 'rb') as f:
        audio_bytes = f.read()

    # Split into segments
    segments = split_audio_into_segments.remote(audio_bytes)

    # Transcribe in parallel
    transcriber = WhisperTranscriber()
    results = list(transcriber.transcribe_segment.map(
        [(seg, None, i) for i, seg in enumerate(segments)]
    ))

    # Combine results
    successful_results = [r for r in results if r.get("success")]
    successful_results.sort(key=lambda x: x["segment_id"])
    transcript = " ".join([r["text"].strip() for r in successful_results])

    print(f"\n✅ Transcript ({len(transcript)} chars):\n")
    print(transcript[:500] + "...")

    return transcript


def example_2_multilingual_transcription():
    """
    Example 2: Multi-language transcription
    Transcribe audio in multiple languages simultaneously
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Multi-Language Transcription")
    print("=" * 60)

    from src.whisper_modal import WhisperTranscriber

    audio_path = "examples/sample_spanish.mp3"  # Replace with your file

    with open(audio_path, 'rb') as f:
        audio_bytes = f.read()

    # Transcribe in different languages
    languages = ['es', 'en', 'fr']  # Spanish, English, French

    transcriber = WhisperTranscriber()

    print(f"\n🌍 Transcribing in {len(languages)} languages...")

    # Process all languages in parallel
    results = list(transcriber.transcribe_segment.map(
        [(audio_bytes, lang, i) for i, lang in enumerate(languages)]
    ))

    for lang, result in zip(languages, results):
        if result.get("success"):
            print(f"\n[{lang.upper()}]: {result['text'][:200]}...")


def example_3_content_atomization():
    """
    Example 3: Full content atomization
    Transcribe + generate content for all social platforms
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Content Atomization")
    print("=" * 60)

    from src.whisper_modal import split_audio_into_segments, WhisperTranscriber
    from src.content_atomizer import atomize_content

    audio_path = "examples/sample_interview.mp3"  # Replace with your file

    with open(audio_path, 'rb') as f:
        audio_bytes = f.read()

    # Step 1: Transcribe
    print("\n🎙️  Step 1: Transcribing audio...")
    segments = split_audio_into_segments.remote(audio_bytes)
    transcriber = WhisperTranscriber()
    results = list(transcriber.transcribe_segment.map(
        [(seg, None, i) for i, seg in enumerate(segments)]
    ))

    successful_results = [r for r in results if r.get("success")]
    successful_results.sort(key=lambda x: x["segment_id"])
    transcript = " ".join([r["text"].strip() for r in successful_results])

    print(f"✅ Transcript complete: {len(transcript)} characters")

    # Step 2: Generate content for platforms
    print("\n🎨 Step 2: Generating content for all platforms...")

    content_map = atomize_content.remote(
        transcript=transcript,
        platforms=['twitter', 'linkedin', 'youtube'],
        language='en',
        tone='professional'
    )

    # Display generated content
    for platform, content in content_map.items():
        print(f"\n{'=' * 60}")
        print(f"📱 {platform.upper()}")
        print(f"{'=' * 60}")
        print(content.content[:300] + "...")


def example_4_key_moments_extraction():
    """
    Example 4: Extract key moments for clips
    Find the most engaging segments for short-form content
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Key Moments Extraction")
    print("=" * 60)

    from src.content_atomizer import extract_key_moments

    # Sample transcript (replace with real one)
    transcript = """
    [00:00:00] Welcome everyone to today's podcast about AI innovations.
    [00:02:15] The most surprising thing about GPT-4 was not its capabilities,
    but how quickly it became mainstream...
    [00:05:30] Let me share a controversial opinion: most companies are using
    AI wrong...
    """

    print("\n🎬 Extracting key moments...")

    moments = extract_key_moments.remote(transcript, num_moments=3)

    for i, moment in enumerate(moments, 1):
        print(f"\n{i}. {moment.get('title', 'Untitled')}")
        print(f"   ⏰ {moment.get('start_time')} ({moment.get('duration')}s)")
        print(f"   📱 Best for: {moment.get('platform')}")
        print(f"   💡 Why: {moment.get('reason')}")


def example_5_api_usage():
    """
    Example 5: Using the FastAPI endpoint
    Upload via HTTP API
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 5: API Usage")
    print("=" * 60)

    import requests

    # Make sure the API is running (python src/api.py or modal serve src/api.py)
    api_url = "http://localhost:8000"

    # Upload file
    files = {
        'file': open('examples/sample_audio.mp3', 'rb')
    }

    data = {
        'language': 'en',
        'platforms': 'twitter,linkedin',
        'tone': 'professional',
        'generate_content': True
    }

    print(f"\n📤 Uploading to {api_url}/transcribe...")

    response = requests.post(
        f"{api_url}/transcribe",
        files=files,
        data=data
    )

    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Success!")
        print(f"Job ID: {result['job_id']}")
        print(f"Transcript: {result['transcript'][:200]}...")
        print(f"Processing time: {result['processing_time']:.2f}s")
        print(f"Platforms generated: {list(result['content'].keys())}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║         WHISPER-MODAL Platform Examples                 ║
    ║     AI Content Atomizer - Usage Demonstrations          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

    # Run examples
    # Uncomment the ones you want to try:

    # example_1_basic_transcription()
    # example_2_multilingual_transcription()
    # example_3_content_atomization()
    # example_4_key_moments_extraction()
    # example_5_api_usage()

    print("""
    \n📚 More examples:
    - See docs/tutorials/ for detailed guides
    - Check examples/ folder for more sample files
    - Visit docs/api_reference.md for full API documentation

    🚀 Ready to deploy? Run: modal deploy src/whisper_modal.py
    """)
