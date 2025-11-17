#!/bin/bash

# LLM Model Download Script

set -e

echo "📥 AI Marketing Suite - LLM Model Downloader"
echo "==========================================="
echo ""

MODELS_DIR="./storage/models"
mkdir -p "$MODELS_DIR"

echo "This script will help you download free LLM models."
echo ""
echo "Available models:"
echo "1. Mixtral 8x7B (Recommended) - 26GB"
echo "2. Mistral 7B - 4.1GB"
echo "3. LLaMA 2 7B - 3.8GB"
echo "4. LLaMA 2 13B - 7.4GB"
echo "5. Gemma 7B - 5.2GB"
echo ""

# Function to download model
download_model() {
    local model_name=$1
    local model_url=$2
    local filename=$3

    echo "📥 Downloading $model_name..."
    echo "URL: $model_url"
    echo "Saving to: $MODELS_DIR/$filename"
    echo ""

    if [ -f "$MODELS_DIR/$filename" ]; then
        echo "✅ Model already exists: $filename"
        return
    fi

    # Use wget or curl to download
    if command -v wget &> /dev/null; then
        wget -O "$MODELS_DIR/$filename" "$model_url"
    elif command -v curl &> /dev/null; then
        curl -L -o "$MODELS_DIR/$filename" "$model_url"
    else
        echo "❌ Neither wget nor curl is installed. Please install one of them."
        exit 1
    fi

    echo "✅ Downloaded: $filename"
}

echo "Download models from HuggingFace:"
echo ""
echo "📋 Manual download instructions:"
echo ""
echo "1. Mixtral 8x7B:"
echo "   https://huggingface.co/TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF"
echo "   Download: mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf"
echo ""
echo "2. Mistral 7B:"
echo "   https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF"
echo "   Download: mistral-7b-instruct-v0.2.Q4_K_M.gguf"
echo ""
echo "3. LLaMA 2 7B:"
echo "   https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF"
echo "   Download: llama-2-7b-chat.Q4_K_M.gguf"
echo ""
echo "4. LLaMA 2 13B:"
echo "   https://huggingface.co/TheBloke/Llama-2-13B-Chat-GGUF"
echo "   Download: llama-2-13b-chat.Q4_K_M.gguf"
echo ""
echo "5. Gemma 7B:"
echo "   https://huggingface.co/google/gemma-7b-it-GGUF"
echo "   Download: gemma-7b-it.Q4_K_M.gguf"
echo ""
echo "💡 TIP: Use HuggingFace CLI for faster downloads:"
echo ""
echo "pip install huggingface-hub"
echo "huggingface-cli download TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf --local-dir $MODELS_DIR"
echo ""
echo "After downloading, place models in: $MODELS_DIR"
echo ""
