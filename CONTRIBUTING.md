# Contributing to CompeteIQ

Thanks for your interest in contributing! This document provides guidelines for contributing to CompeteIQ.

## How to Contribute

### Reporting Bugs

1. Check if the issue already exists in [GitHub Issues](https://github.com/jaytech3/competeiq/issues)
2. If not, open a new issue with:
   - A clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (Python version, Ollama model, OS)

### Suggesting Features

Open a GitHub Issue with the `enhancement` label. Describe:
- The problem you're trying to solve
- Your proposed solution
- Any alternatives you've considered

### Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Test locally with `streamlit run competeiq.py`
5. Commit with a clear message (`git commit -m "Add: your feature description"`)
6. Push to your fork (`git push origin feature/your-feature`)
7. Open a Pull Request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/competeiq.git
cd competeiq

# Install dependencies
pip install -r requirements.txt

# Make sure Ollama is running
ollama pull llama3

# Run the app
streamlit run competeiq.py
```

## Project Structure

```
competeiq.py          # Everything lives here - UI, agents, pipeline
requirements.txt      # Python dependencies
.env.example          # Template for API keys
```

CompeteIQ is intentionally a **single-file application**. This keeps it simple to understand, modify, and deploy. Before proposing a refactor into multiple files, consider whether the added complexity is worth it.

## Code Style

- Follow PEP 8
- Keep functions focused and well-named
- Add docstrings to new functions
- Use Streamlit's built-in components (don't add frontend dependencies)

## Areas Where Help is Wanted

- **Additional AI agents** (e.g., pricing analysis, UX comparison)
- **Export functionality** (PDF reports, CSV matrix export)
- **Alternative LLM backends** (OpenAI, Anthropic, Groq)
- **Alternative search APIs** (Bing, Brave Search)
- **Better prompts** for more accurate feature extraction
- **UI improvements** (charts, visualizations, better layouts)

## Code of Conduct

Be respectful, constructive, and inclusive. We're all here to build something useful.
