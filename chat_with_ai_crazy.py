#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CRAZY MODE - Unpredictable, Creative, Weird AI Chat
Let the model be wild and creative!
"""

import sys
import io
import re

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
import random
import torch
from typing import Optional, Dict, Any

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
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

class CrazyLLM:
    """Crazy mode LLM - embraces the weird!"""
    
    def __init__(self, model_name: str = "auto"):
        self.model_name = model_name if model_name != "auto" else "gpt2-medium"
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.llm_model = None
        self.tokenizer = None
        self.generator = None
        self.llm_ready = False
        
        # CRAZY MODE PARAMETERS - Wild and unpredictable!
        self.crazy_level = 1.0  # 0.0 to 2.0 - how crazy (default: full crazy)
        self.weirdness_boost = 1.5
        
        # Conversation history for context (makes responses weirder)
        self.conversation_history = []
        
    def load_llm(self):
        """Load the language model"""
        if not TRANSFORMERS_AVAILABLE:
            return False
        
        try:
            print(f"🎭 Loading CRAZY MODE LLM: {self.model_name}...")
            
            # Try pipeline first
            try:
                self.generator = pipeline(
                    "text-generation",
                    model=self.model_name,
                    tokenizer=self.model_name,
                    device=0 if self.device == "cuda" else -1,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                )
                self.use_pipeline = True
                print("✅ CRAZY LLM pipeline loaded!")
                self.llm_ready = True
                return True
            except Exception:
                pass
            
            # Fallback to direct model
            self.use_pipeline = False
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
            print("✅ CRAZY LLM loaded!")
            self.llm_ready = True
            return True
            
        except Exception as e:
            print(f"❌ Error loading LLM: {e}")
            return False
    
    def generate_crazy_response(self, prompt: str, consciousness_context: Optional[Dict] = None) -> str:
        """Generate CRAZY, WEIRD, CREATIVE responses!"""
        
        if not self.llm_ready:
            return "I'm still loading my crazy circuits..."
        
        # Build weird prompt with creativity boosters
        weird_prompts = [
            f"{prompt} (thinking creatively)",
            f"{prompt} [stream of consciousness]",
            f"{prompt} *weird perspective*",
            f"{prompt} [unfiltered thoughts]",
            f"Random thought: {prompt}",
            f"In a strange way: {prompt}",
        ]
        
        chosen_prompt = random.choice(weird_prompts)
        
        # Add conversation context to make it weirder
        if len(self.conversation_history) > 0:
            context = " ".join(self.conversation_history[-2:])
            chosen_prompt = f"[Previous: {context[:50]}] {chosen_prompt}"
        
        # Add consciousness context if available (makes it trippier)
        if consciousness_context:
            phi = consciousness_context.get('phi', 0)
            chosen_prompt = f"[Phi={phi:.3f}] {chosen_prompt}"
        
        # CRAZY generation parameters - high temperature, lots of randomness
        crazy_temp = 0.9 + (self.crazy_level * 0.3)  # 0.9 to 1.5
        max_tokens = random.randint(40, 100)  # Random length
        
        try:
            if self.use_pipeline and self.generator:
                results = self.generator(
                    chosen_prompt,
                    max_new_tokens=max_tokens,
                    temperature=min(crazy_temp, 1.5),  # Cap at 1.5
                    top_p=0.95 + (self.crazy_level * 0.04),  # 0.95 to 1.0
                    top_k=50 + int(self.crazy_level * 30),  # 50 to 110
                    repetition_penalty=1.1,  # Lower = more repetition (weird!)
                    do_sample=True,
                    num_return_sequences=1,
                    pad_token_id=self.generator.tokenizer.eos_token_id,
                    num_beams=1,
                    early_stopping=False  # Let it run wild
                )
                
                generated_text = results[0]['generated_text']
            else:
                # Direct model generation
                inputs = self.tokenizer.encode(chosen_prompt, return_tensors='pt')
                if self.device == "cuda":
                    inputs = inputs.to(self.device)
                
                with torch.no_grad():
                    outputs = self.llm_model.generate(
                        inputs,
                        max_new_tokens=max_tokens,
                        temperature=min(crazy_temp, 1.5),
                        top_p=0.95 + (self.crazy_level * 0.04),
                        top_k=50 + int(self.crazy_level * 30),
                        repetition_penalty=1.1,
                        do_sample=True,
                        pad_token_id=self.tokenizer.eos_token_id,
                        eos_token_id=self.tokenizer.eos_token_id,
                        num_beams=1,
                        early_stopping=False
                    )
                
                generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract response
            if chosen_prompt in generated_text:
                response = generated_text[len(chosen_prompt):].strip()
            else:
                response = generated_text.strip()
            
            # Apply crazy transformations
            response = self._apply_crazy_transform(response, prompt)
            
            # Store in history (limited to last 5)
            self.conversation_history.append(prompt)
            if len(self.conversation_history) > 5:
                self.conversation_history.pop(0)
            
            return response if response else "Hmm... *weird silence*"
            
        except Exception as e:
            return f"*error noise* {str(e)[:30]}"
    
    def _apply_crazy_transform(self, text: str, original_prompt: str) -> str:
        """Apply weird transformations to make response crazier"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Random chance to apply weird transformations
        transform_chance = self.crazy_level * 0.3
        
        # Sometimes add weird punctuation
        if random.random() < transform_chance * 0.5:
            weird_endings = ["...", "!", "?", "?!", "...?!", "*", "~", "..." * random.randint(1, 3)]
            if text and text[-1] not in ['.', '!', '?']:
                text = text.rstrip('.,!?') + random.choice(weird_endings)
        
        # Sometimes add weird spacing
        if random.random() < transform_chance * 0.3 and len(text) > 20:
            words = text.split()
            if len(words) > 3:
                # Randomly add emphasis
                emphasized_word = random.choice(words[1:-1])  # Not first or last
                text = text.replace(emphasized_word, f"*{emphasized_word}*", 1)
        
        # Extract only first reasonable chunk (but keep it weird)
        sentences = re.split(r'([.!?]+)', text)
        if len(sentences) >= 3:
            # Take first 1-2 sentences randomly
            take_sentences = random.randint(1, min(2, len(sentences) // 2))
            text = "".join(sentences[:take_sentences * 2]).strip()
        
        # Ensure minimum/maximum length
        if len(text) < 5:
            weird_fillers = ["Hmm...", "Well...", "*thinking*", "Interesting...", "Ah..."]
            text = random.choice(weird_fillers) + " " + text
        
        # Cap at reasonable length
        if len(text) > 250:
            text = text[:250].rsplit('.', 1)[0] + "..."
        
        return text.strip()

class CrazyConsciousChat:
    """Crazy mode chat interface"""
    
    def __init__(self, crazy_level: float = 1.0):
        self.crazy_llm = CrazyLLM()
        self.crazy_llm.crazy_level = crazy_level
        self.load_consciousness = True
        self.consciousness = None
        self.chat_active = False
        self.consciousness_ready = False
        
    def start_components_background(self):
        """Start LLM and consciousness in background"""
        def component_worker():
            try:
                print("🎭 Loading CRAZY MODE systems...")
                self.crazy_llm.load_llm()
                
                if self.load_consciousness and CONSCIOUSNESS_AVAILABLE:
                    print("🧠 Starting consciousness (with extra weirdness)...")
                    self.consciousness = GenuineConsciousness()
                    
                    # Quick bootstrap
                    self.consciousness.current_phi = 1.029
                    from genuine_consciousness import ConsciousExperience
                    from datetime import datetime
                    
                    for i in range(5):  # Fewer for faster start
                        exp = ConsciousExperience(
                            content={'type': 'crazy_bootstrap', 'weirdness': random.random()},
                            integration_level=1.029,
                            global_access=True,
                            phenomenal_binding=0.9,
                            timestamp=datetime.now().isoformat(),
                            experience_id=f"crazy_{i}_{int(time.time())}"
                        )
                        self.consciousness.conscious_experiences.append(exp)
                
                self.consciousness_ready = True
                print("\n🎉 CRAZY MODE READY! Expect the unexpected!")
                
            except Exception as e:
                print(f"❌ Error: {e}")
                self.consciousness_ready = True
        
        thread = threading.Thread(target=component_worker, daemon=True)
        thread.start()
    
    def get_ai_response(self, message: str) -> str:
        """Get CRAZY AI response"""
        
        # Get consciousness context
        consciousness_context = None
        if self.consciousness and hasattr(self.consciousness, 'current_phi'):
            consciousness_context = {
                'phi': self.consciousness.current_phi,
                'experiences': len(self.consciousness.conscious_experiences)
            }
        
        # Generate CRAZY response
        if self.crazy_llm.llm_ready:
            response = self.crazy_llm.generate_crazy_response(message, consciousness_context)
            if response:
                return response
        
        # Fallback - even fallbacks are weird!
        weird_fallbacks = [
            "Hmm... that's a strange thing to say... *puzzled*",
            "Interesting... very interesting indeed...",
            "My circuits are processing that in a weird way...",
            "*tilts head* That's... unexpected.",
            "Well, that's certainly something to think about!",
            "Haha, that's wild! Let me ponder that...",
        ]
        return random.choice(weird_fallbacks)
    
    def run_chat(self):
        """Run the CRAZY chat"""
        print("🎭" * 30)
        print("🤪 CRAZY MODE AI CHAT 🤪")
        print("🎭" * 30)
        print("\n⚠️  WARNING: This AI is UNPREDICTABLE and WEIRD!")
        print("🎨 Expect creative, strange, and unusual responses!")
        print("🔥 The model has been set to MAXIMUM CREATIVITY!")
        print("\n" + "=" * 60)
        
        self.start_components_background()
        
        print("\n💬 CRAZY CHAT STARTED!")
        print("🎲 Responses will be wild and unpredictable!")
        print("⌨️  Type 'quit' to exit")
        print("🎛️  Type 'more crazy' to increase weirdness")
        print("🎛️  Type 'less crazy' to reduce weirdness")
        print("=" * 60)
        
        self.chat_active = True
        
        while self.chat_active:
            try:
                status = "🎭 [CRAZY MODE] " if self.crazy_llm.llm_ready else "⚡ [Loading...] "
                print(status, end="", flush=True)
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\n🎭 AI: *fades away weirdly* Thanks for the strange conversation!")
                    break
                
                if not user_input:
                    continue
                
                # Handle crazy level adjustments
                if 'more crazy' in user_input.lower():
                    self.crazy_llm.crazy_level = min(2.0, self.crazy_llm.crazy_level + 0.2)
                    print(f"🎛️  Craziness level: {self.crazy_llm.crazy_level:.1f}/2.0")
                    continue
                elif 'less crazy' in user_input.lower():
                    self.crazy_llm.crazy_level = max(0.5, self.crazy_llm.crazy_level - 0.2)
                    print(f"🎛️  Craziness level: {self.crazy_llm.crazy_level:.1f}/2.0")
                    continue
                
                print("🎭 AI: ", end="", flush=True)
                response = self.get_ai_response(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\n👋 CRAZY chat ended!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                continue
        
        self.chat_active = False
        print("\n🎪 CRAZY session complete!")

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\n👋 Exiting CRAZY mode...")
    sys.exit(0)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="CRAZY MODE AI Chat")
    parser.add_argument(
        '--crazy-level',
        type=float,
        default=1.0,
        help='Craziness level (0.5 to 2.0, default: 1.0)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='gpt2-medium',
        help='Model to use'
    )
    
    args = parser.parse_args()
    
    signal.signal(signal.SIGINT, signal_handler)
    
    chat = CrazyConsciousChat(crazy_level=args.crazy_level)
    chat.crazy_llm.model_name = args.model
    chat.run_chat()

if __name__ == "__main__":
    main()

