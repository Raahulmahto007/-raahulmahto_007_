"""
LOLA - Local Offline Learning Assistant

Main application entry point.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.config.paths import Paths
from core.logging.lola_logger import LolaLogger
from infrastructure.ai.llm_engine import LLMEngine


def main():
    """Main application entry point."""
    # Initialize paths
    base_dir = Paths.get_base_dir()
    logs_dir = Paths.get_logs_dir()
    
    # Initialize logging
    LolaLogger.initialize(logs_dir)
    logger = LolaLogger.get_logger("lola_main")
    
    logger.info("=" * 60)
    logger.info("LOLA - Local Offline Learning Assistant")
    logger.info("Version 1.0.0")
    logger.info("=" * 60)
    
    # Initialize LLM engine
    logger.info("Initializing LLM Engine...")
    engine = LLMEngine()
    
    if engine.initialize(provider="ollama"):
        logger.info("LLM Engine initialized successfully")
        
        # Get available models
        models = engine.get_available_models()
        if models:
            logger.info(f"Available models: {', '.join(models[:5])}")
            if len(models) > 5:
                logger.info(f"... and {len(models) - 5} more")
        else:
            logger.warning("No models found. Please install models via Ollama.")
            logger.info("Example: ollama pull llama3.2")
        
        # Demo conversation
        logger.info("\nStarting demo conversation...")
        engine.set_system_prompt(
            "You are LOLA, a helpful local AI assistant. "
            "You run entirely offline and respect user privacy."
        )
        
        try:
            response = engine.chat("Hello! What can you do?")
            logger.info(f"LOLA: {response}")
        except Exception as e:
            logger.error(f"Chat failed: {e}")
        
    else:
        logger.error("Failed to initialize LLM Engine")
        logger.error("Please ensure Ollama is running: ollama serve")
        logger.error("Install Ollama from: https://ollama.ai")
    
    logger.info("=" * 60)
    logger.info("LOLA initialization complete")
    logger.info("=" * 60)
    
    print("\n" + "=" * 60)
    print("LOLA - Local Offline Learning Assistant")
    print("=" * 60)
    print(f"\nData directory: {base_dir}")
    print(f"Logs directory: {logs_dir}")
    print("\nTo use LOLA:")
    print("1. Install Ollama from https://ollama.ai")
    print("2. Run: ollama pull llama3.2")
    print("3. Run: ollama serve")
    print("4. Start LOLA again")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
