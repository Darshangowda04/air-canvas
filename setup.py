#!/usr/bin/env python3
"""
Setup script for Air Canvas
Checks and installs required dependencies
"""

import subprocess
import sys

def check_and_install_dependencies():
    """Check for required packages and install if missing"""
    
    required_packages = {
        'cv2': 'opencv-python',
        'mediapipe': 'mediapipe',
        'numpy': 'numpy'
    }
    
    print("🔍 Checking dependencies...\n")
    
    missing_packages = []
    
    for package_import, package_name in required_packages.items():
        try:
            __import__(package_import)
            print(f"✅ {package_import:15} - OK")
        except ImportError:
            print(f"❌ {package_import:15} - MISSING")
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}\n")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
            ])
            print("\n✅ All dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("\n❌ Failed to install dependencies")
            print("Please run: pip install -r requirements.txt")
            return False
    else:
        print("\n✅ All dependencies are already installed!")
        return True

def check_camera():
    """Check if camera is available"""
    print("\n📷 Checking camera availability...", end=" ")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Camera found!")
            cap.release()
            return True
        else:
            print("❌ Camera not found or not accessible")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def get_system_info():
    """Display system information"""
    import platform
    print("\n" + "="*50)
    print("System Information:")
    print("="*50)
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")

def main():
    print("\n" + "="*50)
    print("🎨 Air Canvas - Setup Utility")
    print("="*50 + "\n")
    
    get_system_info()
    
    print("\n" + "="*50)
    print("Checking Environment")
    print("="*50)
    
    # Check dependencies
    if not check_and_install_dependencies():
        sys.exit(1)
    
    # Check camera
    if not check_camera():
        print("\n⚠️  Warning: Camera not detected!")
        print("Please connect a webcam before running the application.")
    
    print("\n" + "="*50)
    print("✨ Setup Complete!")
    print("="*50)
    print("\n🚀 To start Air Canvas, run:")
    print("   python air_canvas.py\n")

if __name__ == "__main__":
    main()
