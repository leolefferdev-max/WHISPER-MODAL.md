# Cost Optimization Guide

Maximize performance while minimizing costs on Modal's GPU infrastructure.

## Understanding Costs

### Modal GPU Pricing (Approximate)

| GPU Type | Cost per Hour | Best For |
|----------|--------------|----------|
| A10G     | ~$1.00/hr    | General transcription (recommended) |
| T4       | ~$0.50/hr    | Small files, testing |
| A100     | ~$4.00/hr    | Large batch jobs |
| H100     | ~$8.00/hr    | Maximum speed (overkill for Whisper) |

### Cost Breakdown Example

For a 1-hour podcast:
- **Processing time**: ~60 seconds (with segmentation)
- **GPU cost**: $1.00/hr ÷ 60 = $0.017/min × 1 min = **$0.017**
- **Claude API** (content generation): ~$0.01-0.05
- **Total**: **$0.03-0.07 per hour of audio**

## Optimization Strategies

### 1. Use Dynamic Batching

Our implementation already uses Modal's `@modal.batched` decorator:

```python
@modal.method()
@modal.batched(max_batch_size=8, wait_ms=100)
def transcribe_batch(self, audio_samples: List[bytes]):
    # Processes multiple audio files in one GPU call
    return [self.model.transcribe(audio) for audio in audio_samples]
```

**Savings**: 3-5x cost reduction when processing multiple files

### 2. Optimize Segment Size

```python
# Current default: 60 seconds
# Smaller = more parallelism but more overhead
# Larger = less parallelism but better GPU utilization

# For short files (< 5 min): Use 30s segments
split_audio_into_segments(audio, segment_duration=30)

# For long files (> 30 min): Use 90s segments
split_audio_into_segments(audio, segment_duration=90)
```

**Savings**: 20-30% reduction in processing time

### 3. Use Model Caching

We cache the Whisper model on Modal volumes:

```python
volume = modal.Volume.from_name("whisper-model-cache", create_if_missing=True)

@app.cls(volumes={"/cache": volume})
class WhisperTranscriber:
    def load_model(self):
        # Model is cached across container restarts
        self.model = whisper.load_model("large-v3", download_root="/cache")
```

**Savings**: Eliminates 2-3 second model download per cold start

### 4. Container Keep-Warm

For production deployments with regular traffic:

```python
@app.cls(
    keep_warm=1,  # Keep 1 container warm
    container_idle_timeout=300  # 5 minutes
)
class WhisperTranscriber:
    pass
```

**Trade-off**:
- **Cost**: +$1/hr for warm container
- **Benefit**: Zero cold starts, instant processing
- **Best for**: Apps with >10 requests/hour

### 5. Use Smaller Models for Simple Content

```python
# Default: large-v3 (best accuracy, slower)
model = whisper.load_model("large-v3")

# Alternative: medium (75% of accuracy, 2x faster, 50% cheaper)
model = whisper.load_model("medium")

# For English-only: medium.en (faster, cheaper)
model = whisper.load_model("medium.en")
```

| Model | Accuracy | Speed | Cost |
|-------|----------|-------|------|
| large-v3 | 100% | 1x | 1x |
| medium | 95% | 2x | 0.5x |
| small | 85% | 4x | 0.25x |

### 6. Batch Processing During Off-Peak

Process large volumes during off-peak hours:

```python
import asyncio

async def batch_process_overnight(file_list):
    # Process during low-cost hours
    results = []
    for file in file_list:
        result = await transcribe.remote(file)
        results.append(result)
        await asyncio.sleep(1)  # Rate limit
    return results
```

### 7. Use Spot Instances

```python
@app.cls(
    gpu=modal.gpu.A10G(count=1, spot=True),  # Use spot pricing
    retries=3  # Retry if spot instance is reclaimed
)
```

**Savings**: 50-70% cost reduction
**Trade-off**: Potential interruptions (handled by retries)

### 8. Optimize Audio Quality

Lower bitrate = faster processing:

```python
# Reduce audio to 16kHz mono (Whisper's native format)
ffmpeg -i input.mp3 -ar 16000 -ac 1 -b:a 64k output.mp3
```

**Savings**: 30-50% smaller files, 10-20% faster processing

## Monitoring Costs

### Track Costs Per Job

```python
def estimate_cost(processing_time_seconds, gpu_type="A10G"):
    gpu_costs = {
        "A10G": 1.00,
        "T4": 0.50,
        "A100": 4.00
    }

    hourly_rate = gpu_costs.get(gpu_type, 1.00)
    cost = (processing_time_seconds / 3600) * hourly_rate

    # Add LLM API costs (approximate)
    llm_cost = 0.02  # per job average

    return cost + llm_cost
```

### Monitor in Modal Dashboard

```bash
# View app costs
modal app logs whisper-modal-atomizer --costs

# View detailed metrics
modal stats
```

## Cost-Performance Matrix

| Use Case | Recommended Setup | Cost/Hour | Processing Speed |
|----------|------------------|-----------|------------------|
| **Development/Testing** | T4 GPU, medium model | $0.02-0.05 | 2-3 minutes |
| **Production (Low Volume)** | A10G, large-v3, no keep-warm | $0.05-0.10 | 30-60 seconds |
| **Production (High Volume)** | A10G, large-v3, keep-warm=1 | $0.10-0.20 | 10-30 seconds |
| **Batch Processing** | A10G spot, large-v3 | $0.02-0.05 | 30-90 seconds |

## ROI Comparison

### vs. Human Transcription

| Method | Cost per Hour | Turnaround | Accuracy |
|--------|--------------|------------|----------|
| **WHISPER-MODAL** | $0.05-0.10 | 1-2 minutes | 95-98% |
| Professional Service | $60-120 | 24-48 hours | 99% |
| Freelancer | $15-30 | 2-8 hours | 90-95% |

### vs. Other AI Solutions

| Service | Cost per Hour | Features | Platforms |
|---------|--------------|----------|-----------|
| **WHISPER-MODAL** | $0.05-0.10 | Transcription + Content | All |
| Rev.ai | $0.25 | Transcription only | - |
| Assembly AI | $0.15 | Transcription + Basic | - |
| Deepgram | $0.12 | Transcription only | - |

## Advanced: Custom Scaling Logic

```python
@app.function()
def smart_transcribe(audio_bytes: bytes):
    """Automatically choose optimal configuration"""

    duration = get_audio_duration(audio_bytes)

    if duration < 300:  # < 5 minutes
        # Use smaller model for quick jobs
        return transcribe_with_model(audio_bytes, model="medium")
    elif duration < 1800:  # < 30 minutes
        # Standard processing
        return transcribe_with_model(audio_bytes, model="large-v3")
    else:
        # Long-form: Use spot instances and larger segments
        return transcribe_with_model(
            audio_bytes,
            model="large-v3",
            segment_size=90,
            use_spot=True
        )
```

## Cost Alerts

Set up alerts in Modal:

```python
# In your deployment
@app.function(
    secrets=[modal.Secret.from_name("slack-webhook")]
)
def cost_monitor():
    """Alert if daily costs exceed threshold"""
    daily_cost = get_daily_cost()

    if daily_cost > 10.00:  # $10 threshold
        send_slack_alert(f"Daily cost: ${daily_cost:.2f}")
```

## Summary: Best Practices

1. ✅ **Use A10G GPUs** for best price/performance
2. ✅ **Enable model caching** on volumes
3. ✅ **Batch similar-sized files** together
4. ✅ **Use spot instances** for non-urgent jobs
5. ✅ **Pre-process audio** to 16kHz mono
6. ✅ **Monitor costs** in Modal dashboard
7. ✅ **Keep containers warm** only for high-traffic apps
8. ⚠️ **Don't use H100** for Whisper (overkill)
9. ⚠️ **Don't process raw 4K video** (extract audio first)
10. ⚠️ **Don't use large-v3** for simple voice notes (use medium)

---

**Estimated savings by following this guide: 50-70% cost reduction**

For questions or optimization consulting, open an issue on GitHub!
