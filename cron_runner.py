#!/usr/bin/env python3
"""
Cron runner - được gọi bởi OpenClaw cron job
"""
import subprocess
import sys
import os

def run_automation():
    """Chạy main.py"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(script_dir, "main.py")
    
    try:
        result = subprocess.run(
            [sys.executable, main_script],
            cwd=script_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes
        )
        
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"Error running automation: {e}")
        return False

if __name__ == "__main__":
    success = run_automation()
    sys.exit(0 if success else 1)