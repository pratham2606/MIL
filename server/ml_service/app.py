from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
import uuid
from werkzeug.utils import secure_filename
from deepfake_detector import DeepfakeDetector
import cv2
import base64
import numpy as np

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'gif'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize deepfake detector
try:
    detector = DeepfakeDetector()
    print("Deepfake detector initialized successfully")
except Exception as e:
    print(f"Error initializing deepfake detector: {e}")
    detector = None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def encode_image_to_base64(image):
    """Convert OpenCV image to base64 string"""
    _, buffer = cv2.imencode('.jpg', image)
    return base64.b64encode(buffer).decode('utf-8')

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'detector_ready': detector is not None,
        'gpu_available': detector.device == 'cuda' if detector else False
    })

@app.route('/models', methods=['GET'])
def get_models():
    """Get information about available models"""
    if not detector:
        return jsonify({'error': 'Detector not initialized'}), 500
    
    try:
        models_info = detector.get_model_info()
        return jsonify({
            'models': models_info,
            'current_device': detector.device
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/detect', methods=['POST'])
def detect_deepfake():
    """Main endpoint for deepfake detection"""
    if not detector:
        return jsonify({'error': 'Detector not initialized'}), 500
    
    # Check if file is present
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check file extension
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: mp4, avi, mov, mkv, webm, gif'}), 400
    
    # Check file size
    file.seek(0, 2)  # Seek to end
    file_size = file.tell()
    file.seek(0)  # Reset to beginning
    
    if file_size > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large. Maximum size: 100MB'}), 400
    
    # Get sequence length parameter
    sequence_length = request.form.get('sequence_length', 60)
    try:
        sequence_length = int(sequence_length)
        if sequence_length <= 0:
            sequence_length = 60
    except ValueError:
        sequence_length = 60
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4()}_{filename}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    
    try:
        file.save(file_path)
        
        # Perform deepfake detection
        result = detector.predict(file_path, sequence_length)
        
        if 'error' in result:
            return jsonify({'error': result['error']}), 500
        
        # Extract frames for visualization if requested
        include_frames = request.form.get('include_frames', 'false').lower() == 'true'
        frames_data = None
        
        if include_frames:
            try:
                frames, face_frames = detector.extract_frames_with_faces(file_path, max_frames=5)
                
                # Convert frames to base64 for JSON response
                frames_data = {
                    'original_frames': [encode_image_to_base64(frame) for frame in frames[:3]],
                    'face_frames': [encode_image_to_base64(frame) for frame in face_frames[:3]]
                }
            except Exception as e:
                print(f"Error extracting frames: {e}")
                frames_data = None
        
        # Clean up uploaded file
        os.remove(file_path)
        
        # Return results
        response = {
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'sequence_length': result['sequence_length'],
            'device_used': detector.device,
            'processing_time': 'N/A'  # Could add timing if needed
        }
        
        if frames_data:
            response['frames'] = frames_data
        
        return jsonify(response)
        
    except Exception as e:
        # Clean up file on error
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': f'Processing error: {str(e)}'}), 500

@app.route('/batch-detect', methods=['POST'])
def batch_detect():
    """Endpoint for processing multiple videos"""
    if not detector:
        return jsonify({'error': 'Detector not initialized'}), 500
    
    # Check if files are present
    if 'videos' not in request.files:
        return jsonify({'error': 'No video files provided'}), 400
    
    files = request.files.getlist('videos')
    if not files or files[0].filename == '':
        return jsonify({'error': 'No files selected'}), 400
    
    sequence_length = request.form.get('sequence_length', 60)
    try:
        sequence_length = int(sequence_length)
        if sequence_length <= 0:
            sequence_length = 60
    except ValueError:
        sequence_length = 60
    
    results = []
    
    for file in files:
        if file.filename == '':
            continue
            
        if not allowed_file(file.filename):
            results.append({
                'filename': file.filename,
                'error': 'Invalid file type'
            })
            continue
        
        # Save and process file
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        try:
            file.save(file_path)
            result = detector.predict(file_path, sequence_length)
            
            if 'error' in result:
                results.append({
                    'filename': filename,
                    'error': result['error']
                })
            else:
                results.append({
                    'filename': filename,
                    'prediction': result['prediction'],
                    'confidence': result['confidence']
                })
            
            # Clean up
            os.remove(file_path)
            
        except Exception as e:
            if os.path.exists(file_path):
                os.remove(file_path)
            results.append({
                'filename': filename,
                'error': str(e)
            })
    
    return jsonify({
        'results': results,
        'total_processed': len(results),
        'sequence_length': sequence_length
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
