# LLM Model Setup Guide

Guide for setting up and using free LLM models with the AI Marketing Suite.

## Supported Models

The system supports multiple free, open-source LLM models:

### Recommended Models

1. **Mixtral 8x7B Instruct** (Best Quality)
   - Size: 26GB (Q4_K_M quantization)
   - Context: 32K tokens
   - Use case: High-quality content generation
   - URL: https://huggingface.co/TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF

2. **Mistral 7B Instruct** (Balanced)
   - Size: 4.1GB (Q4_K_M quantization)
   - Context: 8K tokens
   - Use case: General-purpose content generation
   - URL: https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF

3. **LLaMA 2 7B Chat** (Lightweight)
   - Size: 3.8GB (Q4_K_M quantization)
   - Context: 4K tokens
   - Use case: Fast, efficient generation
   - URL: https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF

### Additional Models

4. **LLaMA 2 13B Chat** (Higher Quality)
   - Size: 7.4GB
   - Context: 4K tokens

5. **Falcon 7B Instruct**
   - Size: 4.2GB
   - Context: 2K tokens

6. **Gemma 7B IT**
   - Size: 5.2GB
   - Context: 8K tokens

## Installation

### Method 1: HuggingFace CLI (Recommended)

```bash
# Install HuggingFace CLI
pip install huggingface-hub

# Download Mixtral 8x7B
huggingface-cli download TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF \
  mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf \
  --local-dir ./storage/models

# Download Mistral 7B
huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.2-GGUF \
  mistral-7b-instruct-v0.2.Q4_K_M.gguf \
  --local-dir ./storage/models

# Download LLaMA 2 7B
huggingface-cli download TheBloke/Llama-2-7B-Chat-GGUF \
  llama-2-7b-chat.Q4_K_M.gguf \
  --local-dir ./storage/models
```

### Method 2: Manual Download

1. Visit HuggingFace model page
2. Click "Files and versions"
3. Download the `.gguf` file (Q4_K_M quantization recommended)
4. Move to `./storage/models/` directory

### Method 3: wget/curl

```bash
# Mixtral 8x7B
wget -P ./storage/models/ \
  https://huggingface.co/TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF/resolve/main/mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf
```

## Configuration

Update `backend/core/config.py` or `.env`:

```python
# Default model to use
LLM_DEFAULT_MODEL = "mixtral-8x7b"

# Path to models directory
LLM_MODEL_PATH = "./storage/models"

# Generation parameters
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 2048
LLM_CONTEXT_LENGTH = 4096
```

## Model Selection

Choose the right model for your use case:

### For Blog Posts & Long-Form Content
- **Best**: Mixtral 8x7B
- **Alternative**: LLaMA 2 13B

### For Social Media Posts
- **Best**: Mistral 7B
- **Alternative**: LLaMA 2 7B

### For Ad Copy & Short Content
- **Best**: Mistral 7B
- **Alternative**: Gemma 7B

### For High-Volume Generation
- **Best**: LLaMA 2 7B (fastest)
- **Alternative**: Mistral 7B

## Usage Examples

### Generate Content with Specific Model

```python
from backend.services.content_generator import content_generator

# Use Mixtral for high-quality content
result = await content_generator.generate_marketing_copy(
    product_info="Premium Eco-Friendly Water Bottle",
    content_type="blog_post",
    model_name="mixtral-8x7b"
)

# Use Mistral for faster generation
result = await content_generator.generate_social_post(
    content="New product launch!",
    platform="instagram",
    model_name="mistral-7b"
)
```

### API Request

```bash
curl -X POST http://localhost:8000/api/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "product_info": "Eco-friendly water bottle",
    "content_type": "social_post",
    "tone": "casual",
    "model_name": "mixtral-8x7b"
  }'
```

## GPU Acceleration

### Enable CUDA Support

```bash
# Uninstall CPU-only version
pip uninstall llama-cpp-python

# Install CUDA-enabled version
CMAKE_ARGS="-DLLAMA_CUBLAS=on" pip install llama-cpp-python --force-reinstall --no-cache-dir
```

### Verify GPU Usage

```python
from llama_cpp import Llama

model = Llama(
    model_path="./storage/models/mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf",
    n_gpu_layers=-1,  # Use all GPU layers
    verbose=True
)
```

## Performance Optimization

### Memory Management

```python
# Reduce context length for lower memory usage
LLM_CONTEXT_LENGTH = 2048  # Instead of 4096

# Use smaller batch sizes
n_batch = 512  # Instead of 1024
```

### CPU Optimization

```python
# Use all available CPU cores
import os
n_threads = os.cpu_count()

model = Llama(
    model_path="model.gguf",
    n_threads=n_threads
)
```

### Quantization Levels

Different quantization levels trade quality for size:

- **Q2_K**: Smallest (2-3GB), lower quality
- **Q4_K_M**: Balanced (4-5GB), good quality ✅ Recommended
- **Q5_K_M**: Better (5-6GB), better quality
- **Q8_0**: Best (8-10GB), highest quality

## Model Comparison

| Model | Size | Speed | Quality | Use Case |
|-------|------|-------|---------|----------|
| Mixtral 8x7B | 26GB | Slow | Excellent | Long-form content |
| LLaMA 2 13B | 7.4GB | Medium | Very Good | Quality content |
| Mistral 7B | 4.1GB | Fast | Good | General purpose |
| LLaMA 2 7B | 3.8GB | Very Fast | Good | High volume |
| Gemma 7B | 5.2GB | Fast | Good | Short content |

## Troubleshooting

### Out of Memory

**Symptom**: Process killed or crashes during generation

**Solutions**:
1. Use smaller model (LLaMA 2 7B instead of Mixtral)
2. Reduce context length
3. Close other applications
4. Add swap space

### Slow Generation

**Solutions**:
1. Enable GPU acceleration
2. Use smaller model
3. Reduce max_tokens
4. Increase n_threads

### Model Not Found

**Solutions**:
1. Verify file path: `ls -lh ./storage/models/`
2. Check filename matches config
3. Re-download model
4. Check permissions

## Advanced Configuration

### Custom Prompt Templates

```python
# Custom template for better results
def custom_template(system: str, user: str) -> str:
    return f"""<s>[INST] <<SYS>>
{system}
<</SYS>>

{user} [/INST]"""
```

### Multiple Models

Load multiple models for different tasks:

```python
from backend.services.llm_manager import LLMManager

llm = LLMManager()

# Load models
await llm.load_model("mixtral-8x7b")  # For blogs
await llm.load_model("mistral-7b")     # For social media

# Use specific model
result = await llm.generate(
    prompt="Generate content...",
    model_name="mixtral-8x7b"
)
```

## Best Practices

1. **Start with Mistral 7B** for testing
2. **Use Mixtral 8x7B** for production quality
3. **Enable GPU** if available
4. **Cache frequently used prompts**
5. **Monitor memory usage**
6. **Test different temperature values** (0.7-0.9)
7. **Use appropriate context lengths**

## Resources

- [LLaMA.cpp Documentation](https://github.com/ggerganov/llama.cpp)
- [HuggingFace Model Hub](https://huggingface.co/models)
- [TheBloke's GGUF Models](https://huggingface.co/TheBloke)
- [Quantization Guide](https://github.com/ggerganov/llama.cpp/blob/master/examples/quantize/README.md)
