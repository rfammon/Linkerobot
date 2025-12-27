# Quickstart: AutoLink Agent

## Prerequisites

- Python 3.10+
- Google Chrome instalado
- Conta no LinkedIn autenticada via Chrome

## Installation

```bash
# Clone/navigate to project
cd linkedin_bot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy environment template
copy .env.example .env
```

## Configuration

Edit `.env`:

```ini
# LLM Provider (choose one)
OPENAI_API_KEY=sk-your-key-here
# OR for local Ollama
OLLAMA_HOST=http://localhost:11434

# Chrome profile path (use your actual path)
CHROME_PROFILE_PATH=C:\Users\YOUR_USER\AppData\Local\Google\Chrome\User Data
```

Edit `config.py` for keywords:

```python
KEYWORDS = [
    "Geoprocessamento",
    "Monitoramento Ambiental",
    "Python para Engenharia"
]
```

## First Run

1. Ensure Chrome is closed
2. Run the bot:

```bash
python main.py --curate     # Only curate news
python main.py --generate   # Generate post from curated news
python main.py --approve    # Require approval before posting
python main.py --engage     # Like and comment on posts
python main.py --full       # Full workflow
```

## Safety Limits

Default limits (configured in `config.py`):

- Max 1 post per day
- Max 10 comments per day
- Max 15 likes per day
- Delays: 4.5-12 seconds between actions

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Chrome not found | Ensure Chrome is installed and path is correct |
| Login required | Run Chrome manually once with profile, login to LinkedIn |
| Element not found | LinkedIn may have updated - check logs for details |
| API rate limit | Switch to Ollama or wait 24h |
