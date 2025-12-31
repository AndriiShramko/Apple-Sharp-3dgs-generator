# -*- coding: utf-8 -*-
"""Test real app launch."""

import sys
import subprocess
from pathlib import Path
import time

print("=" * 60)
print("TESTING REAL APP LAUNCH")
print("=" * 60)

app_path = Path(__file__).parent / "app.py"

print(f"\n[TEST] Launching app: {app_path}")
print("App will open in a new window...")
print("Please test:")
print("  1. UI loads correctly")
print("  2. Browse Images button works")
print("  3. Settings dialog opens")
print("  4. Generate button is disabled when no images selected")
print("\nPress Ctrl+C to stop the app...")

try:
    # Launch app
    process = subprocess.Popen(
        [sys.executable, str(app_path)],
        cwd=Path(__file__).parent,
    )
    
    print(f"\nApp started with PID: {process.pid}")
    print("Waiting 10 seconds for app to initialize...")
    time.sleep(10)
    
    # Check if process is still running
    if process.poll() is None:
        print("[OK] App is running")
        print("\nApp is functional! You can now test the GUI.")
        print("Close the app window when done testing.")
        
        # Wait for process to finish
        try:
            process.wait()
            print("\n[OK] App closed normally")
        except KeyboardInterrupt:
            print("\n[INFO] Stopping app...")
            process.terminate()
            process.wait()
            print("[OK] App stopped")
    else:
        print(f"[ERROR] App exited with code: {process.returncode}")
        if process.stderr:
            print(f"Error output: {process.stderr.read()}")
        
except Exception as e:
    print(f"[ERROR] Failed to launch app: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)




