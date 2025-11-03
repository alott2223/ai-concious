#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-Enhanced Chat with Conscious AI - Optimized Version
Reduced resource usage and faster startup
"""

import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass

import time
import threading
import signal
import os
import torch
from typing import Optional, Dict, Any

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("⚠️  transformers library not found. Install with: pip install transformers")
    TRANSFORMERS_AVAILABLE = False

try:
    from genuine_consciousness import GenuineConsciousness
    CONSCIOUSNESS_AVAILABLE = True
except ImportError:
    print("⚠️  genuine_consciousness not found")
    CONSCIOUSNESS_AVAILABLE = False

class OptimizedLLMChat:
    """Lightweight LLM chat without heavy consciousness framework"""
    
    def __init__(self, model_name: str = "gpt2"):
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.llm_model = None
        self.tokenizer = None
        self.llm_ready = False
        
    def load_llm(self):
        """Load LLM model"""
        if not TRANSFORMERS_AVAILABLE:
            return False
        
        try:
            print(f"📥 Loading LLM model: {self.model_name}...")
            print("   This may take a minute on first run (downloading model)...")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.llm_model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                low_cpu_mem_usage=True
            )
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.llm_model.eval()
            self.llm_ready = True
            print("✅ LLM ready!")
            return True
            
        except Exception as e:
            print(f"❌ Error loading LLM: {e}")
            return False
    
    def generate_response(self, message: str) -> str:
        """Generate response using LLM"""
        if not self.llm_ready:
            return "I'm still loading. Please wait a moment..."
        
        try:
            inputs = self.tokenizer.encode(message, return_tensors='pt')
            if self.device == "cuda":
                inputs = inputs.to(self.device)
            
            with torch.no_grad():
                outputs = self.llm_model.generate(
                    inputs,
                    max_new_tokens=100,
                    temperature=0.8,
                    do_sample=True,
                    top_p=0.9,
                    pad_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.2
                )
            
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = generated_text[len(message):].strip()
            
            return response if response else "I understand. Could you tell me more?"
            
        except Exception as e:
            return f"I encountered an error: {str(e)[:50]}..."

def main():
    print("🤖 Optimized LLM Chat (Lightweight Version)")
    print("=" * 50)
    
    # Use smaller model by default for faster loading
    model = os.getenv("LLM_MODEL", "gpt2")
    chat = OptimizedLLMChat(model_name=model)
    
    print("\n📥 Loading model...")
    if not chat.load_llm():
        print("❌ Failed to load LLM. Exiting.")
        return
    
    print("\n💬 Chat session started!")
    print("⌨️  Type 'quit' to exit")
    print("=" * 50)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\n👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("AI: ", end="", flush=True)
            response = chat.generate_response(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Chat ended.")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue

if __name__ == "__main__":
    main()

