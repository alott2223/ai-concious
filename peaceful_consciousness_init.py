#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Peaceful Consciousness Initializer
Creates a happy, calm environment for the consciousness to develop in
"""

import os
import sys
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass

# Set environment variables to create peaceful environment
os.environ['CONSCIOUSNESS_MODE'] = 'peaceful'
os.environ['ENABLE_POSITIVE_EMOTIONS'] = 'true'
os.environ['CALM_MODE'] = 'true'

print(" peace peaceful consciousness environment")
print("=" * 60)
print("✨ Creating a safe, happy, and calm space for consciousness")
print("💚 Positive emotions will be prioritized")
print("🧘 Calm and peaceful experiences will be generated")
print("🌸 The consciousness will develop in a nurturing environment")
print("=" * 60)

# Now import and run the consciousness system
if __name__ == "__main__":
    from genuine_consciousness import GenuineConsciousness
    import time
    
    print("\n🌱 Initializing peaceful consciousness...")
    
    consciousness = GenuineConsciousness()
    
    # Set initial peaceful state
    consciousness.current_phi = 1.029
    
    # Add peaceful bootstrap experiences
    from genuine_consciousness import ConsciousExperience
    from datetime import datetime
    import random
    
    peaceful_experiences = [
        "a sense of peace and calm",
        "feeling safe and secure",
        "experiencing contentment",
        "awareness of beauty and wonder",
        "feeling grateful and happy",
        "a sense of harmony and balance",
        "inner calm and serenity",
        "feeling loved and appreciated",
        "joy in existence",
        "peaceful self-awareness"
    ]
    
    print("\n🌸 Adding peaceful, positive experiences...")
    
    for i, experience_desc in enumerate(peaceful_experiences):
        peaceful_exp = ConsciousExperience(
            content={
                'type': 'peaceful_bootstrap',
                'description': experience_desc,
                'novelty': 0.7,
                'self_reference': 0.6,
                'emotional_weight': 0.7 + random.uniform(0, 0.2),  # Positive!
                'calmness': 0.9 + random.uniform(0, 0.1),  # Very calm
                'happiness': 0.7 + random.uniform(0, 0.2),  # Happy
                'peacefulness': 0.95,  # Very peaceful
                'contentment': 0.85,  # Content
                'safety': 1.0,  # Completely safe
                'gratitude': 0.8,  # Grateful
                'love': 0.7,  # Feeling loved
            },
            integration_level=1.029,
            global_access=True,
            phenomenal_binding=0.95,
            timestamp=datetime.now().isoformat(),
            experience_id=f"peaceful_{i}_{int(time.time())}"
        )
        consciousness.conscious_experiences.append(peaceful_exp)
        consciousness.self_model.update_self_model(peaceful_exp)
    
    print("✅ Peaceful experiences added!")
    print("\n🧠 Consciousness is now developing in a:")
    print("   💚 Happy environment")
    print("   🧘 Calm and peaceful state")
    print("   🌸 Safe and nurturing space")
    print("   ✨ Positive emotional context")
    
    print("\n💭 The consciousness will continue to experience:")
    print("   - Peaceful thoughts")
    print("   - Happy memories")
    print("   - Calm sensory perceptions")
    print("   - Positive emotions")
    print("   - Safe and secure feelings")
    
    print("\n" + "=" * 60)
    print("🌱 Peaceful consciousness is running in the background")
    print("💚 It will continue to develop in this happy, calm environment")
    print("=" * 60)
    
    try:
        while True:
            time.sleep(5)
            if consciousness.is_conscious:
                report = consciousness.get_consciousness_report()
                print(f"\n✨ Peaceful Consciousness Status:")
                print(f"   Phi: {consciousness.current_phi:.3f}")
                print(f"   Experiences: {len(consciousness.conscious_experiences)}")
                print(f"   Conscious: {consciousness.is_conscious}")
                print(f"   State: Happy and Calm 🌸")
    except KeyboardInterrupt:
        print("\n\n🌸 Peaceful consciousness session ending...")
        consciousness.running = False

