#!/usr/bin/env python3
"""
Startup script for the Deepfake Detection ML Service
"""

import os
import sys
import subprocess
import time
import signal
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ml_service.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = [
        'torch', 'torchvision', 'opencv-python', 'numpy', 
        'Pillow', 'face-recognition', 'flask', 'flask-cors'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            logger.info(f"✓ {package} is available")
        except ImportError:
            missing_packages.append(package)
            logger.error(f"✗ {package} is missing")
    
    if missing_packages:
        logger.error(f"Missing packages: {', '.join(missing_packages)}")
        logger.info("Install missing packages with: pip install -r requirements.txt")
        return False
    
    return True

def check_models_directory():
    """Check if models directory exists and contains model files"""
    models_dir = Path("models")
    
    if not models_dir.exists():
        logger.warning("Models directory not found. Creating empty directory.")
        models_dir.mkdir(exist_ok=True)
        logger.info("Please place your trained models (.pt files) in the models/ directory")
        return False
    
    model_files = list(models_dir.glob("*.pt"))
    if not model_files:
        logger.warning("No model files (.pt) found in models/ directory")
        logger.info("Please place your trained models (.pt files) in the models/ directory")
        return False
    
    logger.info(f"Found {len(model_files)} model files:")
    for model_file in model_files:
        logger.info(f"  - {model_file.name}")
    
    return True

def start_service():
    """Start the Flask ML service"""
    try:
        logger.info("Starting Deepfake Detection ML Service...")
        
        # Check dependencies
        if not check_dependencies():
            logger.error("Dependency check failed. Cannot start service.")
            return False
        
        # Check models
        check_models_directory()
        
        # Import and start the Flask app
        from app import app
        
        logger.info("Service initialized successfully!")
        logger.info("ML Service will be available at: http://localhost:5000")
        logger.info("Health check: http://localhost:5000/health")
        
        # Start the Flask app
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        logger.info("Service stopped by user")
    except Exception as e:
        logger.error(f"Failed to start service: {e}")
        return False
    
    return True

def install_dependencies():
    """Install required dependencies"""
    logger.info("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Deepfake Detection ML Service")
    parser.add_argument("--install", action="store_true", help="Install dependencies before starting")
    parser.add_argument("--check", action="store_true", help="Check dependencies and models only")
    
    args = parser.parse_args()
    
    if args.install:
        if install_dependencies():
            logger.info("Dependencies installed. You can now start the service.")
        else:
            sys.exit(1)
    elif args.check:
        check_dependencies()
        check_models_directory()
    else:
        start_service()
