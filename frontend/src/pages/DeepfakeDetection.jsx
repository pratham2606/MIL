import React, { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import './DeepfakeDetection.css';

const DeepfakeDetection = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [sequenceLength, setSequenceLength] = useState(60);
  const [includeFrames, setIncludeFrames] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const fileInputRef = useRef(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      // Validate file type
      const allowedTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv', 'video/webm', 'image/gif'];
      if (!allowedTypes.includes(file.type)) {
        setError('Please select a valid video file (MP4, AVI, MOV, MKV, WEBM, or GIF)');
        return;
      }
      
      // Validate file size (100MB limit)
      if (file.size > 100 * 1024 * 1024) {
        setError('File size must be less than 100MB');
        return;
      }
      
      setSelectedFile(file);
      setError(null);
      setResult(null);
    }
  };

  const handleSubmit = async () => {
    if (!selectedFile) {
      setError('Please select a video file first');
      return;
    }

    setIsProcessing(true);
    setError(null);
    setResult(null);
    setUploadProgress(0);

    const formData = new FormData();
    formData.append('video', selectedFile);
    formData.append('sequence_length', sequenceLength);
    formData.append('include_frames', includeFrames);

    try {
      const response = await axios.post('/api/deepfake/detect', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          setUploadProgress(progress);
        },
        timeout: 300000, // 5 minutes
      });

      setResult(response.data);
    } catch (err) {
      if (err.response) {
        setError(err.response.data.error || 'Processing failed');
      } else if (err.code === 'ECONNREFUSED') {
        setError('Service is not available. Please try again later.');
      } else {
        setError('An unexpected error occurred');
      }
    } finally {
      setIsProcessing(false);
      setUploadProgress(0);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setResult(null);
    setError(null);
    setUploadProgress(0);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 90) return '#4CAF50'; // Green
    if (confidence >= 80) return '#FF9800'; // Orange
    if (confidence >= 70) return '#FFC107'; // Yellow
    return '#F44336'; // Red
  };

  const getPredictionIcon = (prediction) => {
    return prediction === 'REAL' ? '✅' : '⚠️';
  };

  return (
    <div className="deepfake-detection">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="deepfake-container"
      >
        <div className="deepfake-header">
          <h1>🔍 Deepfake Detection</h1>
          <p>Upload a video to analyze if it's real or AI-generated</p>
        </div>

        <div className="deepfake-content">
          {/* File Upload Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2, duration: 0.5 }}
            className="upload-section"
          >
            <div className="file-upload-area">
              <input
                ref={fileInputRef}
                type="file"
                accept="video/*,.gif"
                onChange={handleFileSelect}
                className="file-input"
                id="video-upload"
              />
              <label htmlFor="video-upload" className="file-upload-label">
                <div className="upload-icon">📁</div>
                <div className="upload-text">
                  {selectedFile ? selectedFile.name : 'Choose a video file'}
                </div>
                <div className="upload-hint">
                  MP4, AVI, MOV, MKV, WEBM, or GIF (max 100MB)
                </div>
              </label>
            </div>

            {selectedFile && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="file-info"
              >
                <div className="file-details">
                  <span className="file-name">{selectedFile.name}</span>
                  <span className="file-size">
                    {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                  </span>
                </div>
              </motion.div>
            )}
          </motion.div>

          {/* Settings Section */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3, duration: 0.5 }}
            className="settings-section"
          >
            <h3>⚙️ Analysis Settings</h3>
            <div className="settings-grid">
              <div className="setting-item">
                <label htmlFor="sequence-length">Sequence Length (frames):</label>
                <select
                  id="sequence-length"
                  value={sequenceLength}
                  onChange={(e) => setSequenceLength(Number(e.target.value))}
                  disabled={isProcessing}
                >
                  <option value={10}>10 frames (Fast, 84% accuracy)</option>
                  <option value={20}>20 frames (Balanced, 88% accuracy)</option>
                  <option value={40}>40 frames (Good, 89% accuracy)</option>
                  <option value={60}>60 frames (Better, 91% accuracy)</option>
                  <option value={80}>80 frames (High, 91% accuracy)</option>
                  <option value={100}>100 frames (Best, 94% accuracy)</option>
                </select>
              </div>
              
              <div className="setting-item">
                <label>
                  <input
                    type="checkbox"
                    checked={includeFrames}
                    onChange={(e) => setIncludeFrames(e.target.checked)}
                    disabled={isProcessing}
                  />
                  Include frame analysis (slower but more detailed)
                </label>
              </div>
            </div>
          </motion.div>

          {/* Action Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4, duration: 0.5 }}
            className="action-buttons"
          >
            <button
              onClick={handleSubmit}
              disabled={!selectedFile || isProcessing}
              className={`analyze-btn ${isProcessing ? 'processing' : ''}`}
            >
              {isProcessing ? 'Analyzing...' : '🔍 Analyze Video'}
            </button>
            
            <button
              onClick={handleReset}
              disabled={isProcessing}
              className="reset-btn"
            >
              🗑️ Reset
            </button>
          </motion.div>

          {/* Progress Bar */}
          {isProcessing && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              className="progress-section"
            >
              <div className="progress-bar">
                <div 
                  className="progress-fill"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
              <div className="progress-text">
                {uploadProgress < 100 ? 'Uploading...' : 'Processing video...'}
              </div>
            </motion.div>
          )}

          {/* Error Display */}
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="error-message"
            >
              ❌ {error}
            </motion.div>
          )}

          {/* Results Display */}
          {result && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="results-section"
            >
              <h3>📊 Analysis Results</h3>
              
              <div className="result-card">
                <div className="result-header">
                  <span className="prediction-icon">
                    {getPredictionIcon(result.prediction)}
                  </span>
                  <span className={`prediction ${result.prediction.toLowerCase()}`}>
                    {result.prediction}
                  </span>
                </div>
                
                <div className="result-details">
                  <div className="result-item">
                    <span className="label">Confidence:</span>
                    <span 
                      className="confidence"
                      style={{ color: getConfidenceColor(result.confidence) }}
                    >
                      {result.confidence}%
                    </span>
                  </div>
                  
                  <div className="result-item">
                    <span className="label">Frames Analyzed:</span>
                    <span>{result.sequence_length}</span>
                  </div>
                  
                  <div className="result-item">
                    <span className="label">Processing Device:</span>
                    <span>{result.device_used}</span>
                  </div>
                  
                  <div className="result-item">
                    <span className="label">File Processed:</span>
                    <span>{result.uploaded_file}</span>
                  </div>
                </div>

                {result.frames && (
                  <div className="frames-analysis">
                    <h4>🎬 Frame Analysis</h4>
                    <div className="frames-grid">
                      {result.frames.original_frames?.map((frame, index) => (
                        <div key={index} className="frame-item">
                          <img 
                            src={`data:image/jpeg;base64,${frame}`} 
                            alt={`Frame ${index + 1}`}
                          />
                          <span>Frame {index + 1}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default DeepfakeDetection;
