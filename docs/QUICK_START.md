# Quick Start Guide

Get started with WHISPER-MODAL in 5 minutes!

## Prerequisites

- Python 3.11+
- Modal account (free tier available)
- Anthropic API key (for content generation)

## Installation

### 1. Install Modal CLI

```bash
pip install modal
```

### 2. Authenticate with Modal

```bash
modal token new
```

This will open a browser window to authenticate.

### 3. Clone the Repository

```bash
git clone <your-repo-url>
cd WHISPER-MODAL.md
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up Secrets

Create your Anthropic API secret:

```bash
modal secret create anthropic-api-key ANTHROPIC_API_KEY=<your-api-key>
```

## Deploy to Modal

Run the deployment script:

```bash
./scripts/deploy.sh
```

Or deploy manually:

```bash
modal deploy src/whisper_modal.py
modal deploy src/content_atomizer.py
```

## Usage Examples

### Example 1: Basic Transcription

```bash
modal run src/whisper_modal.py --audio-file your_audio.mp3
```

### Example 2: Multi-Language Transcription

```bash
modal run src/whisper_modal.py \
  --audio-file your_audio.mp3 \
  --language es
```

### Example 3: Full Content Atomization

```python
# Run the example script
python examples/example_usage.py
```

### Example 4: Use the Web Interface

1. Start the API:
```bash
python src/api.py
```

2. Start the web frontend:
```bash
cd web
npm install
npm run dev
```

3. Open http://localhost:3000

## Testing

Try with a sample file:

```bash
# Download a sample audio
curl -o test.mp3 "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"

# Transcribe it
modal run src/whisper_modal.py --audio-file test.mp3
```

## Next Steps

- Read the [API Reference](./API_REFERENCE.md)
- Check out [Advanced Examples](../examples/)
- Learn about [Cost Optimization](./COST_OPTIMIZATION.md)
- Explore [Use Cases](./USE_CASES.md)

## Troubleshooting

### Modal Authentication Issues

```bash
# Re-authenticate
modal token new
```

### Missing Secrets

```bash
# List existing secrets
modal secret ls

# Create missing secret
modal secret create anthropic-api-key ANTHROPIC_API_KEY=sk-...
```

### GPU Quota Exceeded

If you hit GPU limits:
1. Check Modal dashboard for current usage
2. Upgrade to paid tier for higher limits
3. Use spot instances for cost savings

## Cost Estimates

| Audio Duration | Processing Time | Estimated Cost |
|---------------|-----------------|----------------|
| 5 minutes     | ~10 seconds     | $0.02-0.05     |
| 30 minutes    | ~30 seconds     | $0.10-0.20     |
| 1 hour        | ~60 seconds     | $0.20-0.40     |
| 3 hours       | ~3 minutes      | $0.60-1.20     |

*Costs are approximate and depend on GPU availability and model selection*

## Support

- 📚 [Full Documentation](./README.md)
- 🐛 [Report Issues](https://github.com/your-repo/issues)
- 💬 [Discussions](https://github.com/your-repo/discussions)

---

Happy transcribing! 🎙️✨
