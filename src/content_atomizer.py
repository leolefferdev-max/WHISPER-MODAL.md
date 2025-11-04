"""
Content Atomizer: Transform transcripts into social media content
Uses LLM to generate platform-specific content from transcriptions
"""

import modal
from typing import List, Dict
from dataclasses import dataclass
from enum import Enum

app = modal.App("content-atomizer")

# Image with LLM dependencies
image = modal.Image.debian_slim(python_version="3.11").pip_install(
    "anthropic>=0.7.0",
    "openai>=1.3.0",
)


class ContentPlatform(str, Enum):
    """Supported social media platforms"""
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    BLOG = "blog"
    THREADS = "threads"


@dataclass
class AtomizedContent:
    """Container for generated content"""
    platform: ContentPlatform
    content: str
    metadata: Dict
    character_count: int
    estimated_engagement: str


@app.function(
    image=image,
    secrets=[modal.Secret.from_name("anthropic-api-key")],
    timeout=180,
)
def generate_content_for_platform(
    transcript: str,
    platform: str,
    language: str = "en",
    tone: str = "professional"
) -> AtomizedContent:
    """
    Generate optimized content for a specific platform using Claude

    Args:
        transcript: Full transcript text
        platform: Target platform (twitter, linkedin, etc.)
        language: Target language code
        tone: Content tone (professional, casual, energetic)

    Returns:
        AtomizedContent object with generated content
    """
    import anthropic
    import os

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Platform-specific prompts
    prompts = {
        ContentPlatform.TWITTER: f"""
        Transform this transcript into a compelling Twitter/X thread (8-12 tweets).
        - First tweet must be a hook that stops scrolling
        - Each tweet should be self-contained but flow naturally
        - Use line breaks for readability
        - Add relevant emojis strategically
        - End with a call-to-action
        - Max 280 chars per tweet
        - Tone: {tone}
        - Language: {language}

        Transcript:
        {transcript[:3000]}

        Format: Tweet 1/12: [content]
        """,

        ContentPlatform.LINKEDIN: f"""
        Transform this transcript into a LinkedIn post that drives engagement.
        - Start with a bold statement or question
        - Break into short paragraphs (2-3 lines each)
        - Include key insights and takeaways
        - Add 3-5 relevant hashtags
        - End with a discussion question
        - Professional tone but conversational
        - Max 3000 characters
        - Language: {language}

        Transcript:
        {transcript[:4000]}
        """,

        ContentPlatform.YOUTUBE: f"""
        Create a YouTube video description with:
        - Compelling intro paragraph (hook viewers)
        - Timestamps for key moments (00:00, 02:15, etc.)
        - Key topics covered (bullet points)
        - Links section placeholder
        - About section
        - Relevant hashtags
        - Language: {language}

        Transcript:
        {transcript[:4000]}
        """,

        ContentPlatform.TIKTOK: f"""
        Create TikTok/Instagram Reels caption:
        - Attention-grabbing first line
        - 3-4 short sentences max
        - Strategic emoji use
        - 5-10 trending hashtags
        - Call-to-action
        - Tone: energetic and casual
        - Max 2200 characters
        - Language: {language}

        Key points from transcript:
        {transcript[:2000]}
        """,

        ContentPlatform.BLOG: f"""
        Transform this transcript into a blog article:
        - Catchy title (60 chars max)
        - Executive summary (2-3 sentences)
        - Introduction paragraph
        - 3-5 main sections with H2 headers
        - Conclusion with key takeaways
        - Professional tone
        - SEO-optimized
        - Language: {language}

        Transcript:
        {transcript}
        """,

        ContentPlatform.THREADS: f"""
        Create Instagram Threads post:
        - Hook in first 2 lines
        - 5-8 short paragraphs
        - Visual breaks between sections
        - Emojis for emphasis
        - Conversational tone
        - Max 500 characters
        - Language: {language}

        Transcript:
        {transcript[:2000]}
        """
    }

    try:
        platform_enum = ContentPlatform(platform)
        prompt = prompts.get(platform_enum, prompts[ContentPlatform.TWITTER])

        # Call Claude API
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            temperature=0.7,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        generated_content = message.content[0].text

        return AtomizedContent(
            platform=platform_enum,
            content=generated_content,
            metadata={
                "model": "claude-3-5-sonnet",
                "tone": tone,
                "language": language,
                "input_length": len(transcript)
            },
            character_count=len(generated_content),
            estimated_engagement="high" if len(generated_content) > 100 else "medium"
        )

    except Exception as e:
        print(f"❌ Error generating content for {platform}: {e}")
        raise


@app.function(
    image=image,
    secrets=[modal.Secret.from_name("anthropic-api-key")],
    timeout=300,
)
def atomize_content(
    transcript: str,
    platforms: List[str] = None,
    language: str = "en",
    tone: str = "professional"
) -> Dict[str, AtomizedContent]:
    """
    Generate content for multiple platforms in parallel

    Args:
        transcript: Full transcript text
        platforms: List of target platforms (None = all platforms)
        language: Target language
        tone: Content tone

    Returns:
        Dictionary mapping platform names to AtomizedContent
    """
    if platforms is None:
        platforms = [p.value for p in ContentPlatform]

    print(f"🎨 Atomizing content for {len(platforms)} platforms...")
    print(f"📝 Transcript length: {len(transcript)} characters")

    # Generate content in parallel using Modal's .map()
    results = list(generate_content_for_platform.map(
        [(transcript, platform, language, tone) for platform in platforms]
    ))

    # Convert to dictionary
    content_map = {result.platform.value: result for result in results}

    print(f"✅ Generated content for {len(content_map)} platforms")

    return content_map


@app.function(
    image=image,
    secrets=[modal.Secret.from_name("anthropic-api-key")],
)
def extract_key_moments(transcript: str, num_moments: int = 5) -> List[Dict]:
    """
    Extract key moments/highlights from transcript for clip creation

    Args:
        transcript: Full transcript with timestamps
        num_moments: Number of key moments to extract

    Returns:
        List of key moments with timestamps and descriptions
    """
    import anthropic
    import os

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    prompt = f"""
    Analyze this transcript and identify the {num_moments} most engaging moments for short-form video clips.

    For each moment, provide:
    1. Start timestamp (approximate)
    2. Duration (15-60 seconds ideal)
    3. Title (catchy, 5-8 words)
    4. Why it's engaging
    5. Target platform (TikTok, YouTube Shorts, Instagram Reels)

    Transcript:
    {transcript[:5000]}

    Format as JSON array:
    [
      {{
        "start_time": "00:02:15",
        "duration": 45,
        "title": "Mind-Blowing Insight About AI",
        "reason": "Controversial take that sparks debate",
        "platform": "TikTok"
      }}
    ]
    """

    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            temperature=0.5,
            messages=[{"role": "user", "content": prompt}]
        )

        import json
        moments = json.loads(message.content[0].text)
        return moments

    except Exception as e:
        print(f"❌ Error extracting key moments: {e}")
        return []


@app.local_entrypoint()
def main(transcript_file: str, platforms: str = "all"):
    """
    Test the content atomizer

    Usage:
        modal run src/content_atomizer.py --transcript-file transcript.txt --platforms twitter,linkedin
    """
    # Read transcript
    with open(transcript_file, 'r') as f:
        transcript = f.read()

    # Parse platforms
    if platforms == "all":
        target_platforms = None
    else:
        target_platforms = [p.strip() for p in platforms.split(',')]

    print("🚀 Starting Content Atomization...")
    print(f"📄 Transcript: {len(transcript)} characters")
    print(f"🎯 Platforms: {target_platforms or 'all'}")
    print("-" * 60)

    # Atomize content
    results = atomize_content.remote(transcript, target_platforms)

    # Display results
    for platform, content in results.items():
        print(f"\n{'=' * 60}")
        print(f"📱 {platform.upper()}")
        print(f"{'=' * 60}")
        print(f"Characters: {content.character_count}")
        print(f"Estimated engagement: {content.estimated_engagement}")
        print(f"\nContent:\n{content.content}")
        print(f"{'=' * 60}\n")

    # Extract key moments
    print("\n🎬 Extracting key moments for clips...")
    moments = extract_key_moments.remote(transcript)

    print(f"\n{'=' * 60}")
    print("⭐ KEY MOMENTS FOR CLIPS")
    print(f"{'=' * 60}")
    for i, moment in enumerate(moments, 1):
        print(f"\n{i}. {moment.get('title', 'Untitled')}")
        print(f"   Time: {moment.get('start_time', 'N/A')} (duration: {moment.get('duration', 'N/A')}s)")
        print(f"   Platform: {moment.get('platform', 'N/A')}")
        print(f"   Why: {moment.get('reason', 'N/A')}")

    print(f"\n{'=' * 60}")
    print("✅ Content atomization complete!")
