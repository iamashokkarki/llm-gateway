# Quick Start Guide

Get LLM Gateway running in 5 minutes.

## Prerequisites

- Python 3.8+
- Redis (or Docker)
- API key from OpenAI, Anthropic, or Google

## Step 1: Get API Keys

### OpenAI
1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-`)

### Anthropic
1. Go to https://console.anthropic.com/
2. Get your API key
3. Copy the key (starts with `sk-ant-`)

### Google Gemini
1. Go to https://makersuite.google.com/app/apikey
2. Create API key
3. Copy the key (starts with `AIza`)

## Step 2: Install

```bash
# Clone
git clone https://github.com/yourusername/llm-gateway.git
cd llm-gateway

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys