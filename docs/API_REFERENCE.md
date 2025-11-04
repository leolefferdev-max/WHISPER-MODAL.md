# API Reference

Complete API documentation for WHISPER-MODAL platform.

## Python API

### Whisper Transcription

#### `WhisperTranscriber`

GPU-accelerated Whisper transcriber class.

```python
from src.whisper_modal import WhisperTranscriber

transcriber = WhisperTranscriber()
```

**Methods:**

##### `transcribe_segment(audio_bytes, language=None, segment_id=0)`

Transcribe a single audio segment.

**Parameters:**
- `audio_bytes` (bytes): Audio data
- `language` (str, optional): Language code (e.g., 'en', 'es'). Auto-detect if None.
- `segment_id` (int): Segment identifier for tracking

**Returns:**
- Dict with keys:
  - `text` (str): Transcribed text
  - `language` (str): Detected/specified language
  - `segments` (list): Timestamped segments
  - `processing_time` (float): Processing time in seconds
  - `success` (bool): Whether transcription succeeded

**Example:**
```python
with open('audio.mp3', 'rb') as f:
    audio_bytes = f.read()

result = transcriber.transcribe_segment.remote(audio_bytes, language='en')
print(result['text'])
```

---

#### `split_audio_into_segments(audio_bytes, segment_duration=60)`

Split audio file into smaller segments for parallel processing.

**Parameters:**
- `audio_bytes` (bytes): Original audio file bytes
- `segment_duration` (int): Duration of each segment in seconds (default: 60)

**Returns:**
- List[bytes]: List of audio segment bytes

**Example:**
```python
from src.whisper_modal import split_audio_into_segments

with open('long_podcast.mp3', 'rb') as f:
    audio_bytes = f.read()

segments = split_audio_into_segments.remote(audio_bytes, segment_duration=60)
print(f"Created {len(segments)} segments")
```

---

### Content Atomization

#### `atomize_content(transcript, platforms=None, language='en', tone='professional')`

Generate content for multiple platforms in parallel.

**Parameters:**
- `transcript` (str): Full transcript text
- `platforms` (List[str], optional): Target platforms. None = all platforms
  - Options: `['twitter', 'linkedin', 'youtube', 'tiktok', 'instagram', 'threads', 'blog']`
- `language` (str): Target language code (default: 'en')
- `tone` (str): Content tone (default: 'professional')
  - Options: `'professional'`, `'casual'`, `'energetic'`

**Returns:**
- Dict[str, AtomizedContent]: Platform name → Generated content

**Example:**
```python
from src.content_atomizer import atomize_content

transcript = "Your audio transcript here..."

content = atomize_content.remote(
    transcript=transcript,
    platforms=['twitter', 'linkedin'],
    language='en',
    tone='professional'
)

for platform, content_obj in content.items():
    print(f"{platform}: {content_obj.content}")
```

---

#### `extract_key_moments(transcript, num_moments=5)`

Extract key moments/highlights from transcript.

**Parameters:**
- `transcript` (str): Full transcript with timestamps
- `num_moments` (int): Number of key moments to extract (default: 5)

**Returns:**
- List[Dict]: Key moments with:
  - `start_time` (str): Timestamp (e.g., "00:02:15")
  - `duration` (int): Duration in seconds
  - `title` (str): Catchy title for the moment
  - `reason` (str): Why it's engaging
  - `platform` (str): Best platform for this clip

**Example:**
```python
from src.content_atomizer import extract_key_moments

transcript = """
[00:00:00] Introduction...
[00:02:15] Mind-blowing insight...
"""

moments = extract_key_moments.remote(transcript, num_moments=3)

for moment in moments:
    print(f"{moment['title']} at {moment['start_time']}")
```

---

### Data Classes

#### `ContentPlatform`

Enum of supported platforms.

```python
from src.content_atomizer import ContentPlatform

ContentPlatform.TWITTER     # "twitter"
ContentPlatform.LINKEDIN    # "linkedin"
ContentPlatform.YOUTUBE     # "youtube"
ContentPlatform.TIKTOK      # "tiktok"
ContentPlatform.INSTAGRAM   # "instagram"
ContentPlatform.THREADS     # "threads"
ContentPlatform.BLOG        # "blog"
```

---

#### `AtomizedContent`

Container for generated content.

**Attributes:**
- `platform` (ContentPlatform): Target platform
- `content` (str): Generated content text
- `metadata` (Dict): Generation metadata
- `character_count` (int): Length of content
- `estimated_engagement` (str): Engagement estimate

---

## REST API

### Base URL

```
http://localhost:8000
```

### Endpoints

#### `POST /transcribe`

Upload audio/video file for transcription and content generation.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`

**Parameters:**
- `file` (file, required): Audio/video file (MP3, WAV, MP4, etc.)
- `language` (string, optional): Language code (e.g., 'en', 'es')
- `platforms` (string, optional): Comma-separated platforms (e.g., 'twitter,linkedin')
- `tone` (string, optional): Content tone ('professional', 'casual', 'energetic')
- `generate_content` (boolean, optional): Generate social media content (default: true)

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "transcript": "Full transcribed text...",
  "language": "en",
  "processing_time": 45.23,
  "content": {
    "twitter": {
      "content": "Thread content...",
      "character_count": 1234,
      "estimated_engagement": "high",
      "metadata": {...}
    },
    "linkedin": {...}
  },
  "key_moments": [
    {
      "title": "Key Insight",
      "start_time": "00:02:15",
      "duration": 45,
      "platform": "TikTok",
      "reason": "Engaging moment"
    }
  ],
  "stats": {
    "total_time": 46.5,
    "transcription_time": 44.2,
    "num_segments": 12,
    "transcript_length": 5432,
    "estimated_cost": 0.075
  }
}
```

**Example (cURL):**
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@podcast.mp3" \
  -F "language=en" \
  -F "platforms=twitter,linkedin" \
  -F "tone=professional"
```

**Example (Python):**
```python
import requests

with open('podcast.mp3', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/transcribe',
        files={'file': f},
        data={
            'language': 'en',
            'platforms': 'twitter,linkedin',
            'tone': 'professional'
        }
    )

result = response.json()
print(result['transcript'])
```

**Example (JavaScript):**
```javascript
const formData = new FormData();
formData.append('file', audioFile);
formData.append('language', 'en');
formData.append('platforms', 'twitter,linkedin');

const response = await fetch('http://localhost:8000/transcribe', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result.transcript);
```

---

#### `GET /jobs/{job_id}`

Get status of a transcription job.

**Request:**
- Method: `GET`
- Path: `/jobs/{job_id}`

**Response:**
```json
{
  "status": "completed",
  "filename": "podcast.mp3",
  "created_at": "2025-01-15T10:30:00Z",
  "completed_at": "2025-01-15T10:31:15Z",
  "progress": 100
}
```

---

#### `GET /languages`

Get list of supported languages.

**Response:**
```json
{
  "languages": [
    {"code": "en", "name": "English"},
    {"code": "es", "name": "Spanish"},
    {"code": "fr", "name": "French"}
  ]
}
```

---

#### `GET /platforms`

Get list of supported platforms.

**Response:**
```json
{
  "platforms": [
    {"id": "twitter", "name": "Twitter/X", "max_length": 280},
    {"id": "linkedin", "name": "LinkedIn", "max_length": 3000}
  ]
}
```

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message description"
}
```

### Common Error Codes

| Status Code | Description |
|------------|-------------|
| 400 | Bad Request (invalid parameters) |
| 404 | Job not found |
| 413 | File too large (max 500MB) |
| 500 | Internal server error |

### Example Error Handling

```python
try:
    response = requests.post(url, files=files, data=data)
    response.raise_for_status()
    result = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 400:
        print("Invalid request:", e.response.json()['detail'])
    elif e.response.status_code == 413:
        print("File too large")
    else:
        print("Error:", e)
```

---

## Rate Limits

**Development:**
- No rate limits

**Production (recommended):**
- 100 requests/minute per API key
- 1000 requests/hour per API key

---

## Authentication

Currently, the API runs locally without authentication.

For production deployment, implement:
- API key authentication
- JWT tokens
- Rate limiting per key

Example with API key:
```python
headers = {'X-API-Key': 'your-api-key'}
response = requests.post(url, headers=headers, files=files)
```

---

## SDK Examples

### Full Workflow Example

```python
from src.whisper_modal import split_audio_into_segments, WhisperTranscriber
from src.content_atomizer import atomize_content, extract_key_moments

# 1. Load audio
with open('podcast.mp3', 'rb') as f:
    audio_bytes = f.read()

# 2. Split into segments
segments = split_audio_into_segments.remote(audio_bytes)

# 3. Transcribe in parallel
transcriber = WhisperTranscriber()
results = list(transcriber.transcribe_segment.map(
    [(seg, 'en', i) for i, seg in enumerate(segments)]
))

# 4. Combine transcript
transcript = " ".join([r['text'] for r in results if r['success']])

# 5. Generate content
content = atomize_content.remote(transcript, platforms=['twitter', 'linkedin'])

# 6. Extract clips
moments = extract_key_moments.remote(transcript, num_moments=5)

# 7. Use results
for platform, content_obj in content.items():
    print(f"\n{platform}:")
    print(content_obj.content)

for moment in moments:
    print(f"\nClip: {moment['title']} at {moment['start_time']}")
```

---

## Modal Deployment

### Deploy Functions

```bash
# Deploy all apps
modal deploy src/whisper_modal.py
modal deploy src/content_atomizer.py
```

### Invoke Remotely

```python
import modal

# Lookup deployed app
app = modal.App.lookup("whisper-modal-atomizer")

# Get function reference
transcribe = app.function_lookup("main")

# Invoke
result = transcribe.remote(audio_file="test.mp3", language="en")
```

---

## Environment Variables

### Required

- `ANTHROPIC_API_KEY`: Claude API key for content generation

### Optional

- `MODAL_TOKEN_ID`: Modal authentication token ID
- `MODAL_TOKEN_SECRET`: Modal authentication token secret
- `API_HOST`: API host (default: 0.0.0.0)
- `API_PORT`: API port (default: 8000)

---

## Support

For API questions:
- 📚 Check [Quick Start Guide](./QUICK_START.md)
- 💬 Open a GitHub Discussion
- 🐛 Report issues on GitHub

---

**Last updated: 2025-01-15**
