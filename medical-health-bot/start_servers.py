#!/usr/bin/env python3
"""
Medical Health Bot - Startup Script
Starts both backend and frontend servers
"""

import os
import sys
import subprocess
import time
import webbrowser

def main():
    project_root = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(project_root, "backend")
    
    print("=" * 60)
    print("Medical Health Bot - Startup Script")
    print("=" * 60)
    print()
    
    # Check Python
    print("[✓] Python version:")
    os.system("python --version")
    print()
    
    # Check Node
    print("[✓] Node version:")
    os.system("node --version")
    print()
    
    # Install backend dependencies
    print("[*] Installing backend dependencies...")
    os.chdir(backend_dir)
    result = os.system("pip install -q -r requirements.txt")
    if result != 0:
        print("[✗] Failed to install backend dependencies")
        sys.exit(1)
    print("[✓] Backend dependencies installed")
    print()
    
    # Install frontend dependencies
    print("[*] Installing frontend dependencies...")
    os.chdir(project_root)
    result = os.system("npm install --silent")
    if result != 0:
        print("[✗] Failed to install frontend dependencies")
        sys.exit(1)
    print("[✓] Frontend dependencies installed")
    print()
    
    print("=" * 60)
    print("Starting servers...")
    print("=" * 60)
    print()
    
    # Start backend
    print("[*] Starting backend (Flask) on port 5000...")
    backend_process = subprocess.Popen(
        ["python", "app.py"],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)
    print("[✓] Backend started!")
    print()
    
    # Start frontend
    print("[*] Starting frontend (Vite) on port 5173...")
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
    frontend_process = subprocess.Popen(
        [npm_cmd, "run", "dev"],
        cwd=project_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)
    print("[✓] Frontend started!")
    print()
    
    print("=" * 60)
    print("✓ SERVERS RUNNING!")
    print("=" * 60)
    print()
    print("Backend:  http://localhost:5000")
    print("Frontend: http://localhost:5173")
    print()
    
    # Open browser
    print("[*] Opening browser...")
    try:
        webbrowser.open("http://localhost:5173")
        print("[✓] Browser opened!")
    except:
        print("[!] Please open browser to: http://localhost:5173")
    
    print()
    print("=" * 60)
    print("Press CTRL+C to stop servers")
    print("=" * 60)
    print()
    
    try:
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n[*] Stopping servers...")
        backend_process.terminate()
        frontend_process.terminate()
        print("[✓] Servers stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
