#!/usr/bin/env python3
"""
Ransomware Activity Simulator
Simulates various ransomware behaviors for testing the detection system
"""

import os
import time
import random
import string
from pathlib import Path

TEST_DIR = "backend/monitored_files"
def create_normal_files(count=5):
    """Create normal text files with low entropy"""
    print(f"📄 Creating {count} normal files...")
    os.makedirs(TEST_DIR, exist_ok=True)
    
    for i in range(count):
        filename = f"normal_{i}.txt"
        filepath = os.path.join(TEST_DIR, filename)
        
        # Create repetitive content (low entropy)
        content = "Hello World! " * 100
        
        with open(filepath, "w") as f:
            f.write(content)
        
        time.sleep(0.1)
    
    print(f"✅ Created {count} normal files")

def simulate_slow_encryption(count=10):
    """Simulate slow ransomware encryption (easy to detect)"""
    print(f"\n🐌 Simulating SLOW encryption attack...")
    os.makedirs(TEST_DIR, exist_ok=True)
    
    for i in range(count):
        filename = f"encrypted_slow_{i}.bin"
        filepath = os.path.join(TEST_DIR, filename)
        
        # Create random data (high entropy)
        content = os.urandom(1024)  # 1KB of random data
        
        with open(filepath, "wb") as f:
            f.write(content)
        
        print(f"  🔒 Encrypted file {i+1}/{count}")
        time.sleep(0.5)  # Slow delay between files
    
    print(f"✅ Slow encryption complete")

def simulate_fast_encryption(count=20):
    """Simulate fast ransomware encryption (harder to detect)"""
    print(f"\n⚡ Simulating FAST encryption attack...")
    os.makedirs(TEST_DIR, exist_ok=True)
    
    for i in range(count):
        filename = f"encrypted_fast_{i}.bin"
        filepath = os.path.join(TEST_DIR, filename)
        
        # Create random data (high entropy)
        content = os.urandom(2048)  # 2KB of random data
        
        with open(filepath, "wb") as f:
            f.write(content)
        
        time.sleep(0.05)  # Fast operation
    
    print(f"✅ Fast encryption complete")

def simulate_file_replacement():
    """Simulate ransomware replacing existing files"""
    print(f"\n🔄 Simulating file replacement attack...")
    
    # First create some normal files
    normal_files = []
    for i in range(5):
        filename = f"document_{i}.txt"
        filepath = os.path.join(TEST_DIR, filename)
        
        with open(filepath, "w") as f:
            f.write(f"Important document {i}\n" * 50)
        
        normal_files.append(filepath)
        time.sleep(0.1)
    
    print(f"  📝 Created {len(normal_files)} normal documents")
    time.sleep(2)  # Wait before attacking
    
    # Now "encrypt" them by replacing with random data
    print(f"  🔒 Replacing files with encrypted versions...")
    for filepath in normal_files:
        with open(filepath, "wb") as f:
            f.write(os.urandom(2048))
        time.sleep(0.2)
    
    print(f"✅ File replacement complete")

def simulate_burst_attack():
    """Simulate burst of rapid file creation"""
    print(f"\n💥 Simulating BURST attack...")
    os.makedirs(TEST_DIR, exist_ok=True)
    
    count = 30
    print(f"  Creating {count} files rapidly...")
    
    for i in range(count):
        filename = f"burst_{i}_{random.randint(1000, 9999)}.bin"
        filepath = os.path.join(TEST_DIR, filename)
        
        with open(filepath, "wb") as f:
            f.write(os.urandom(512))
    
    print(f"✅ Burst attack complete")

def cleanup():
    """Remove all test files"""
    print(f"\n🧹 Cleaning up test files...")
    
    if os.path.exists(TEST_DIR):
        for filename in os.listdir(TEST_DIR):
            filepath = os.path.join(TEST_DIR, filename)
            try:
                os.remove(filepath)
            except:
                pass
    
    print(f"✅ Cleanup complete")

def main():
    print("=" * 60)
    print("🧪 RANSOMWARE DETECTION SYSTEM - ATTACK SIMULATOR")
    print("=" * 60)
    print("\nThis script simulates various ransomware behaviors.")
    print("Make sure the detection system is running!")
    print("\nAvailable simulations:")
    print("  1. Normal files (baseline)")
    print("  2. Slow encryption attack")
    print("  3. Fast encryption attack")
    print("  4. File replacement attack")
    print("  5. Burst attack")
    print("  6. Full demo (all attacks)")
    print("  7. Cleanup test files")
    print("  0. Exit")
    
    while True:
        print("\n" + "-" * 60)
        choice = input("\nSelect simulation (0-7): ").strip()
        
        if choice == "0":
            print("\n👋 Exiting...")
            break
        elif choice == "1":
            create_normal_files(5)
        elif choice == "2":
            simulate_slow_encryption(10)
        elif choice == "3":
            simulate_fast_encryption(20)
        elif choice == "4":
            simulate_file_replacement()
        elif choice == "5":
            simulate_burst_attack()
        elif choice == "6":
            print("\n🎬 Running full demo sequence...")
            print("\nStep 1: Creating baseline (normal files)")
            create_normal_files(5)
            time.sleep(3)
            
            print("\nStep 2: Slow encryption")
            simulate_slow_encryption(10)
            time.sleep(3)
            
            print("\nStep 3: Fast encryption")
            simulate_fast_encryption(20)
            time.sleep(3)
            
            print("\nStep 4: File replacement")
            simulate_file_replacement()
            time.sleep(3)
            
            print("\nStep 5: Burst attack")
            simulate_burst_attack()
            
            print("\n" + "=" * 60)
            print("✅ FULL DEMO COMPLETE")
            print("=" * 60)
        elif choice == "7":
            cleanup()
        else:
            print("❌ Invalid choice. Please select 0-7.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏸️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
