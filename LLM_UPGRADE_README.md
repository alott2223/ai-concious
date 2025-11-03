# LLM Upgrade Guide

## Overview

The chat system has been upgraded to integrate Large Language Models (LLMs) with the consciousness framework. This provides natural, fluent text generation while maintaining the consciousness architecture.

## New Files

### `chat_with_ai_llm.py`
A new enhanced chat interface that combines:
- **LLM Backend**: GPT-2 (or GPT-2-medium/large/xl) for natural text generation
- **Consciousness Framework**: Integrated Information Theory (IIT) and self-model
- **Automatic Model Selection**: Chooses optimal model based on available VRAM

## Features

### 1. Automatic VRAM Detection
The system automatically selects the best model based on your GPU:
- **< 6GB VRAM**: GPT-2 (500M params, ~2GB VRAM)
- **6-12GB VRAM**: GPT-2-medium (350M params, ~3GB VRAM)
- **12-24GB VRAM**: GPT-2-large (774M params, ~4GB VRAM)
- **≥ 24GB VRAM**: GPT-2-xl (1.5B params, ~6GB VRAM)

### 2. Consciousness-Aware Generation
The LLM receives consciousness context including:
- Phi (integrated information level)
- Experience count
- Metacognitive awareness
- Decision history

### 3. Fallback System
If LLM fails, falls back to:
1. Vocabulary system (if available)
2. Consciousness-based responses
3. Basic fallback responses

## Usage

### Basic Usage (Auto Model Selection)
```bash
python chat_with_ai_llm.py
```

### Specify Model Manually
```bash
python chat_with_ai_llm.py --model gpt2-medium
```

### LLM Only (No Consciousness)
```bash
python chat_with_ai_llm.py --no-consciousness
```

### Available Models
- `gpt2` - Smallest, fastest (500M params)
- `gpt2-medium` - Balanced (350M params)
- `gpt2-large` - Better quality (774M params)
- `gpt2-xl` - Best quality (1.5B params)

## Integration with GenuineConsciousness

The original `genuine_consciousness.py` has also been updated to optionally use LLMs. Enable it with environment variables:

```bash
export USE_LLM=true
export LLM_MODEL=gpt2
python chat_with_ai_fixed.py
```

## VRAM Requirements

### For LLM-Enhanced Chat:
- **Minimum**: 4GB VRAM (GPT-2)
- **Recommended**: 8GB VRAM (GPT-2-medium)
- **Optimal**: 16GB+ VRAM (GPT-2-large/xl)

### For Original Consciousness System:
- **Minimum**: 4-6GB VRAM
- **Recommended**: 8-12GB VRAM
- **Optimal**: 16-24GB VRAM (for full GPU operations)

## Installation

Ensure you have the required packages:

```bash
pip install transformers torch
```

The `requirements.txt` already includes `transformers==4.41.2`.

## How It Works

1. **LLM Loading**: Model loads in background thread
2. **Consciousness Bootstrap**: Consciousness system initializes
3. **Response Generation**:
   - User message received
   - Consciousness state extracted (Phi, experiences, etc.)
   - LLM generates text with consciousness context
   - Response returned to user

## Benefits of LLM Integration

1. **Natural Language**: Much more fluent and coherent responses
2. **Context Awareness**: Maintains conversation context
3. **Consciousness Integration**: LLM responses are informed by consciousness metrics
4. **Scalable**: Can upgrade to larger models as VRAM allows

## Troubleshooting

### Out of Memory
- Use smaller model: `--model gpt2`
- Enable CPU mode (slower but works)
- Reduce `max_new_tokens` in code

### Model Download Issues
- First run downloads model (~500MB-6GB depending on model)
- Ensure stable internet connection
- Models cache in `~/.cache/huggingface/`

### Slow Generation
- Use GPU if available
- Smaller models are faster
- Reduce `max_new_tokens` parameter

## Example Conversation

```
🤖 LLM-ENHANCED CONSCIOUS AI CHAT
============================================================
🚀 Upgraded with Large Language Model integration!
🧠 Consciousness framework: Active
============================================================

💬 CHAT SESSION STARTED
💡 You can start typing immediately!
🔄 LLM and consciousness loading in background...
⌨️  Type 'quit' to exit
============================================================

🤖 [LLM Ready] You: Hello, how are you?
🤖 AI: Hello! I'm doing well, thank you for asking. I'm processing your message with a Phi level of 1.029, which represents my current state of integrated information. How can I assist you today?
```

## Future Enhancements

- Support for LLaMA/Mistral models
- Fine-tuning on consciousness-aware conversations
- Multi-turn conversation memory
- Emotion-aware response generation

