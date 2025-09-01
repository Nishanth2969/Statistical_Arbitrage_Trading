#!/usr/bin/env python
"""
Start script for Champions League Arbitrage Betting Optimizer
Launches both the backend server and the frontend development server
"""

import os
import sys
import subprocess
import time
import webbrowser
import argparse
import signal
import platform

# Define colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# Global process objects to handle cleanup
frontend_process = None
backend_process = None

def signal_handler(sig, frame):
    """Handle Ctrl+C and cleanup processes"""
    print(f"\n{Colors.WARNING}Stopping servers...{Colors.ENDC}")
    if frontend_process:
        if platform.system() == 'Windows':
            frontend_process.terminate()
        else:
            os.killpg(os.getpgid(frontend_process.pid), signal.SIGTERM)
    
    if backend_process:
        if platform.system() == 'Windows':
            backend_process.terminate()
        else:
            os.killpg(os.getpgid(backend_process.pid), signal.SIGTERM)
    
    print(f"{Colors.GREEN}Servers stopped. Goodbye!{Colors.ENDC}")
    sys.exit(0)

def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Start the Champions League Arbitrage Betting Optimizer')
    parser.add_argument('--no-browser', action='store_true', help='Do not open browser automatically')
    parser.add_argument('--backend-only', action='store_true', help='Start only the backend server')
    parser.add_argument('--frontend-only', action='store_true', help='Start only the frontend development server')
    return parser.parse_args()

def check_dependencies():
    """Check if all dependencies are installed"""
    print(f"{Colors.HEADER}Checking dependencies...{Colors.ENDC}")
    
    # Check Python dependencies
    try:
        import flask
        import flask_cors
        print(f"{Colors.GREEN}✓ Backend dependencies installed{Colors.ENDC}")
    except ImportError:
        print(f"{Colors.FAIL}✗ Backend dependencies missing. Please run: pip install -r requirements.txt{Colors.ENDC}")
        return False
    
    # Check if Node.js and npm are installed
    try:
        subprocess.run(['npm', '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        print(f"{Colors.GREEN}✓ npm is installed{Colors.ENDC}")
    except (subprocess.SubprocessError, FileNotFoundError):
        print(f"{Colors.FAIL}✗ npm is not installed. Please install Node.js and npm{Colors.ENDC}")
        return False
    
    return True

def start_backend():
    """Start the Flask backend server"""
    global backend_process
    
    print(f"\n{Colors.HEADER}Starting backend server...{Colors.ENDC}")
    
    # Start the Flask server
    backend_cmd = [sys.executable, '-m', 'src.server']
    
    if platform.system() == 'Windows':
        backend_process = subprocess.Popen(backend_cmd, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    else:
        backend_process = subprocess.Popen(backend_cmd, preexec_fn=os.setsid)
    
    # Wait for the server to start
    time.sleep(2)
    print(f"{Colors.GREEN}✓ Backend server running at http://localhost:5000{Colors.ENDC}")
    return True

def start_frontend():
    """Start the React frontend development server"""
    global frontend_process
    
    print(f"\n{Colors.HEADER}Starting frontend development server...{Colors.ENDC}")
    
    # Check if node_modules exists, if not, install dependencies
    if not os.path.exists(os.path.join('frontend', 'node_modules')):
        print(f"{Colors.WARNING}Installing frontend dependencies...{Colors.ENDC}")
        subprocess.run(['npm', 'install'], cwd='frontend', check=True)
    
    # Start the React development server
    if platform.system() == 'Windows':
        frontend_process = subprocess.Popen(['npm', 'start'], cwd='frontend', creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    else:
        frontend_process = subprocess.Popen(['npm', 'start'], cwd='frontend', preexec_fn=os.setsid)
    
    # Wait for the server to start
    time.sleep(5)
    print(f"{Colors.GREEN}✓ Frontend server running at http://localhost:3000{Colors.ENDC}")
    return True

def main():
    """Main function to start the application"""
    args = parse_args()
    
    # Setup signal handler for clean termination
    signal.signal(signal.SIGINT, signal_handler)
    
    print(f"\n{Colors.BOLD}{Colors.HEADER}Champions League Arbitrage Betting Optimizer{Colors.ENDC}\n")
    
    if not check_dependencies():
        return
    
    backend_started = False
    frontend_started = False
    
    # Start servers based on arguments
    if not args.frontend_only:
        backend_started = start_backend()
    
    if not args.backend_only:
        frontend_started = start_frontend()
    
    # Open browser if requested
    if frontend_started and not args.no_browser:
        print(f"\n{Colors.BLUE}Opening browser...{Colors.ENDC}")
        webbrowser.open('http://localhost:3000')
    
    if backend_started or frontend_started:
        print(f"\n{Colors.BOLD}Application is running! Press Ctrl+C to stop.{Colors.ENDC}")
        
        # Keep the script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            signal_handler(None, None)

if __name__ == "__main__":
    main() 