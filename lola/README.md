# LOLA - Local Offline Learning Assistant

A professional, production-ready offline desktop AI assistant for Windows.

## Overview

LOLA is an intelligent desktop AI assistant capable of:

- 🗣️ **Voice Interaction** - Speech recognition and synthesis
- 👁️ **Vision & OCR** - Screen capture and text recognition  
- 🤖 **Local LLM** - Powered by Ollama for offline AI conversations
- ⌨️ **Desktop Automation** - Control applications, windows, keyboard, mouse
- 🧠 **Memory System** - Persistent conversation history and learning
- 🔌 **Plugin Architecture** - Extensible with custom modules
- 🔒 **Privacy First** - Everything runs locally, no cloud dependencies

## Architecture

Built with Clean Architecture principles:

```
lola/
├── core/           # Core utilities (config, logging, security, events)
├── domain/         # Business logic (models, interfaces, entities)
├── infrastructure/ # External implementations (AI, voice, vision, automation)
├── presentation/   # UI layer (widgets, themes, main interface)
├── services/       # Application services (memory, context, scheduler)
└── utils/          # Helper utilities
```

## Requirements

- Python 3.9+
- Windows 10/11 (primary target)
- Ollama (for local LLM support)

### Installing Ollama

1. Download from [https://ollama.ai](https://ollama.ai)
2. Install and run: `ollama serve`
3. Pull a model: `ollama pull llama3.2`

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd lola

# Install dependencies
pip install -r requirements.txt

# Run the application
python -m lola.main
```

## Usage

```python
from lola import LLMEngine

# Initialize the engine
engine = LLMEngine()
engine.initialize(provider="ollama")

# Start a conversation
engine.set_system_prompt("You are LOLA, a helpful AI assistant.")
response = engine.chat("Hello! What can you do?")
print(response)

# Streaming response
for chunk in engine.chat_stream("Tell me a story"):
    print(chunk, end="", flush=True)
```

## Configuration

Configuration is stored in `%APPDATA%/LOLA/config/config.json` (Windows) or `~/.lola/config/config.json` (Linux/Mac).

```json
{
  "llm": {
    "provider": "ollama",
    "model": "llama3.2",
    "base_url": "http://localhost:11434",
    "temperature": 0.7,
    "max_tokens": 2048
  },
  "voice": {
    "enabled": true,
    "language": "en-US"
  },
  "vision": {
    "enabled": true,
    "ocr_engine": "tesseract"
  },
  "ui": {
    "theme": "dark",
    "language": "en"
  }
}
```

## Features

### Core Modules

| Module | Status | Description |
|--------|--------|-------------|
| Configuration | ✅ | Centralized config management |
| Logging | ✅ | Professional logging with rotation |
| LLM Engine | ✅ | Ollama integration with streaming |
| Message Models | ✅ | Conversation data structures |
| Voice Interface | 🔄 | Abstract interface defined |
| Vision Interface | 🔄 | Abstract interface defined |
| Automation | ⏳ | Coming soon |
| Memory Service | ⏳ | Coming soon |
| UI Layer | ⏳ | Coming soon |

✅ Complete | 🔄 In Progress | ⏳ Planned

## Development

### Project Structure

The project follows SOLID principles and Clean Architecture:

- **Domain Layer**: Business entities and interfaces (framework-independent)
- **Infrastructure Layer**: External service implementations
- **Presentation Layer**: User interface components
- **Core Layer**: Cross-cutting concerns (logging, config, security)

### Adding New Providers

```python
from lola.domain.interfaces.llm_interface import LLMProvider

class MyProvider(LLMProvider):
    def initialize(self) -> bool:
        # Implementation
        pass
    
    def generate(self, messages, **kwargs):
        # Implementation
        pass
    
    # ... implement other abstract methods
```

## Security

- All data stored locally
- No telemetry by default
- Encrypted sensitive data storage option
- Permission-based action execution
- Secure configuration handling

## Roadmap

- [ ] Voice Recognition (Whisper.cpp integration)
- [ ] Text-to-Speech (Piper TTS integration)
- [ ] Screen Capture & OCR
- [ ] Desktop Automation (keyboard/mouse control)
- [ ] Memory Database (SQLite with vector embeddings)
- [ ] Plugin System
- [ ] GUI Interface (PyQt6/CustomTkinter)
- [ ] Wake Word Detection
- [ ] Task Scheduler
- [ ] File Management
- [ ] Application Control

## License

Proprietary - All rights reserved

## Contributing

This is a professional production project. Contributions should follow:
- Clean Architecture principles
- SOLID design patterns
- Comprehensive documentation
- Type hints where appropriate
- Error handling best practices

---

**LOLA** - Your Local Offline Learning Assistant
