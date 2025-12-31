# -*- coding: utf-8 -*-
"""Test GUI application launch."""

import sys
import subprocess
import time
from pathlib import Path

print("=" * 70)
print("TESTING GUI APPLICATION LAUNCH")
print("=" * 70)

app_path = Path(__file__).parent / "app.py"

print(f"\n[TEST] Launching GUI application: {app_path}")
print("[INFO] Application window should open in a few seconds...")
print("[INFO] This test will run for 15 seconds to verify the app starts correctly")
print("[INFO] If you see any errors below, the app has issues\n")

try:
    # Launch app
    process = subprocess.Popen(
        [sys.executable, str(app_path)],
        cwd=Path(__file__).parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    
    print(f"[OK] Process started with PID: {process.pid}")
    print("[INFO] Waiting 15 seconds for app to initialize and check for errors...\n")
    
    # Wait and check for errors
    time.sleep(15)
    
    # Check if process is still running
    return_code = process.poll()
    
    if return_code is None:
        print("[OK] Application is running (process still alive)")
        print("[OK] No immediate errors detected")
        print("\n[SUCCESS] GUI application launched successfully!")
        print("\n[INFO] Application window should be visible now.")
        print("[INFO] You can test:")
        print("  - Browse Images button")
        print("  - Settings dialog")
        print("  - Image selection")
        print("  - Generate 3DGS button")
        print("\n[INFO] Close the app window when done testing.")
        
        # Try to get any output
        try:
            stdout, stderr = process.communicate(timeout=1)
            if stdout:
                print(f"\n[STDOUT]:\n{stdout[:500]}")
            if stderr:
                print(f"\n[STDERR]:\n{stderr[:500]}")
        except subprocess.TimeoutExpired:
            pass
        
        # Terminate process
        print("\n[INFO] Terminating test process...")
        process.terminate()
        try:
            process.wait(timeout=5)
            print("[OK] Process terminated cleanly")
        except subprocess.TimeoutExpired:
            process.kill()
            print("[WARN] Process killed (didn't terminate in time)")
            
    else:
        print(f"[ERROR] Application exited with code: {return_code}")
        stdout, stderr = process.communicate()
        if stdout:
            print(f"\n[STDOUT]:\n{stdout}")
        if stderr:
            print(f"\n[STDERR]:\n{stderr}")
        print("\n[FAIL] Application failed to start or crashed!")
        sys.exit(1)
        
except KeyboardInterrupt:
    print("\n[INFO] Test interrupted by user")
    if 'process' in locals():
        process.terminate()
        process.wait()
    
except Exception as e:
    print(f"\n[ERROR] Failed to launch application: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 70)
print("GUI LAUNCH TEST: PASSED")
print("=" * 70)
print("\nApplication is ready to use!")
print("Run: python app.py")




