# Contributing to WHISPER-MODAL

Thank you for your interest in contributing! 🎉

## Ways to Contribute

### 1. 🐛 Report Bugs

Found a bug? Please open an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- System info (OS, Python version, Modal version)

### 2. 💡 Suggest Features

Have an idea? Open a discussion with:
- Use case description
- Proposed implementation
- Potential impact

### 3. 📝 Improve Documentation

- Fix typos or clarify explanations
- Add examples
- Translate documentation
- Write tutorials

### 4. 🔧 Submit Code

See development setup below.

## Development Setup

### Prerequisites

- Python 3.11+
- Modal CLI
- Git

### Setup Steps

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/WHISPER-MODAL.git
cd WHISPER-MODAL.md

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Dev dependencies

# Install pre-commit hooks
pre-commit install

# Authenticate with Modal
modal token new
```

### Development Workflow

1. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes**
   - Write code
   - Add tests
   - Update documentation

3. **Test locally**
   ```bash
   # Run tests
   pytest tests/

   # Test Modal deployment
   modal deploy --dry-run src/whisper_modal.py

   # Lint code
   black src/
   ruff check src/
   ```

4. **Commit changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

   Follow [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation changes
   - `refactor:` Code refactoring
   - `test:` Test changes
   - `chore:` Maintenance tasks

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

   Then open a Pull Request on GitHub.

## Code Style

### Python

We use:
- **Black** for formatting
- **Ruff** for linting
- **Type hints** where appropriate

```python
# Good
def transcribe_audio(
    audio_bytes: bytes,
    language: Optional[str] = None
) -> Dict[str, Any]:
    """Transcribe audio bytes to text."""
    result = model.transcribe(audio_bytes)
    return result

# Bad
def transcribe_audio(audio_bytes, language=None):
    result = model.transcribe(audio_bytes)
    return result
```

### Documentation

- Docstrings for all public functions
- Type hints for parameters
- Usage examples where helpful

```python
def atomize_content(
    transcript: str,
    platforms: List[str] = None,
) -> Dict[str, AtomizedContent]:
    """
    Generate content for multiple platforms.

    Args:
        transcript: Full audio transcript
        platforms: Target platforms (None = all)

    Returns:
        Dictionary mapping platform names to content

    Example:
        >>> content = atomize_content("Hello world", ["twitter"])
        >>> print(content["twitter"].content)
    """
```

## Testing

### Writing Tests

```python
# tests/test_whisper_modal.py
import pytest
from src.whisper_modal import split_audio_into_segments

def test_split_audio():
    # Use fixture or sample audio
    audio_bytes = load_sample_audio("test.mp3")

    segments = split_audio_into_segments.local(audio_bytes, segment_duration=30)

    assert len(segments) > 0
    assert all(isinstance(s, bytes) for s in segments)
```

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_whisper_modal.py

# With coverage
pytest --cov=src tests/
```

## Project Structure

```
WHISPER-MODAL.md/
├── src/                    # Main source code
│   ├── whisper_modal.py   # Whisper transcription
│   ├── content_atomizer.py # Content generation
│   └── api.py             # FastAPI backend
├── web/                   # React frontend
│   └── src/
├── tests/                 # Test files
├── docs/                  # Documentation
├── examples/              # Usage examples
└── scripts/               # Utility scripts
```

## Adding New Features

### New Social Platform Support

1. Add to `ContentPlatform` enum in `content_atomizer.py`
2. Add platform-specific prompt
3. Update web UI `PLATFORMS` list
4. Add documentation
5. Add tests

### New Whisper Model

1. Update `whisper_modal.py` model loading
2. Add to configuration options
3. Document performance differences
4. Update cost estimates

## Performance Guidelines

- Keep cold start time < 10 seconds
- Optimize for cost-effectiveness
- Use Modal's caching features
- Batch operations where possible

## Documentation Guidelines

When adding features:
1. Update main README.md
2. Add to relevant docs/ file
3. Include code examples
4. Update API reference if applicable

## Pull Request Process

1. **Title**: Clear, descriptive (follows Conventional Commits)
2. **Description**: Explain what, why, and how
3. **Tests**: Include tests for new features
4. **Documentation**: Update relevant docs
5. **Review**: Address review comments promptly

### PR Checklist

- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] No merge conflicts
- [ ] All tests pass

## Community Guidelines

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn
- Give credit where due
- Have fun! 🎉

## Questions?

- 📚 Check [documentation](./docs/)
- 💬 Open a [discussion](https://github.com/your-repo/discussions)
- 🐛 Search existing [issues](https://github.com/your-repo/issues)

## Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for making WHISPER-MODAL better! 🚀
