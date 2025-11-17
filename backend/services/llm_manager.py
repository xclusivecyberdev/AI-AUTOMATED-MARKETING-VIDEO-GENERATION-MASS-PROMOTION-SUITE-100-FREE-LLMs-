"""
LLM Manager - Handles all free LLM model integrations
Supports: LLaMA, Mixtral, Mistral, Falcon, Gemma
"""
import os
from typing import Optional, Dict, Any, List
from pathlib import Path
import asyncio
from loguru import logger

try:
    from llama_cpp import Llama
    LLAMA_CPP_AVAILABLE = True
except ImportError:
    LLAMA_CPP_AVAILABLE = False
    logger.warning("llama-cpp-python not available")

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("transformers not available")

from backend.core.config import settings


class LLMManager:
    """
    Manages multiple free LLM models with automatic model selection
    and prompt optimization
    """

    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.model_configs = {
            "llama-2-7b": {
                "type": "gguf",
                "filename": "llama-2-7b-chat.Q4_K_M.gguf",
                "context_length": 4096,
            },
            "llama-2-13b": {
                "type": "gguf",
                "filename": "llama-2-13b-chat.Q4_K_M.gguf",
                "context_length": 4096,
            },
            "mixtral-8x7b": {
                "type": "gguf",
                "filename": "mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf",
                "context_length": 32768,
            },
            "mistral-7b": {
                "type": "gguf",
                "filename": "mistral-7b-instruct-v0.2.Q4_K_M.gguf",
                "context_length": 8192,
            },
            "falcon-7b": {
                "type": "transformers",
                "model_name": "tiiuae/falcon-7b-instruct",
                "context_length": 2048,
            },
            "gemma-7b": {
                "type": "gguf",
                "filename": "gemma-7b-it.Q4_K_M.gguf",
                "context_length": 8192,
            }
        }

    async def initialize(self):
        """Initialize and load default LLM model"""
        logger.info("🤖 Initializing LLM Manager...")

        # Load default model
        default_model = settings.LLM_DEFAULT_MODEL
        await self.load_model(default_model)

        logger.info(f"✅ LLM Manager initialized with {default_model}")

    async def load_model(self, model_name: str) -> bool:
        """
        Load a specific LLM model

        Args:
            model_name: Name of the model to load

        Returns:
            bool: True if model loaded successfully
        """
        if model_name in self.models:
            logger.info(f"Model {model_name} already loaded")
            return True

        if model_name not in self.model_configs:
            logger.error(f"Unknown model: {model_name}")
            return False

        config = self.model_configs[model_name]
        model_path = Path(settings.LLM_MODEL_PATH)

        try:
            if config["type"] == "gguf" and LLAMA_CPP_AVAILABLE:
                # Load GGUF model with llama.cpp
                model_file = model_path / config["filename"]

                if not model_file.exists():
                    logger.warning(f"Model file not found: {model_file}")
                    logger.info(f"Please download {config['filename']} to {model_path}")
                    # Use a fallback or mock for development
                    return False

                logger.info(f"Loading GGUF model: {model_name}")
                self.models[model_name] = Llama(
                    model_path=str(model_file),
                    n_ctx=config["context_length"],
                    n_threads=os.cpu_count() or 4,
                    n_gpu_layers=-1,  # Use GPU if available
                    verbose=False
                )
                logger.info(f"✅ Loaded {model_name} successfully")
                return True

            elif config["type"] == "transformers" and TRANSFORMERS_AVAILABLE:
                # Load Hugging Face model
                logger.info(f"Loading transformers model: {model_name}")

                tokenizer = AutoTokenizer.from_pretrained(
                    config["model_name"],
                    cache_dir=str(model_path)
                )
                model = AutoModelForCausalLM.from_pretrained(
                    config["model_name"],
                    cache_dir=str(model_path),
                    device_map="auto",
                    torch_dtype=torch.float16,
                    low_cpu_mem_usage=True
                )

                self.models[model_name] = {
                    "model": model,
                    "tokenizer": tokenizer
                }
                logger.info(f"✅ Loaded {model_name} successfully")
                return True

        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            return False

        return False

    async def generate(
        self,
        prompt: str,
        model_name: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.95,
        stop_sequences: Optional[List[str]] = None,
        **kwargs
    ) -> str:
        """
        Generate text using specified LLM model

        Args:
            prompt: Input prompt
            model_name: Model to use (uses default if not specified)
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            stop_sequences: Stop generation at these sequences

        Returns:
            Generated text
        """
        if model_name is None:
            model_name = settings.LLM_DEFAULT_MODEL

        # Load model if not already loaded
        if model_name not in self.models:
            success = await self.load_model(model_name)
            if not success:
                # Fallback to mock generation for development
                return self._mock_generate(prompt, max_tokens)

        model = self.models[model_name]
        config = self.model_configs[model_name]

        try:
            if config["type"] == "gguf":
                # Generate with llama.cpp
                response = model(
                    prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    stop=stop_sequences or [],
                    echo=False
                )
                return response["choices"][0]["text"].strip()

            elif config["type"] == "transformers":
                # Generate with transformers
                tokenizer = model["tokenizer"]
                llm = model["model"]

                inputs = tokenizer(prompt, return_tensors="pt").to(llm.device)

                with torch.no_grad():
                    outputs = llm.generate(
                        **inputs,
                        max_new_tokens=max_tokens,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        pad_token_id=tokenizer.eos_token_id
                    )

                generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
                # Remove the prompt from output
                generated_text = generated_text[len(prompt):].strip()
                return generated_text

        except Exception as e:
            logger.error(f"Generation failed: {str(e)}")
            return self._mock_generate(prompt, max_tokens)

    def _mock_generate(self, prompt: str, max_tokens: int) -> str:
        """Mock generation for development/testing when models unavailable"""
        logger.warning("Using mock generation - no model loaded")
        return f"[MOCK GENERATION] This is a placeholder response to: {prompt[:100]}..."

    def format_prompt(self, system: str, user_message: str, model_name: Optional[str] = None) -> str:
        """
        Format prompt according to model's chat template

        Args:
            system: System message
            user_message: User message
            model_name: Model name

        Returns:
            Formatted prompt
        """
        if model_name is None:
            model_name = settings.LLM_DEFAULT_MODEL

        # LLaMA/Mistral/Mixtral format
        if model_name in ["llama-2-7b", "llama-2-13b", "mistral-7b", "mixtral-8x7b"]:
            return f"""[INST] <<SYS>>
{system}
<</SYS>>

{user_message} [/INST]"""

        # Gemma format
        elif model_name == "gemma-7b":
            return f"""<start_of_turn>user
{system}

{user_message}<end_of_turn>
<start_of_turn>model
"""

        # Falcon format
        elif model_name == "falcon-7b":
            return f"""{system}

User: {user_message}
Assistant:"""

        # Default format
        return f"{system}\n\nUser: {user_message}\nAssistant:"

    async def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.model_configs.keys())

    async def unload_model(self, model_name: str):
        """Unload a model from memory"""
        if model_name in self.models:
            del self.models[model_name]
            logger.info(f"Unloaded model: {model_name}")


# Global instance
llm_manager = LLMManager()
