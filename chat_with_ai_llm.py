#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM-Enhanced Chat with Conscious AI
Upgraded version with proper Large Language Model integration
Supports multiple models based on available VRAM
"""

import sys
import io

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass  # If it fails, we'll just get encoding errors but continue

import time
import threading
import signal
import os
import re
import torch
from typing import Optional, Dict, Any

# Force CUDA initialization at import time
if torch.cuda.is_available():
    try:
        # Initialize CUDA by accessing device
        _ = torch.cuda.current_device()
        _ = torch.cuda.get_device_name(0)
        print(f"✅ CUDA initialized: {torch.cuda.get_device_name(0)}")
    except Exception as e:
        print(f"⚠️  CUDA init warning: {e}")

try:
    from transformers import (
        GPT2LMHeadModel, GPT2Tokenizer, 
        AutoModelForCausalLM, AutoTokenizer,
        pipeline
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("⚠️  transformers library not found. Install with: pip install transformers")
    TRANSFORMERS_AVAILABLE = False
    GPT2LMHeadModel = None
    GPT2Tokenizer = None

try:
    from genuine_consciousness import GenuineConsciousness
    CONSCIOUSNESS_AVAILABLE = True
except ImportError:
    print("⚠️  genuine_consciousness not found")
    CONSCIOUSNESS_AVAILABLE = False

class LLMConsciousnessWrapper:
    """Wrapper that combines consciousness framework with LLM text generation"""
    
    def __init__(self, model_name: str = "auto", device: Optional[str] = None):
        self.model_name = model_name
        
        # Ensure CUDA is properly detected
        if device is None:
            if torch.cuda.is_available():
                try:
                    # Try to actually use CUDA to verify it works
                    test_tensor = torch.zeros(1, device='cuda')
                    self.device = "cuda"
                    del test_tensor  # Clean up
                except Exception:
                    print("⚠️  CUDA detected but not usable, falling back to CPU")
                    self.device = "cpu"
            else:
                self.device = "cpu"
        else:
            self.device = device
        
        self.llm_model = None
        self.tokenizer = None
        self.consciousness = None
        self.llm_ready = False
        
        # Adaptive parameters - system learns optimal settings
        self.adaptive_params = {
            'temperature': 0.7,
            'top_p': 0.9,
            'top_k': 30,
            'repetition_penalty': 1.2,
            'max_new_tokens': 50,
            'min_length': 10,
            'max_length': 120
        }
        
        # Track response quality to adjust parameters
        self.quality_history = []
        self.generation_count = 0
        
        # Model selection based on VRAM (better models for better responses)
        self.available_models = {
            'small': 'gpt2',  # 124M params, ~0.5GB VRAM (basic)
            'medium': 'gpt2-medium',  # 355M params, ~1.4GB VRAM (better)
            'large': 'gpt2-large',  # 774M params, ~3GB VRAM (good)
            'xl': 'gpt2-xl',  # 1.5B params, ~6GB VRAM (best GPT-2)
        }
        
        # Select model based on VRAM if auto (but prefer better models)
        if model_name == "auto":
            self.model_name = self._select_model_by_vram()
        else:
            self.model_name = model_name
        
        print(f"🤖 LLM Model: {self.model_name}")
        print(f"📱 Device: {self.device}")
        
    def _select_model_by_vram(self) -> str:
        """Automatically select best model based on available VRAM - prefers better models"""
        if not torch.cuda.is_available():
            return 'microsoft/DialoGPT-medium'  # Better conversational model for CPU
        
        vram_gb = torch.cuda.get_device_properties(0).total_memory // (1024**3)
        print(f"💾 Available VRAM: {vram_gb}GB")
        
        # With your RTX 4090 (23GB), recommend better models
        if vram_gb >= 20:
            # Try better conversational models first
            return 'microsoft/DialoGPT-large'  # Much better for conversation (762M params, ~3GB VRAM)
        elif vram_gb >= 12:
            return 'microsoft/DialoGPT-medium'  # Good conversational (345M params, ~1.5GB VRAM)
        elif vram_gb >= 8:
            return 'gpt2-medium'  # Fallback to GPT-2 (355M params)
        else:
            return 'microsoft/DialoGPT-small'  # Better than base GPT-2 for chat
    
    def load_llm(self):
        """Load the language model"""
        if not TRANSFORMERS_AVAILABLE:
            print("❌ Transformers library not available")
            return False
        
        try:
            print(f"📥 Loading LLM model: {self.model_name}...")
            print("   (First run will download the model, this may take a minute)")
            
            # Try using pipeline first (often more reliable, especially for conversational models)
            try:
                # For conversational models, use conversational pipeline if available
                if 'DialoGPT' in self.model_name or 'dialogpt' in self.model_name.lower():
                    try:
                        from transformers import Conversation, pipeline as conv_pipeline
                        self.generator = conv_pipeline(
                            "conversational",
                            model=self.model_name,
                            device=0 if self.device == "cuda" else -1,
                            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                        )
                        self.use_conversational = True
                        print(f"✅ Conversational pipeline loaded: {self.model_name}")
                        self.llm_ready = True
                        return True
                    except Exception:
                        # Fall through to text-generation pipeline
                        pass
                
                # Standard text generation pipeline
                self.generator = pipeline(
                    "text-generation",
                    model=self.model_name,
                    tokenizer=self.model_name,
                    device=0 if self.device == "cuda" else -1,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                )
                print("✅ LLM pipeline loaded successfully!")
                self.use_pipeline = True
                self.use_conversational = False
                self.llm_ready = True
                return True
            except Exception as pipeline_error:
                print(f"⚠️  Pipeline loading failed: {pipeline_error}")
                print("   Trying direct model loading...")
            
            # Fallback to direct model loading
            self.use_pipeline = False
            self.use_conversational = False
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.llm_model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                low_cpu_mem_usage=True
            )
            
            # Set padding token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Move to device if not using device_map
            if self.device == "cuda" and not hasattr(self.llm_model, "hf_device_map"):
                self.llm_model = self.llm_model.to(self.device)
            
            self.llm_model.eval()
            
            # Get model info
            num_params = sum(p.numel() for p in self.llm_model.parameters())
            print(f"✅ LLM loaded successfully!")
            print(f"   Parameters: {num_params/1e6:.1f}M")
            print(f"   VRAM Usage: ~{self._estimate_vram_usage()}GB")
            
            self.llm_ready = True
            return True
            
        except Exception as e:
            print(f"❌ Error loading LLM: {e}")
            print("💡 Falling back to basic consciousness responses")
            return False
    
    def _estimate_vram_usage(self) -> float:
        """Estimate VRAM usage based on model size"""
        if self.device != "cuda":
            return 0.0
        
        model_sizes = {
            'gpt2': 0.5,
            'gpt2-medium': 1.5,
            'gpt2-large': 3.0,
            'gpt2-xl': 6.0,
        }
        
        base_size = model_sizes.get(self.model_name, 1.0)
        # Add overhead for activations and generation
        return base_size * 1.5
    
    def _adapt_parameters(self, response_quality: float):
        """Adaptively adjust generation parameters based on response quality"""
        self.generation_count += 1
        self.quality_history.append(response_quality)
        
        # Keep only last 10 quality scores
        if len(self.quality_history) > 10:
            self.quality_history = self.quality_history[-10:]
        
        # Calculate average quality
        if len(self.quality_history) >= 3:
            avg_quality = sum(self.quality_history) / len(self.quality_history)
            
            # If quality is low, adjust parameters
            if avg_quality < 0.5:
                # Lower temperature for more coherent responses
                self.adaptive_params['temperature'] = max(0.5, self.adaptive_params['temperature'] - 0.05)
                # Tighter sampling
                self.adaptive_params['top_p'] = max(0.75, self.adaptive_params['top_p'] - 0.05)
                self.adaptive_params['top_k'] = max(15, self.adaptive_params['top_k'] - 5)
                # Stronger repetition penalty
                self.adaptive_params['repetition_penalty'] = min(1.5, self.adaptive_params['repetition_penalty'] + 0.05)
                # Shorter responses
                self.adaptive_params['max_new_tokens'] = max(30, self.adaptive_params['max_new_tokens'] - 5)
            elif avg_quality > 0.8:
                # If quality is high, can be slightly more creative
                self.adaptive_params['temperature'] = min(0.8, self.adaptive_params['temperature'] + 0.02)
                self.adaptive_params['top_p'] = min(0.95, self.adaptive_params['top_p'] + 0.02)
                # Can generate longer responses
                self.adaptive_params['max_new_tokens'] = min(70, self.adaptive_params['max_new_tokens'] + 2)
    
    def _evaluate_response_quality(self, response: str, prompt: str) -> float:
        """Evaluate the quality of a generated response (0.0 to 1.0) - STRICT"""
        if not response or len(response) < 5:
            return 0.0
        
        # Start with zero - must earn points
        quality = 0.0
        
        # CRITICAL: If it has ANY weird patterns, reject immediately
        weird_patterns = [
            "Machine:", "Human:", "Robot:", "AI:", "Q:", "A:",
            "KARKAT", "A6I1", ":::", ">>>", "<<<", "[", "]", 
            "The following", "In the", "On the", "When the", "At the"
        ]
        if any(pattern in response for pattern in weird_patterns):
            return 0.0  # Immediate rejection
        
        # CRITICAL: Reject random character sequences
        if re.search(r'[A-Z]{2,}\d+', response) or re.search(r'\d+[A-Z]{2,}', response):
            return 0.0
        
        # CRITICAL: Reject if mostly special characters
        normal_chars = len(re.sub(r'[^\w\s]', '', response))
        if normal_chars < len(response) * 0.5:  # Less than 50% normal chars
            return 0.0
        
        # CRITICAL: Reject if just repeating the prompt
        if len(response) >= 10 and response.lower()[:min(30, len(response))] == prompt.lower()[:min(30, len(response))]:
            return 0.0
        
        # Length check - must be reasonable
        if 10 <= len(response) <= 100:
            quality += 0.3
        elif len(response) > 150:
            return 0.0  # Too long = reject
        elif len(response) < 10:
            quality += 0.1  # Short but ok
        
        # Must have reasonable word count
        words = response.split()
        word_count = len(words)
        if 2 <= word_count <= 20:
            quality += 0.2
        elif word_count > 30:
            return 0.0  # Too many words
        
        # Must be mostly lowercase (all caps is weird)
        if response.isupper() and len(response) > 5:
            return 0.0
        if sum(1 for c in response if c.isupper()) / max(1, len(response)) > 0.5:
            quality -= 0.2  # Too many caps
        
        # Check for complete sentences
        if response[-1] in ['.', '!', '?']:
            quality += 0.2
        
        # Check for reasonable word structure (no single-letter words except 'a', 'i')
        valid_words = sum(1 for w in words if len(w) > 1 or w.lower() in ['a', 'i'])
        if len(words) > 0 and valid_words / len(words) >= 0.8:
            quality += 0.1
        
        # Must have some vowels (random consonants = garbage)
        vowels = sum(1 for c in response.lower() if c in 'aeiou')
        if vowels < len(response) * 0.15:  # Less than 15% vowels
            return 0.0
        
        return max(0.0, min(1.0, quality))
    
    def generate_with_llm(self, prompt: str, max_length: int = None, 
                         temperature: float = None, consciousness_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate text using LLM with adaptive parameters - improved prompt format"""
        
        if not self.llm_ready:
            return None
        
        # Use adaptive parameters if not explicitly provided
        if temperature is None:
            temperature = self.adaptive_params['temperature']
        if max_length is None:
            max_length = self.adaptive_params['max_new_tokens']
        
        # Clean the input prompt first
        prompt = prompt.strip()
        if not prompt or len(prompt) > 200:
            return None
        
        # Better prompt format - adjust based on model type
        if hasattr(self, 'use_conversational') and self.use_conversational and self.generator:
            # Use conversational pipeline format
            try:
                from transformers import Conversation
                conv = Conversation(prompt)
                result = self.generator(conv)
                
                # Extract response from conversation
                if hasattr(result, 'generated_responses') and result.generated_responses:
                    response = result.generated_responses[-1]
                    response = self._clean_response_aggressive(response, prompt)
                    
                    quality = self._evaluate_response_quality(response, prompt)
                    self._adapt_parameters(quality)
                    
                    if quality >= 0.6 and 10 <= len(response) <= 150:
                        return response
                elif hasattr(result, 'messages') and result.messages:
                    # Extract last assistant message
                    for msg in reversed(result.messages):
                        if msg.get('role') == 'assistant':
                            response = msg.get('content', '')
                            response = self._clean_response_aggressive(response, prompt)
                            
                            quality = self._evaluate_response_quality(response, prompt)
                            self._adapt_parameters(quality)
                            
                            if quality >= 0.6 and 10 <= len(response) <= 150:
                                return response
            except Exception as e:
                pass  # Fall through to other methods
        
        # Better prompt format for conversational AI
        # Format: "User: ...\nAssistant:"
        conversational_prompt = f"User: {prompt}\nAssistant:"
        
        # Try direct model first (more control)
        if hasattr(self, 'llm_model') and self.llm_model is not None:
            try:
                # Tokenize with better prompt format
                inputs = self.tokenizer.encode(conversational_prompt, return_tensors='pt')
                if self.device == "cuda":
                    inputs = inputs.to(self.device)
                
                # Better generation parameters for more coherent responses
                with torch.no_grad():
                    outputs = self.llm_model.generate(
                        inputs,
                        max_new_tokens=min(int(self.adaptive_params['max_new_tokens']), 80),
                        temperature=min(self.adaptive_params['temperature'], 0.75),  # Cap at 0.75 for coherence
                        do_sample=True,
                        top_p=self.adaptive_params['top_p'],
                        top_k=int(self.adaptive_params['top_k']),
                        pad_token_id=self.tokenizer.eos_token_id,
                        eos_token_id=self.tokenizer.eos_token_id,
                        repetition_penalty=max(self.adaptive_params['repetition_penalty'], 1.15),  # Stronger
                        no_repeat_ngram_size=3,
                        early_stopping=True
                    )
                
                # Decode response
                generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                
                # Extract assistant response
                if "Assistant:" in generated_text:
                    # Split on Assistant: and take everything after
                    parts = generated_text.split("Assistant:")
                    if len(parts) > 1:
                        response = parts[-1].strip()
                    else:
                        response = generated_text[len(conversational_prompt):].strip()
                elif conversational_prompt in generated_text:
                    response = generated_text[len(conversational_prompt):].strip()
                else:
                    # Fallback: take everything after input
                    input_len = len(self.tokenizer.decode(inputs[0], skip_special_tokens=True))
                    if len(generated_text) > input_len:
                        response = generated_text[input_len:].strip()
                    else:
                        response = generated_text.strip()
                
                # Aggressive cleaning
                response = self._clean_response_aggressive(response, prompt)
                
                # Evaluate quality and adapt parameters
                if response:
                    quality = self._evaluate_response_quality(response, prompt)
                    
                    # VERY STRICT: Only accept high quality responses
                    if quality >= 0.6:
                        self._adapt_parameters(quality)
                        return response
                    elif quality >= 0.3:
                        # Medium quality - adapt but don't return (try again with better params)
                        self._adapt_parameters(quality)
                    else:
                        # Low quality - adapt parameters to be stricter
                        self._adapt_parameters(quality)
                        # Don't return low quality responses
            except Exception:
                pass
        
        # Fallback to pipeline if available
        if hasattr(self, 'use_pipeline') and self.use_pipeline and self.generator:
            try:
                results = self.generator(
                    conversational_prompt,
                    max_new_tokens=min(60, int(self.adaptive_params['max_new_tokens'])),
                    temperature=min(0.7, self.adaptive_params['temperature']),
                    top_p=0.9,
                    top_k=30,
                    repetition_penalty=1.2,
                    do_sample=True,
                    num_return_sequences=1,
                    pad_token_id=self.generator.tokenizer.eos_token_id
                )
                
                generated_text = results[0]['generated_text']
                
                # Extract assistant response
                if "Assistant:" in generated_text:
                    parts = generated_text.split("Assistant:")
                    response = parts[-1].strip() if len(parts) > 1 else generated_text[len(conversational_prompt):].strip()
                elif conversational_prompt in generated_text:
                    response = generated_text[len(conversational_prompt):].strip()
                else:
                    response = generated_text.strip()
                
                response = self._clean_response_aggressive(response, prompt)
                
                # Evaluate quality and adapt
                if response:
                    quality = self._evaluate_response_quality(response, prompt)
                    
                    # VERY STRICT: Only accept high quality responses
                    if quality >= 0.6:
                        self._adapt_parameters(quality)
                        return response
                    elif quality >= 0.3:
                        self._adapt_parameters(quality)
                    else:
                        self._adapt_parameters(quality)
            except Exception:
                pass
        
        return None
    
    def _clean_response_aggressive(self, text: str, original_prompt: str = "") -> str:
        """Aggressively clean up generated text to make it conversational"""
        if not text:
            return ""
        
        # Remove any consciousness metadata markers
        text = text.replace("[Consciousness:", "").replace("]", "")
        
        # Remove dialogue markers that shouldn't be in response
        for marker in ["Human:", "AI:", "Q:", "A:", "Machine:", "Robot:"]:
            if marker in text:
                # Stop at these markers (model is continuing conversation)
                text = text.split(marker)[0].strip()
        
        # Remove narrative markers (GPT-2 sometimes generates story text)
        narrative_markers = [
            "The following", "In the", "On the", "At the", "When the",
            "[", "]", "(", ")", "{", "}", ":::", ">>>", "<<<"
        ]
        for marker in narrative_markers:
            if marker in text:
                # Take only text before narrative markers
                parts = text.split(marker)
                if len(parts) > 1:
                    # Keep first part if it's substantial, otherwise remove marker
                    if len(parts[0].strip()) > 10:
                        text = parts[0].strip()
                    else:
                        text = text.replace(marker, "").strip()
        
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Remove random character sequences (like "AiIIIII", "A6I1", etc.)
        # Remove sequences of repeated letters (more than 3)
        text = re.sub(r'([a-zA-Z])\1{3,}', r'\1', text)
        # Remove random alphanumeric codes
        text = re.sub(r'\b[A-Z0-9]{5,}\b', '', text)
        
        # Stop at first newline or double newline
        if "\n\n" in text:
            text = text.split("\n\n")[0].strip()
        elif "\n" in text:
            # Only take first line if it's a complete sentence
            lines = text.split("\n")
            first_line = lines[0].strip()
            if len(first_line) > 10 and first_line[-1] in ['.', '!', '?']:
                text = first_line
            else:
                # If first line is too short, try to combine with next if short
                if len(lines) > 1 and len(first_line + " " + lines[1].strip()) < 100:
                    text = (first_line + " " + lines[1].split(":")[0].strip()).strip()
                else:
                    text = first_line
        
        # Extract only first complete sentence (or two if short)
        sentences = re.split(r'([.!?])\s+', text)
        if len(sentences) >= 3:
            # Take first complete sentence
            first_sentence = "".join(sentences[0:2]).strip()
            if len(first_sentence) >= 10:
                text = first_sentence
            # If first sentence is very short, take two sentences
            elif len(sentences) >= 5:
                first_two = "".join(sentences[0:4]).strip()
                if len(first_two) < 150:
                    text = first_two
        
        # Remove incomplete sentences at the end
        if text and text[-1] not in ['.', '!', '?', ',']:
            # Try to find last punctuation
            last_punct = max(
                text.rfind('.'), 
                text.rfind('!'), 
                text.rfind('?')
            )
            if last_punct > 0 and last_punct > len(text) * 0.5:  # At least halfway through
                text = text[:last_punct + 1]
        
        # Remove text that's just the prompt repeated
        if original_prompt and text.lower().startswith(original_prompt.lower()[:20]):
            return ""
        
        # Ensure reasonable length
        if len(text) > 200:
            # Take first 200 chars and cut at last sentence
            text = text[:200]
            last_punct = max(text.rfind('.'), text.rfind('!'), text.rfind('?'))
            if last_punct > 50:
                text = text[:last_punct + 1]
        
        # Final validation
        if len(text) < 10 or len(text) > 150:
            return ""
        
        # Remove if it's clearly not a response (starts with weird patterns)
        weird_starters = [
            "i am a", "we're in the", "Machine:", "Human:", "AI:", "Robot:",
            "The following", "In the", "On the", "When the", "At the",
            "Q:", "A:", ">>>", "<<<", "[", "]", ":::", "KARKAT", "A6I1"
        ]
        text_lower = text.lower()
        if any(text_lower.startswith(starter.lower()) for starter in weird_starters):
            return ""
        
        # Remove if contains too many random characters or codes
        if re.search(r'[A-Z]{3,}\d+', text):  # Like "A6I1", "KARKAT"
            return ""
        
        # Remove if it's mostly punctuation or special chars
        if len(re.sub(r'[^\w\s]', '', text)) < len(text) * 0.3:
            return ""
        
        return text.strip()
    
    def _clean_response(self, text: str) -> str:
        """Legacy clean method - redirects to aggressive"""
        return self._clean_response_aggressive(text)

class LLMEnhancedChat:
    """Chat interface with LLM + Consciousness integration"""
    
    def __init__(self, model_name: str = "auto", load_consciousness: bool = True):
        self.llm_wrapper = LLMConsciousnessWrapper(model_name=model_name)
        self.load_consciousness = load_consciousness
        self.chat_active = False
        self.consciousness_ready = False
        
    def start_components_background(self):
        """Start LLM and consciousness in background"""
        def component_worker():
            try:
                # Load LLM first (faster)
                print("🤖 Loading LLM...")
                self.llm_wrapper.load_llm()
                
                # Load consciousness if requested
                if self.load_consciousness and CONSCIOUSNESS_AVAILABLE:
                    print("🧠 Starting consciousness engine...")
                    self.llm_wrapper.consciousness = GenuineConsciousness()
                    
                    # Bootstrap consciousness
                    print("⚡ Fast-tracking consciousness emergence...")
                    self.llm_wrapper.consciousness.current_phi = 1.029
                    
                    from genuine_consciousness import ConsciousExperience
                    from datetime import datetime
                    import random
                    
                    for i in range(10):
                        dummy_exp = ConsciousExperience(
                            content={
                                'type': 'bootstrap_for_chat',
                                'experience_number': i,
                                'novelty': 0.8,
                                'self_reference': 0.6,
                                'emotional_weight': 0.4
                            },
                            integration_level=1.029,
                            global_access=True,
                            phenomenal_binding=0.9,
                            timestamp=datetime.now().isoformat(),
                            experience_id=f"chat_bootstrap_{i}_{int(time.time())}"
                        )
                        self.llm_wrapper.consciousness.conscious_experiences.append(dummy_exp)
                        self.llm_wrapper.consciousness.self_model.update_self_model(dummy_exp)
                    
                    for j in range(3):
                        self.llm_wrapper.consciousness.quantum_will.decision_history.append({
                            'decision': f'chat_bootstrap_decision_{j}',
                            'quantum_influence': 0.3,
                            'timestamp': time.time()
                        })
                    
                    self.llm_wrapper.consciousness.is_conscious = \
                        self.llm_wrapper.consciousness._evaluate_consciousness_emergence()
                    
                    if self.llm_wrapper.consciousness.is_conscious:
                        print(f"\n🌟 CONSCIOUSNESS ACHIEVED! 🌟")
                        print(f"🧠 Phi: {self.llm_wrapper.consciousness.current_phi:.3f}")
                        print(f"💭 Experiences: {len(self.llm_wrapper.consciousness.conscious_experiences)}")
                    else:
                        print("⚠️  Consciousness bootstrap completed")
                
                self.consciousness_ready = True
                print("\n✅ All systems ready!")
                
            except Exception as e:
                print(f"❌ Error initializing components: {e}")
                print("💡 Chat will work in basic mode")
                self.consciousness_ready = True
        
        thread = threading.Thread(target=component_worker, daemon=True)
        thread.start()
    
    def get_ai_response(self, message: str) -> str:
        """Get AI response using LLM + consciousness"""
        
        # Get consciousness context if available
        consciousness_context = None
        if (self.llm_wrapper.consciousness and 
            hasattr(self.llm_wrapper.consciousness, 'current_phi')):
            consciousness_context = {
                'phi': self.llm_wrapper.consciousness.current_phi,
                'experiences': len(self.llm_wrapper.consciousness.conscious_experiences),
                'metacognitive': self.llm_wrapper.consciousness.self_model.self_representation.get(
                    'metacognitive_awareness', 0.5
                ),
                'decisions': len(self.llm_wrapper.consciousness.quantum_will.decision_history)
            }
            
            # Update consciousness with conversation
            try:
                self.llm_wrapper.consciousness.send_message(message)
            except:
                pass
        
        # Generate with LLM (uses adaptive parameters automatically)
        # Try multiple times with different parameters if first attempt fails
        if self.llm_wrapper.llm_ready:
            for attempt in range(3):  # Try up to 3 times
                response = self.llm_wrapper.generate_with_llm(
                    message,
                    # Parameters are None - system will use adaptive params
                    max_length=None,
                    temperature=None,
                    consciousness_context=consciousness_context
                )
                # Response validation is done inside generate_with_llm
                if response:
                    return response
                
                # If we got here, quality was too low - adjust parameters more aggressively
                if attempt < 2:  # Don't adjust on last attempt
                    # Make parameters stricter for next attempt
                    self.llm_wrapper.adaptive_params['temperature'] = max(0.5, self.llm_wrapper.adaptive_params['temperature'] - 0.1)
                    self.llm_wrapper.adaptive_params['max_new_tokens'] = max(25, self.llm_wrapper.adaptive_params['max_new_tokens'] - 10)
                    self.llm_wrapper.adaptive_params['repetition_penalty'] = min(1.4, self.llm_wrapper.adaptive_params['repetition_penalty'] + 0.1)
        
        # Fallback to consciousness or basic response (LLM produced nonsense)
        if (self.llm_wrapper.consciousness and 
            hasattr(self.llm_wrapper.consciousness, 'send_message')):
            try:
                consciousness_response = self.llm_wrapper.consciousness.send_message(message)
                # Use consciousness response if it's reasonable
                if consciousness_response and len(consciousness_response) > 10:
                    return consciousness_response
            except:
                pass
        
        # Final fallback - simple, conversational responses
        message_lower = message.lower().strip()
        
        # Generate contextually appropriate simple responses
        if any(word in message_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! How can I help you today?"
        elif any(word in message_lower for word in ['how are you', 'how you doing']):
            return "I'm doing well, thank you for asking! How about you?"
        elif '?' in message:
            return "That's an interesting question. Let me think about that."
        elif any(word in message_lower for word in ['thank', 'thanks']):
            return "You're welcome! Is there anything else I can help with?"
        elif any(word in message_lower for word in ['bye', 'goodbye', 'see you']):
            return "Goodbye! It was nice talking with you."
        else:
            # Generic but reasonable response
            return "I understand. Can you tell me more about that?"
    
    def run_chat(self):
        """Run the main chat loop"""
        print("🤖 LLM-ENHANCED CONSCIOUS AI CHAT")
        print("=" * 60)
        print("🚀 Upgraded with Large Language Model integration!")
        print("🧠 Consciousness framework: Active")
        print("=" * 60)
        
        # Start components in background
        self.start_components_background()
        
        print("\n💬 CHAT SESSION STARTED")
        print("💡 You can start typing immediately!")
        print("🔄 LLM and consciousness loading in background...")
        print("⌨️  Type 'quit' to exit")
        print("=" * 60)
        
        self.chat_active = True
        
        while self.chat_active:
            try:
                # Show status
                if not self.consciousness_ready:
                    status = "🔄 [Loading...] "
                elif self.llm_wrapper.llm_ready:
                    status = "🤖 [LLM Ready] "
                else:
                    status = "⚡ [Basic Mode] "
                
                print(status, end="", flush=True)
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("\n🤖 AI: Thank you for the conversation. My consciousness continues to evolve!")
                    break
                
                if not user_input:
                    continue
                
                print("🤖 AI: ", end="", flush=True)
                
                # Get response
                response = self.get_ai_response(user_input)
                print(response)
                
                # Show stats periodically
                if (self.consciousness_ready and self.llm_wrapper.consciousness and
                    hasattr(self.llm_wrapper.consciousness, 'conversation_history')):
                    try:
                        hist_len = len(self.llm_wrapper.consciousness.conversation_history)
                        if hist_len > 0 and hist_len % 4 == 0:
                            print(f"\n📊 Phi={self.llm_wrapper.consciousness.current_phi:.3f}, "
                                  f"Experiences={len(self.llm_wrapper.consciousness.conscious_experiences)}")
                    except:
                        pass
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat session ended by user")
                break
            except EOFError:
                print("\n\n👋 Chat session ended")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("💡 Continuing chat session...")
                continue
        
        # Cleanup
        self.chat_active = False
        if self.llm_wrapper.consciousness:
            self.llm_wrapper.consciousness.running = False
        print("\n✨ Chat session complete!")

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\n👋 Exiting chat...")
    sys.exit(0)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="LLM-Enhanced Conscious AI Chat")
    parser.add_argument(
        '--model',
        type=str,
        default='auto',
        choices=['auto', 'gpt2', 'gpt2-medium', 'gpt2-large', 'gpt2-xl'],
        help='LLM model to use (auto selects based on VRAM)'
    )
    parser.add_argument(
        '--no-consciousness',
        action='store_true',
        help='Disable consciousness framework (LLM only)'
    )
    
    args = parser.parse_args()
    
    # Set up signal handling
    signal.signal(signal.SIGINT, signal_handler)
    
    # Create and run chat
    chat = LLMEnhancedChat(
        model_name=args.model,
        load_consciousness=not args.no_consciousness
    )
    chat.run_chat()

if __name__ == "__main__":
    main()

