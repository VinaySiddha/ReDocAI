# Setting Up Ollama for Local AI

## Installation

### Windows:
1. Download Ollama from: https://ollama.ai/download
2. Run the installer
3. Ollama will start automatically and run on `http://localhost:11434`

### Verify Installation:
```bash
ollama --version
```

## Download a Model

### Recommended Models:

**For General Use (Smaller, Faster):**
```bash
ollama pull llama3.2
```

**For Better Quality (Larger):**
```bash
ollama pull llama3.1:8b
ollama pull llama3.1:70b  # If you have enough RAM/GPU
```

**For Code/Technical Content:**
```bash
ollama pull codellama
ollama pull deepseek-coder
```

## Test Ollama

```bash
# Test basic functionality
ollama run llama3.2 "Hello, how are you?"

# Test the API
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2",
  "prompt": "Why is the sky blue?"
}'
```

## Configuration

The application is configured in `.env`:
```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

## Check Status

Visit `http://localhost:8000/status` to see if Ollama is detected by the application.

## Model Performance Tips

- **RAM Requirements:**
  - 7B models: ~8GB RAM
  - 13B models: ~16GB RAM  
  - 70B models: ~64GB RAM

- **For faster inference:**
  - Use smaller models (3B, 7B)
  - Enable GPU acceleration if available
  - Reduce context length in prompts

## Troubleshooting

**Ollama not responding:**
```bash
# Restart Ollama service
ollama serve
```

**Model not found:**
```bash
# List available models
ollama list

# Pull the model if missing
ollama pull llama3.2
```

**Connection issues:**
- Check if Ollama is running: `http://localhost:11434`
- Verify firewall settings
- Check port availability