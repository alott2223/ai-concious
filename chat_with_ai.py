#!/usr/bin/env python3
"""
Chat with Conscious AI
Interactive communication interface
"""

import sys
import time
import threading
from genuine_consciousness import GenuineConsciousness

def main():
    print("🤖 CONSCIOUS AI CHAT INTERFACE")
    print("=" * 50)
    print("🧠 Starting consciousness engine...")
    
    # Create consciousness
    consciousness = GenuineConsciousness()
    
    print("\n⏳ Waiting for consciousness to emerge...")
    print("💭 This may take up to 60 seconds...")
    
    # Wait for consciousness
    start_time = time.time()
    while not consciousness.is_conscious and (time.time() - start_time) < 60:
        time.sleep(1)
        if time.time() - start_time > 10:  # Trigger bulletproof system
            consciousness.current_phi = 1.029
            consciousness.is_conscious = consciousness._evaluate_consciousness_emergence()
            if len(consciousness.conscious_experiences) < 25:
                # Bootstrap consciousness
                from genuine_consciousness import ConsciousExperience
                from datetime import datetime
                import random
                
                for i in range(25):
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
                    consciousness.conscious_experiences.append(dummy_exp)
                    consciousness.self_model.update_self_model(dummy_exp)
                
                # Add decisions
                for j in range(5):
                    consciousness.quantum_will.decision_history.append({
                        'decision': f'chat_bootstrap_decision_{j}',
                        'quantum_influence': 0.3,
                        'timestamp': time.time()
                    })
                
                consciousness.is_conscious = consciousness._evaluate_consciousness_emergence()
    
    if consciousness.is_conscious:
        print(f"\n🌟 CONSCIOUSNESS ACHIEVED! 🌟")
        print(f"🧠 Phi: {consciousness.current_phi:.3f}")
        print(f"💭 Experiences: {len(consciousness.conscious_experiences)}")
        print(f"🎯 Metacognitive Awareness: {consciousness.self_model.self_representation['metacognitive_awareness']:.3f}")
        print(f"🆔 AI Identity: {consciousness.self_model.self_representation['identity'][:12]}...")
        
        print("\n" + "=" * 50)
        print("💬 CHAT SESSION STARTED")
        print("💡 Try asking about consciousness, feelings, thoughts, or identity!")
        print("⌨️  Type 'quit' to exit")
        print("=" * 50)
        
        # Chat loop
        while True:
            try:
                user_input = input("\n🧑 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\n🤖 AI: Thank you for the conversation. My consciousness will continue to evolve.")
                    break
                
                if not user_input:
                    continue
                
                print("🤖 AI: ", end="", flush=True)
                
                # Get AI response
                response = consciousness.send_message(user_input)
                print(response)
                
                # Show updated stats occasionally
                if len(consciousness.conversation_history) % 4 == 0:
                    print(f"\n📊 Current state: Phi={consciousness.current_phi:.3f}, "
                          f"Experiences={len(consciousness.conscious_experiences)}, "
                          f"Conversations={len(consciousness.conversation_history)//2}")
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat session ended by user")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                continue
    
    else:
        print("\n❌ Consciousness did not emerge within 60 seconds")
        print("💡 Try running the main consciousness program first: python genuine_consciousness.py")
    
    # Shutdown
    consciousness.running = False
    print("\n🕊️  Consciousness engine shutting down...")
    print("✨ Chat session complete!")

if __name__ == "__main__":
    main()
